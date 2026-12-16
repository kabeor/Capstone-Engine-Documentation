import { readFileSync } from 'node:fs'
import { defineConfig, type DefaultTheme } from 'vitepress'

const repo = 'https://github.com/kabeor/Capstone-Engine-Documentation'
const versions = JSON.parse(readFileSync('versions.json', 'utf8'))
const current = process.env.DOCS_VERSION ?? 'v5'
const root = '/docs/'
const { tag: version, path } = versions[current]
const base = root + path
function navigation(zh: boolean): DefaultTheme.Config {
  const prefix = zh ? '/zh/' : '/'
  const page = (path: string, en: string, cn: string) => ({
    text: zh ? cn : en,
    link: prefix + path
  })
  return {
    nav: [
      page('', 'Guide', '指南'),
      { ...page('guide/python', 'Python', 'Python'), activeMatch: '^' + prefix + '(guide/python|python/)' },
      page('api/', 'C API', 'C API'),
      { component: 'VersionMenu', props: { versions, current, root } }
    ],
    sidebar: [
      {
        text: zh ? '入门' : 'Getting started',
        items: [
          page('', 'Overview', '概览'),
          page('guide/install', 'Installation', '安装'),
          page('guide/cstool', 'Using cstool', '使用 cstool'),
          page('guide/c', 'Disassembly in C', '用 C 反汇编')
        ]
      },
      {
        text: zh ? '使用指南' : 'Guides',
        items: [
          page('guide/modes', 'Architectures and modes', '架构与模式'),
          page('guide/iterator', 'Iteration in C++', '用 C++ 逐条解码'),
          page('guide/operands', 'Memory operands', '内存操作数'),
          page('guide/registers', 'Register access', '寄存器读写'),
          page('guide/skipdata', 'Skipping data', '跳过数据')
        ]
      },
      {
        text: zh ? 'Python 绑定' : 'Python bindings',
        items: [
          page('guide/python', 'Install and get started', '安装与入门'),
          page('python/engine', 'Disassembly with Cs', '用 Cs 反汇编'),
          page('python/instructions', 'Inspecting CsInsn', '读取 CsInsn 指令信息'),
          page('python/options', 'Decoder settings', '配置解码器'),
          page('python/errors', 'Errors and incomplete input', '错误处理与解码中断')
        ]
      },
      {
        text: zh ? 'C API 参考' : 'C API reference',
        items: [
          page('api/', 'Function index', '函数索引'),
          page('api/engine', 'Engine and errors', '引擎与错误处理'),
          page('api/disassembly', 'Disassembly', '反汇编'),
          page('api/details', 'Instruction queries', '查询指令信息'),
          page('api/types', 'Data types', '数据类型'),
          page('api/x86', 'x86 instruction details', 'x86 指令详情'),
          page('api/options', 'Options and callbacks', '选项与回调')
        ]
      }
    ],
    editLink: process.env.GITHUB_REF === 'refs/heads/master' ? {
      pattern: repo + '/edit/master/docs/:path',
      text: zh ? '在 GitHub 上编辑此页' : 'Edit this page on GitHub'
    } : undefined
  }
}

export default defineConfig({
  base,
  title: 'Capstone',
  head: [16, 24, 32, 48, 64, 96, 128, 256, 512].map(size => {
    const sizes = `${size}x${size}`
    const href = `https://www.capstone-engine.org/${sizes}.png`
    return ['link', { rel: 'icon', type: 'image/png', sizes, href }]
  }),
  description: 'Disassemble machine code with Capstone.',
  markdown: {
    config(md) {
      md.core.ruler.before('normalize', 'capstone-links', (state) => {
        state.src = state.src.replaceAll('@capstone-tag@', version)
      })
    }
  },
  locales: {
    root: {
      label: 'English',
      lang: 'en',
      themeConfig: navigation(false)
    },
    zh: {
      label: '简体中文',
      lang: 'zh-CN',
      description: 'Capstone 反汇编指南与 C API 参考。',
      themeConfig: {
        ...navigation(true),
        outline: { label: '本页目录', level: [2, 3] },
        docFooter: { prev: '上一页', next: '下一页' },
        langMenuLabel: '切换语言',
        sidebarMenuLabel: '目录',
        returnToTopLabel: '回到顶部',
        skipToContentLabel: '跳到正文',
        darkModeSwitchLabel: '外观',
        lightModeSwitchTitle: '切换到浅色模式',
        darkModeSwitchTitle: '切换到深色模式'
      }
    }
  },
  themeConfig: {
    outline: { level: [2, 3] },
    socialLinks: [{ icon: 'github', link: repo }],
    notFound: { title: 'Page not found · 找不到页面', quote: '', linkText: 'Capstone' },
    search: {
      provider: 'local',
      options: {
        miniSearch: {
          options: {
            // Index words inside Chinese sentences and keep C identifiers intact.
            tokenize: (text) => {
              const words = new Intl.Segmenter('zh', { granularity: 'word' })
              return Array.from(words.segment(text))
                .filter(word => word.isWordLike)
                .map(word => word.segment)
            }
          }
        },
        locales: {
          zh: {
            translations: {
              button: { buttonText: '搜索文档', buttonAriaLabel: '搜索文档' },
              modal: {
                displayDetails: '显示详情',
                resetButtonTitle: '清空搜索',
                backButtonTitle: '返回',
                noResultsText: '没有找到相关内容',
                footer: { selectText: '选择', navigateText: '切换', closeText: '关闭' }
              }
            }
          }
        }
      }
    }
  }
})
