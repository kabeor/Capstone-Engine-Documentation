import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, watch, writeFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { spawnSync } from 'node:child_process'

const versions = JSON.parse(readFileSync('versions.json', 'utf8'))
const pythonSuffix = { alpha: 'a', beta: 'b', rc: 'rc' }
for (const entry of Object.values(versions)) {
  const version = entry.tag.replace(/^v(?=\d)/i, '')
  entry.headerVersion = version.split('-')[0]
  entry.pythonVersion = version.replace(/-(alpha|beta|rc)(\d+)$/i,
    (_, stage, number) => pythonSuffix[stage.toLowerCase()] + number)
}

const [command, requested, ...args] = process.argv.slice(2)
const dist = resolve('docs/.vitepress/dist')
const defaultKey = Object.keys(versions).find(key => !versions[key].path)

function renderPage(source, key) {
  const text = readFileSync(source, 'utf8').replace(
    /^<!-- versions: (.+) -->\r?\n([\s\S]*?)^<!-- endversions -->\r?\n?/gm,
    (_, keys, content) => {
      const names = keys.split(' ')
      if (names.some(name => !Object.hasOwn(versions, name))) throw Error(source + ': ' + keys)
      return names.includes(key) ? content : ''
    })
  if (/<!-- (versions:|endversions)/.test(text)) throw Error('Unbalanced version block in ' + source)
  return text
}

// Track only files we staged. VitePress owns the cache inside the same tree.
let staged = new Set()

function prepare(key, clean = false) {
  if (!Object.hasOwn(versions, key)) throw Error('Unknown edition ' + key)
  const dir = 'build/' + key
  if (clean) {
    rmSync(dir + '/docs', { recursive: true, force: true })
    rmSync(dir + '/examples', { recursive: true, force: true })
    staged.clear()
  }

  const files = new Map()
  function collect(src, target) {
    for (const entry of readdirSync(src, { withFileTypes: true })) {
      const source = src + '/' + entry.name
      const output = target + '/' + entry.name
      if (source === 'docs/.vitepress/cache' || source === 'docs/.vitepress/dist') continue
      if (entry.isDirectory()) collect(source, output)
      else if (entry.isFile()) files.set(output, source)
    }
  }
  collect('docs', dir + '/docs')
  collect('examples', dir + '/examples')
  const overrides = 'versions/' + key + '/examples'
  if (existsSync(overrides)) collect(overrides, dir + '/examples')

  // A rename or deletion can leave an old route or an obsolete example.
  for (const path of staged) {
    if (!files.has(path)) rmSync(path, { force: true })
  }
  for (const [path, source] of files) {
    const data = source.endsWith('.md') ? Buffer.from(renderPage(source, key)) : readFileSync(source)
    if (staged.has(path) && existsSync(path) && data.equals(readFileSync(path))) continue
    mkdirSync(dirname(path), { recursive: true })
    writeFileSync(path, data)
  }
  staged = new Set(files.keys())

  if (clean) {
    mkdirSync(dir + '/docs/public', { recursive: true })
    writeFileSync(dir + '/docs/public/requirements.txt',
      (key === 'v4' ? 'setuptools<81\n' : '') + 'capstone==' + versions[key].pythonVersion + '\n')
  }
  return dir + '/docs'
}

function run(key, options) {
  const root = prepare(key, true)
  if (command === 'prepare') return
  const result = spawnSync(process.execPath,
    ['node_modules/vitepress/bin/vitepress.js', command, root, ...options],
    { stdio: 'inherit', env: { ...process.env, DOCS_VERSION: key } })
  if (result.status !== 0) process.exit(result.status ?? 1)
}

if (command === 'versions') {
  console.log(JSON.stringify(versions, null, 2))
} else if (command === 'build') {
  // The root build clears dist, so build it before the nested sites.
  for (const key of [defaultKey, ...Object.keys(versions).filter(k => k !== defaultKey)]) {
    run(key, ['--outDir', resolve(dist, versions[key].path)])
  }
} else if (command === 'prepare') {
  run(requested ?? defaultKey, [])
} else if (command === 'dev') {
  const key = requested && !requested.startsWith('-') ? requested : defaultKey
  if (requested?.startsWith('-')) args.unshift(requested)
  process.env.DOCS_VERSION = key
  const root = prepare(key, true)
  const { createServer } = await import('vitepress')
  const server = await createServer(root, {
    host: args.includes('--host') ? args[args.indexOf('--host') + 1] || true : undefined,
    port: args.includes('--port') ? Number(args[args.indexOf('--port') + 1]) : undefined
  })
  let timer
  for (const path of ['docs', 'examples', 'versions']) {
    watch(path, { recursive: true }, (_, file) => {
      if (!file || /^\.vitepress[\\/](cache|dist)/.test(file)) return
      clearTimeout(timer)
      timer = setTimeout(() => prepare(key), 80)
    })
  }
  await server.listen()
  server.printUrls()
}
