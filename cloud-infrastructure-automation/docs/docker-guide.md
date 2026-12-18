# Docker Guide

## Dockerfiles Provided
- `application/Dockerfile`: Builds directly from `./application` context (used by root `docker-compose.yml`).
- `docker/Dockerfile`: Builds from repository root context (used by `docker/docker-compose.yml`, `scripts/build_image.sh`, and CI/CD).

## Security & Reliability Features
- **Lightweight Base Image:** `python:3.11-slim-bookworm`.
- **Non-Root User:** Dedicated `appuser` (UID `10001`, GID `10001`) with `/usr/sbin/nologin`.
- **No Cache Bloat:** `PIP_NO_CACHE_DIR=1` and `.dockerignore` excludes docs, Terraform state, and `.env` files.
- **Healthcheck:** Built-in Python `urllib.request` probe against `http://127.0.0.1:5000/health`.
- **Restart Policy:** `restart: unless-stopped` on all Compose services.
- **Persistent Volumes:** Named volumes `cloudops_prometheus_data`, `cloudops_grafana_data`, and `cloudops_alertmanager_data`.

## Useful Docker Commands

```bash
# Build image via script
./scripts/build_image.sh

# Run Compose from project root
docker compose up -d --build

# Or run Compose from docker/ directory
docker compose -f docker/docker-compose.yml --env-file .env up -d --build

# Inspect container health & logs
docker inspect --format='{{json .State.Health}}' cloudops-flask-app
docker compose logs -f flask-app
```
