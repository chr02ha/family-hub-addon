# Builds Family Hub from its source repository at the tag `v<add-on version>`.
# The Supervisor passes BUILD_VERSION (the add-on version) and the args from build.yaml.

# Stage 0: fetch the source at the release tag (git only lives in this stage).
FROM node:22-bookworm-slim AS src
ARG BUILD_VERSION=0.1.0
ARG FAMILY_HUB_REPO=https://gitlab.com/chr02ha/family-hub.git
ARG FAMILY_HUB_COMMIT=""
RUN apt-get update \
 && apt-get install -y --no-install-recommends git ca-certificates \
 && rm -rf /var/lib/apt/lists/*
# SECURITY: a fixed tag, optionally verified against a pinned commit (build.yaml).
RUN git clone --depth 1 --branch "v${BUILD_VERSION}" "${FAMILY_HUB_REPO}" /src \
 && if [ -n "${FAMILY_HUB_COMMIT}" ]; then \
      test "$(git -C /src rev-parse HEAD)" = "${FAMILY_HUB_COMMIT}" || { echo "commit mismatch" >&2; exit 1; }; \
    fi \
 && rm -rf /src/.git

# Stage 1: build the web UI.
FROM node:22-bookworm-slim AS web
WORKDIR /build
# SECURITY: npm ci installs exactly the reviewed lockfile.
COPY --from=src /src/web/package.json /src/web/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY --from=src /src/web/ ./
RUN npm run build

# Stage 2: backend dependencies (only `sharp`, for the photo frame; no install scripts, no dev dependencies).
FROM node:22-bookworm-slim AS backend-deps
WORKDIR /deps
COPY --from=src /src/package.json /src/package-lock.json ./
RUN npm ci --omit=dev --ignore-scripts --no-audit --no-fund

# Stage 3: runtime (Node built-ins otherwise).
FROM node:22-bookworm-slim
ARG BUILD_VERSION=0.1.0
LABEL io.hass.version="${BUILD_VERSION}" io.hass.type="addon" io.hass.arch="aarch64|amd64"
ENV NODE_ENV=production \
    PORT=8099 \
    DATA_DIR=/data \
    STATIC_DIR=/app/web
WORKDIR /app
COPY --from=src /src/package.json ./
COPY --from=backend-deps /deps/node_modules ./node_modules
COPY --from=src /src/server ./server
COPY --from=web /build/dist ./web
# Runs as root: the Supervisor mounts /data root-owned.
EXPOSE 8099
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s \
  CMD node -e "fetch('http://127.0.0.1:8099/api/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
CMD ["node", "--experimental-strip-types", "--disable-warning=ExperimentalWarning", "server/main.ts"]
