// Single source of truth for public, indexable routes.
// Used by both the runtime (seo.ts) and the static build (scripts/prerender.mjs).
export interface SeoRoute {
  path: string
  title: string
  description: string
}

export const SEO_ROUTES: SeoRoute[] = [
  { path: '/', title: 'meta.home.title', description: 'meta.home.description' },
  { path: '/questions', title: 'meta.questions.title', description: 'meta.questions.description' },
  { path: '/create', title: 'meta.create.title', description: 'meta.create.description' },
]
