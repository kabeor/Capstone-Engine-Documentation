<script setup lang="ts">
import { onMounted } from 'vue'
import { useData } from 'vitepress'

const props = defineProps<{
  current: string
  root: string
  versions: Record<string, { tag: string, path: string }>
}>()
const { page, lang } = useData()

const dev = import.meta.env.DEV

function articlePath() {
  return page.value.relativePath.replace(/(^|\/)index\.md$/, '$1').replace(/\.md$/, '.html')
}

// Check the actual target heading after a version switch, without a second fetch.
onMounted(() => {
  if (!location.hash || !document.referrer) return
  const from = new URL(document.referrer)
  if (from.origin !== location.origin) return
  const switched = Object.entries(props.versions).some(([key, edition]) =>
    key !== props.current && from.pathname === props.root + edition.path + articlePath()
  )
  if (switched && !document.getElementById(location.hash.slice(1))) {
    history.replaceState(history.state, '', location.pathname + location.search)
  }
})

function switchVersion(event: Event) {
  const key = (event.target as HTMLSelectElement).value
  window.location.assign(props.root + props.versions[key].path + articlePath() + location.search + location.hash)
}
</script>

<template>
  <div class="version-menu">
    <select :value="current" :disabled="dev"
            :title="dev ? (lang === 'zh-CN' ? '开发服务器仅提供当前版本' : 'The development server serves one version') : undefined"
            :aria-label="lang === 'zh-CN' ? '文档版本' : 'Documentation version'"
            @change="switchVersion">
      <option v-for="(edition, key) in versions" :key="key" :value="key" :selected="key === current">
        {{ edition.tag }}{{ edition.path ? '' : lang === 'zh-CN' ? ' · 稳定版' : ' · Stable' }}
      </option>
    </select>
    <span v-if="!dev" aria-hidden="true">⌄</span>
  </div>
</template>

<style scoped>
.version-menu { display: flex; align-items: center; margin: 0 12px; position: relative; }
select { appearance: none; padding: 6px 19px 6px 0; color: var(--vp-c-brand-1); background: var(--vp-c-bg); cursor: pointer; font: inherit; font-size: 14px; font-weight: 500; }
select:disabled { cursor: default; padding-right: 0; opacity: 1; }
select:focus-visible { outline: 2px solid var(--vp-c-brand-1); }
span { pointer-events: none; position: absolute; right: 2px; margin-top: -5px; }
@media (max-width: 767px) {
  .version-menu { margin: 12px 0; }
  select { width: 100%; }
}
</style>
