// Prerenders the public routes (see src/seo-routes.ts) into static HTML in
// dist/, so crawlers that do not execute JavaScript can read them.
// Token-based routes are private and intentionally left as plain SPA shells.
//
// Usage (after `vite build`): node scripts/prerender.mjs
// Browser binary: PUPPETEER_EXECUTABLE_PATH or common system paths.

import { createServer } from 'node:http'
import { readFile, writeFile, mkdir, stat } from 'node:fs/promises'
import { existsSync } from 'node:fs'
import { extname, join, normalize, sep, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import puppeteer from 'puppeteer-core'
import { SEO_ROUTES } from '../src/seo-routes.ts'

const DIST_DIR = join(dirname(fileURLToPath(import.meta.url)), '..', 'dist')
const PORT = 4179
const ROUTES = SEO_ROUTES.map((route) => route.path)

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.svg': 'image/svg+xml',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.ico': 'image/x-icon',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.ttf': 'font/ttf',
  '.txt': 'text/plain; charset=utf-8',
  '.map': 'application/json; charset=utf-8',
}

function findChromeExecutable() {
  const candidates = [
    process.env.PUPPETEER_EXECUTABLE_PATH,
    '/usr/bin/chromium-browser',
    '/usr/bin/chromium',
    '/usr/bin/google-chrome-stable',
    '/usr/bin/google-chrome',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ].filter(Boolean)
  const found = candidates.find((candidate) => existsSync(candidate))
  if (!found) {
    console.error(
      '[prerender] No Chrome/Chromium binary found. Set PUPPETEER_EXECUTABLE_PATH ' +
        'or install chromium (e.g. `apk add chromium` on Alpine).',
    )
    process.exit(1)
  }
  return found
}

function startServer() {
  const server = createServer(async (request, response) => {
    const requestPath = decodeURIComponent(new URL(request.url, 'http://localhost').pathname)
    const safePath = normalize(requestPath).replaceAll('\\', '/')
    if (!safePath.startsWith('/') || safePath.includes('..')) {
      response.writeHead(400).end('Bad request')
      return
    }

    let filePath = join(DIST_DIR, safePath === '/' ? '/index.html' : safePath)
    if (!(await isFile(filePath))) {
      const candidate = join(filePath, 'index.html')
      filePath = (await isFile(candidate)) ? candidate : join(DIST_DIR, 'index.html')
    }

    try {
      const content = await readFile(filePath)
      response.writeHead(200, { 'Content-Type': MIME_TYPES[extname(filePath)] ?? 'application/octet-stream' })
      response.end(content)
    } catch {
      response.writeHead(404).end('Not found')
    }
  })
  return new Promise((resolve) => server.listen(PORT, '127.0.0.1', () => resolve(server)))
}

async function isFile(filePath) {
  try {
    return (await stat(filePath)).isFile()
  } catch {
    return false
  }
}

async function renderRoute(browser, route) {
  const page = await browser.newPage()
  try {
    await page.goto(`http://127.0.0.1:${PORT}${route}`, { waitUntil: 'networkidle0', timeout: 20000 })
    await page.waitForFunction(
      () => (document.querySelector('#app')?.textContent ?? '').trim().length > 0,
      { timeout: 10000 },
    )
    await new Promise((resolve) => setTimeout(resolve, 300))
    return await page.content()
  } finally {
    await page.close()
  }
}

// seo.ts emits a canonical link based on window.location.origin, which is
// this local prerender server during the build. Rewrite it to SITE_URL when
// provided, otherwise drop the tag entirely so no 127.0.0.1 URL ends up in
// the shipped HTML (runtime seo.ts sets the real one client-side).
function fixCanonical(html) {
  const siteUrl = (process.env.SITE_URL ?? '').replace(/\/+$/, '')
  if (siteUrl) {
    return html.replace(
      /<link rel="canonical" href="http:\/\/127\.0\.0\.1:4179([^"]*)"/,
      `<link rel="canonical" href="${siteUrl}$1"`,
    )
  }
  return html.replace(/<link rel="canonical"[^>]*>/, '')
}

async function main() {
  const server = await startServer()
  const browser = await puppeteer.launch({
    executablePath: findChromeExecutable(),
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'],
  })

  try {
    // Render everything before writing: the SPA fallback serves index.html,
    // so overwriting it mid-run could contaminate later renders.
    const rendered = new Map()
    for (const route of ROUTES) {
      console.log(`[prerender] Rendering ${route} ...`)
      const html = await renderRoute(browser, route)
      rendered.set(route, fixCanonical(html))
    }

    for (const [route, html] of rendered) {
      const target =
        route === '/' ? join(DIST_DIR, 'index.html') : join(DIST_DIR, route, 'index.html')
      await mkdir(dirname(target), { recursive: true })
      await writeFile(target, html)
      console.log(`[prerender] Wrote ${target.slice(DIST_DIR.length + sep.length)} (${html.length} bytes)`)
    }
    console.log(`[prerender] Done: ${rendered.size} routes prerendered.`)
  } finally {
    await browser.close()
    server.close()
  }
}

main().catch((error) => {
  console.error('[prerender] Failed:', error)
  process.exit(1)
})
