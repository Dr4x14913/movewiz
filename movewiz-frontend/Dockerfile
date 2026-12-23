# Build stage
FROM node:24-alpine AS build

ARG VITE_TURNSTILE_SITE_KEY
ENV VITE_TURNSTILE_SITE_KEY=$VITE_TURNSTILE_SITE_KEY

WORKDIR /app

RUN apk add --no-cache chromium
ENV PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium-browser
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build-only && npm run prerender

# Production stage
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY templates/sitemap.xml.template templates/robots.txt.template /usr/share/nginx/html/
COPY docker-entrypoint.d/10-render-seo-files.sh /docker-entrypoint.d/
RUN chmod +x /docker-entrypoint.d/10-render-seo-files.sh
COPY nginx/default.conf.template /etc/nginx/templates/default.conf.template
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
