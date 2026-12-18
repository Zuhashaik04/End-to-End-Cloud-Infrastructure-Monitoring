#!/usr/bin/env bash
# Stop local Docker Compose services without deleting persistent monitoring volumes.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

command -v docker >/dev/null 2>&1 || { echo "Error: docker is required." >&2; exit 1; }

echo "[stop] Stopping CloudOps Docker Compose stack (preserving volumes)..."
docker compose -f "${PROJECT_ROOT}/docker-compose.yml" stop
echo "[stop] All project containers stopped."
