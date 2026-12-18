#!/usr/bin/env bash
# Start the local Docker Compose stack (Flask app, Prometheus, Grafana, Alertmanager, Node Exporter).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

command -v docker >/dev/null 2>&1 || { echo "Error: docker is required." >&2; exit 1; }
docker compose version >/dev/null 2>&1 || { echo "Error: docker compose plugin is required." >&2; exit 1; }

if [[ ! -f "${PROJECT_ROOT}/.env" ]]; then
  echo "[start] .env not found; initializing from .env.example..."
  cp "${PROJECT_ROOT}/.env.example" "${PROJECT_ROOT}/.env"
fi

echo "[start] Starting CloudOps application and monitoring stack..."
docker compose -f "${PROJECT_ROOT}/docker-compose.yml" --env-file "${PROJECT_ROOT}/.env" up -d --build

echo "[start] Services started:"
docker compose -f "${PROJECT_ROOT}/docker-compose.yml" ps
echo "[start] Flask App : http://127.0.0.1:5000"
echo "[start] Grafana   : http://127.0.0.1:3000"
echo "[start] Prometheus: http://127.0.0.1:9090 (localhost only)"
echo "[start] Alertmgr  : http://127.0.0.1:9093 (localhost only)"
