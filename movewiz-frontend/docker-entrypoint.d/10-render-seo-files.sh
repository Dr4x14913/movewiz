#!/bin/sh
# Renders sitemap.xml and robots.txt from their .template files using
# FRONTEND_BASE_URL (provided at runtime via compose env_file), so the
# production URL is never baked into the image. Runs at container start,
# before nginx, via the official nginx image's /docker-entrypoint.d hook.
set -e

# Strip a trailing slash so template URLs never contain "//".
SITE_URL="${FRONTEND_BASE_URL%/}"
export SITE_URL

if [ -z "$SITE_URL" ]; then
    echo "[entrypoint] WARNING: FRONTEND_BASE_URL is empty — sitemap.xml and robots.txt will contain invalid URLs." >&2
fi

HTML_DIR=/usr/share/nginx/html

for name in sitemap.xml robots.txt; do
    # Templates are removed after the first render; on container restarts
    # they no longer exist, and the rendered files are already in place.
    if [ ! -f "$HTML_DIR/$name.template" ]; then
        echo "[entrypoint] $name.template already rendered, skipping."
        continue
    fi
    # Only substitute SITE_URL so unrelated "$" characters stay untouched.
    envsubst '${SITE_URL}' \
        < "$HTML_DIR/$name.template" \
        > "$HTML_DIR/$name"
    rm -f "$HTML_DIR/$name.template"
done

echo "[entrypoint] Rendered sitemap.xml and robots.txt (SITE_URL='${SITE_URL}')."
