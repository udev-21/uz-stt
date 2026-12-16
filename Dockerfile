# Build from source:  docker build -t uz-stt .
# (Releases use Dockerfile.release, which packs the binaries built by the workflow.)
FROM rust:1-bookworm AS build
WORKDIR /src
COPY Cargo.toml Cargo.lock ./
COPY vendor vendor
COPY src src
COPY static static
RUN cargo build --release --bin uz-stt

FROM ubuntu:24.04
RUN apt-get update \
 && apt-get install -y --no-install-recommends ffmpeg curl ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --system --home /app --shell /usr/sbin/nologin uzstt
WORKDIR /app
COPY --from=build /src/target/release/uz-stt /usr/local/bin/uz-stt
COPY models /app/models
USER uzstt
ENV HOST=0.0.0.0 PORT=8080 MODELS_DIR=/app/models
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s CMD curl -fs http://127.0.0.1:8080/health || exit 1
ENTRYPOINT ["uz-stt"]
