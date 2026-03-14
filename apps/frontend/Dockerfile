# Stage 1: build
FROM node:20-alpine AS builder

WORKDIR /app

# Fichiers de dépendances
COPY package.json package-lock.json* ./

RUN npm ci

COPY . .

# URL de l'API au build (à surcharger en CI/prod)
ARG NUXT_PUBLIC_API_BASE=http://localhost:8000/api/v1
ENV NUXT_PUBLIC_API_BASE=$NUXT_PUBLIC_API_BASE

RUN npm run build

# Stage 2: run
FROM node:20-alpine AS runner

WORKDIR /app

ENV NODE_ENV=production
ENV NITRO_HOST=0.0.0.0
ENV NITRO_PORT=3000

# Utilisateur non-root
RUN addgroup --system --gid 1001 nuxt && \
    adduser --system --uid 1001 nuxt

COPY --from=builder --chown=nuxt:nuxt /app/.output ./.output

USER nuxt

EXPOSE 3000

CMD ["node", ".output/server/index.mjs"]
