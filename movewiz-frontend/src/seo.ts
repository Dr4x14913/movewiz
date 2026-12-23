import { watch } from 'vue'
import type { Router } from 'vue-router'
import i18n from './i18n'
import { SEO_ROUTES } from './seo-routes'

const SITE_NAME = 'MoveWiz'

const ROUTE_META = new Map(SEO_ROUTES.map((route) => [route.path, route]))

function setMetaDescription(content: string) {
  let element = document.querySelector<HTMLMetaElement>('meta[name="description"]')
  if (!element) {
    element = document.createElement('meta')
    element.name = 'description'
    document.head.appendChild(element)
  }
  element.content = content
}

function applyRouteMeta(path: string) {
  const translate = i18n.global.t
  const routeMeta = ROUTE_META.get(path)
  document.title = routeMeta
    ? `${translate(routeMeta.title)} — ${SITE_NAME}`
    : translate('meta.default.title')
  document.documentElement.lang = i18n.global.locale.value
  setMetaDescription(translate(routeMeta ? routeMeta.description : 'meta.default.description'))
}

export function setupSeo(router: Router) {
  router.afterEach((to) => applyRouteMeta(to.path))
  applyRouteMeta(router.currentRoute.value.path)
  watch(() => i18n.global.locale.value, () => applyRouteMeta(router.currentRoute.value.path))
}
