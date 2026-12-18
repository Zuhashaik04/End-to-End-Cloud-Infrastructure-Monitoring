#!/usr/bin/env bash
# Build the CloudOps Flask application Docker image safely.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

if [[ -f "${PROJECT_ROOT}/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "${PROJECT_ROOT}/.env"
  set +a
fi

IMAGE_NAME="${IMAGE_NAME:-cloud-ops-app}"
IMAGE_TAG="${IMAGE_TAG:-1.2.0}"

command -v docker >/dev/null 2>&1 || { echo "Error: docker is required." >&2; exit 1; }

echo "[build] Building ${IMAGE_NAME}:${IMAGE_TAG} using docker/Dockerfile..."
docker build \
  -t "${IMAGE_NAME}:${IMAGE_TAG}" \
  -f "${PROJECT_ROOT}/docker/Dockerfile" \
  "${PROJECT_ROOT}"

echo "[build] Successfully built ${IMAGE_NAME}:${IMAGE_TAG}"
