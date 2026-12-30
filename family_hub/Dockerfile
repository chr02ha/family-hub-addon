# Builds Family Hub from the source tag matching the add-on version.
# The Supervisor passes BUILD_VERSION (the add-on version) and the args from build.yaml.

# Stage 0: fetch the source at the release tag (git only lives in this stage).
FROM node:26-trixie-slim@sha256:a74d637856659a6f5bb7e8e815a0c9c0be1901711ae0d0279c1e8a53e8d0c27e AS src
ARG BUILD_VERSION
ARG FAMILY_HUB_REPO=https://github.com/chr02ha/family-hub.git
ARG FAMILY_HUB_COMMIT=""
# Debian package versions move with the pinned base image.
# hadolint ignore=DL3008
RUN apt-get update \
 && apt-get install -y --no-install-recommends git ca-certificates \
 && rm -rf /var/lib/apt/lists/*
# SECURITY: build the exact release tag, optionally verified against a pinned commit (build.yaml).
RUN git clone --depth 1 --branch "v${BUILD_VERSION}" "${FAMILY_HUB_REPO}" /src \
 && if [ -n "${FAMILY_HUB_COMMIT}" ]; then \
      test "$(git -C /src rev-parse HEAD)" = "${FAMILY_HUB_COMMIT}" || { echo "commit mismatch" >&2; exit 1; }; \
    fi \
 && rm -rf /src/.git \
 && mkdir -p /src/translations  # releases before the translations/ folder have none

# Stage 1: build the web UI.
FROM node:26-trixie-slim@sha256:a74d637856659a6f5bb7e8e815a0c9c0be1901711ae0d0279c1e8a53e8d0c27e AS web
WORKDIR /build
# SECURITY: npm ci installs exactly the reviewed lockfile.
COPY --from=src /src/web/package.json /src/web/package-lock.json ./
# The version is the reviewed `packageManager` of package.json.
# hadolint ignore=DL3016
RUN npm install --global "$(node -p "require('./package.json').packageManager")"
RUN npm ci --no-audit --no-fund
COPY --from=src /src/web/ ./
# The web build reads the languages from ../../../translations.
COPY --from=src /src/translations /translations
RUN npm run build

# Stage 2: backend dependencies (only `sharp`, for the photo frame; no install scripts, no dev dependencies).
FROM node:26-trixie-slim@sha256:a74d637856659a6f5bb7e8e815a0c9c0be1901711ae0d0279c1e8a53e8d0c27e AS backend-deps
WORKDIR /deps
COPY --from=src /src/package.json /src/package-lock.json ./
# The version is the reviewed `packageManager` of package.json.
# hadolint ignore=DL3016
RUN npm install --global "$(node -p "require('./package.json').packageManager")"
RUN npm ci --omit=dev --ignore-scripts --no-audit --no-fund

# Stage 3: runtime (Node built-ins otherwise).
FROM node:26-trixie-slim@sha256:a74d637856659a6f5bb7e8e815a0c9c0be1901711ae0d0279c1e8a53e8d0c27e
ARG BUILD_VERSION
# SECURITY: nothing installs packages at run time, so the bundled npm (and its own dependencies) is removed.
RUN rm -rf /usr/local/lib/node_modules/npm /usr/local/bin/npm /usr/local/bin/npx
LABEL io.hass.version="${BUILD_VERSION}" io.hass.type="addon" io.hass.arch="aarch64|amd64"
ENV NODE_ENV=production \
    PORT=8099 \
    DATA_DIR=/data \
    STATIC_DIR=/app/web \
    FH_VERSION="${BUILD_VERSION}"
WORKDIR /app
COPY --from=src /src/package.json ./
COPY --from=backend-deps /deps/node_modules ./node_modules
COPY --from=src /src/server ./server
COPY --from=web /build/dist ./web
# Runs as root: the Supervisor mounts /data root-owned.
EXPOSE 8099 8443
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s \
  CMD ["node", "-e", "fetch('http://127.0.0.1:8099/api/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"]
CMD ["node", "--experimental-strip-types", "--disable-warning=ExperimentalWarning", "server/main.ts"]
