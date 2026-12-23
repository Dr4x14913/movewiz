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

function normalizePath(path: string) {
  return path === '/' ? path : `${path.replace(/\/+$/, '')}/`
}

// SEO_ROUTES keys are slash-less; look them up with any trailing slash removed.
function routeKey(path: string) {
  return path.length > 1 ? path.replace(/\/+$/, '') : path
}

function setCanonical(path: string | null) {
  const element = document.querySelector<HTMLLinkElement>('link[rel="canonical"]')
  if (!path) {
    // Token-based private routes must not carry a canonical pointing at a
    // public page, so remove any stale tag left over from navigation.
    element?.remove()
    return
  }
  if (element) {
    element.href = `${window.location.origin}${path}`
    return
  }
  const link = document.createElement('link')
  link.rel = 'canonical'
  link.href = `${window.location.origin}${path}`
  document.head.appendChild(link)
}

function applyRouteMeta(path: string) {
  const translate = i18n.global.t
  const routeMeta = ROUTE_META.get(routeKey(path))
  document.title = routeMeta
    ? `${translate(routeMeta.title)} — ${SITE_NAME}`
    : translate('meta.default.title')
  document.documentElement.lang = i18n.global.locale.value
  setMetaDescription(translate(routeMeta ? routeMeta.description : 'meta.default.description'))
  setCanonical(routeMeta ? normalizePath(routeKey(path)) : null)
}

export function setupSeo(router: Router) {
  router.afterEach((to) => applyRouteMeta(to.path))
  applyRouteMeta(router.currentRoute.value.path)
  watch(() => i18n.global.locale.value, () => applyRouteMeta(router.currentRoute.value.path))
}
