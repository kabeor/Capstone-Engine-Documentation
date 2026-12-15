import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import VersionMenu from './VersionMenu.vue'
import './style.css'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('VersionMenu', VersionMenu)
  }
} satisfies Theme
