# syntax=docker/dockerfile:1
FROM ghcr.io/feelpp/feelpp:noble-v0.112.0@sha256:72273ed482e3fa5fd02b943fd42812db63b8f763687b0c4265f0e80326a08015

# The build context contains the Debian package produced by this run.
USER root
RUN --mount=type=bind,target=/packages \
    apt-get update \
    && apt-get install -y --no-install-recommends /packages/*.deb \
    && rm -rf /var/lib/apt/lists/*

USER feelpp
