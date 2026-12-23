# MoveWiz

## Overview

MoveWiz is a free tool to organize carpooling for events, parties and gatherings:
an organizer creates an event, participants register with their seat count and pick-up
point on a map, and everyone gets an email link to join or edit their participation.
No account required.

The official website is at **https://movewiz.fr**.

## Architecture

The stack is composed of three services (see `docker-compose.yml`):

| Service          | Tech                              | Role                                                        |
|------------------|-----------------------------------|-------------------------------------------------------------|
| `movewiz-server` | Flask + SQLAlchemy + gunicorn     | REST API under `/api/`, sends the notification emails       |
| `movewiz`        | Vue 3 + Vite, served by nginx     | The web UI. nginx proxies `/api/` to the backend (same origin) |
| `db`             | MariaDB 10                        | Application database                                        |

The **backend is fully generic** — everything instance-specific comes from environment
variables. Only the **frontend carries a bit of MoveWiz branding** (see
[Customization](#customization-what-is-specific-to-movewizfr) below).

## Hosting the app

### 1. Prerequisites

- Docker
- A MariaDB/MySQL-compatible database (the compose file provides one, you can also
  point the backend at an external one)
- An SMTP account for the transactional emails
- Optional: a Cloudflare Turnstile widget (bot protection on forms)

### 2. Configure the environment

Copy the example env file and fill it in:

```sh
cp .env.example .env
```

The root `.env` is read by **both** containers (`env_file` in `docker-compose.yml`).
Key variables:

| Variable                   | Used by    | Purpose                                                        |
|----------------------------|------------|----------------------------------------------------------------|
| `FRONTEND_BASE_URL`        | both       | Public URL of the site. Backend builds email links with it; the frontend renders `sitemap.xml` / `robots.txt` from it at container start. Set it correctly or emails and SEO files will contain wrong URLs. |
| `DB_HOST/PORT/USER/PASS/NAME` | backend | Database connection                                              |
| `SMTP_*`                   | backend    | Mail relay used for confirmations and notifications              |
| `CORS_ALLOWED_ORIGINS`     | backend    | Leave `*` when using the bundled nginx proxy (same origin)       |
| `VITE_TURNSTILE_SITE_KEY`  | frontend   | **Build-time** Cloudflare site key (baked into the JS bundle)    |
| `TURNSTILE_SECRET_KEY`     | backend    | Matching secret key; leave both empty to disable the check       |
| `MAX_PARTICIPANTS_PER_EVENT` | backend  | Optional participant cap (empty = no cap)                        |

### 3. Review `docker-compose.yml`

Two things are worth adjusting for your own deployment:

- **Database credentials**: the `db` service has hardcoded credentials
  (`user` / `mypswd` / `my_db` / `rootpswd`). Change them **and** the matching
  `DB_*` values in `.env` — or comment out the `db` service and point `DB_HOST`
  at an existing database.
- **Port**: the frontend is published on `8088:80`. Change it if needed.

### 4. Build and run

```sh
docker compose up --build -d
```

- The frontend listens on port `8088` (HTTP) and proxies `/api/` to the backend
  via the `BACKEND_URL` compose variable — no extra CORS setup needed.
- The backend runs on port `3000` inside the network; it does not need to be
  published if you only go through the frontend.
- Frontend changes that involve env vars (`VITE_TURNSTILE_SITE_KEY`) require a
  **rebuild**, since they are baked into the bundle. `FRONTEND_BASE_URL`, in
  contrast, is read at container start (restart is enough).

### 5. Put it behind TLS

The app serves plain HTTP. Put a reverse proxy (nginx, Caddy, Traefik…) or
Cloudflare in front of port `8088` and terminate TLS there. Keep
`FRONTEND_BASE_URL` in sync with the public URL.

### Local development (no Docker)

```sh
# Backend (reads the same env vars, defaults to localhost)
cd movewiz-backend && pip install -r requirements.txt && python run.py

# Frontend (Vite dev server)
cd movewiz-frontend && npm install
echo "VITE_BACKEND_BASE_URL=http://localhost:3000" > .env
npm run dev
```

In dev mode the frontend calls the backend directly, so the backend must allow
the Vite origin via `CORS_ALLOWED_ORIGINS`.

## Customization: what is specific to movewiz.fr

The backend contains no reference to the domain. On the frontend, a few
files carry the production domain and contact details — edit them if you fork
or rebrand:

| File                                            | What's hardcoded                                       |
|-------------------------------------------------|---------------------------------------------------------|
| `movewiz-frontend/src/pages/Questions.vue`      | `SITE = 'https://movewiz.fr'` (canonical/SEO URLs), `contact@movewiz.fr` |
| `movewiz-frontend/src/components/FooterBar.vue` | `contact@movewiz.fr`                                    |
| `movewiz-frontend/src/i18n/locales/_legalBodyFr.ts` | Legal notice: association name, domain, publication director |
| `movewiz-frontend/index.html`                   | Page `<title>` and meta description (MoveWiz branding, not domain-specific) |

Everything else domain-related is already parameterized:

- `sitemap.xml` / `robots.txt` are rendered from templates at container start using `FRONTEND_BASE_URL`.
- Email links are built by the backend from `FRONTEND_BASE_URL`.
- The API base URL is relative (`/api/`) in production; `VITE_BACKEND_BASE_URL` is only for local dev.
