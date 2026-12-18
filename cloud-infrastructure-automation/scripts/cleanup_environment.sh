#!/usr/bin/env bash
# Safely clean up ONLY resources created by this project.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
NAMESPACE="${KUBE_NAMESPACE:-cloud-ops}"
IMAGE_NAME="${IMAGE_NAME:-cloud-ops-app}"
IMAGE_TAG="${IMAGE_TAG:-1.2.0}"

echo "[cleanup] Cleaning up project-scoped resources only..."

if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  if [[ "${REMOVE_VOLUMES:-false}" == "true" ]]; then
    echo "[cleanup] Bringing down Docker Compose stack including project volumes..."
    docker compose -f "${PROJECT_ROOT}/docker-compose.yml" down -v --remove-orphans || true
  else
    echo "[cleanup] Bringing down Docker Compose containers and project network (volumes retained)..."
    docker compose -f "${PROJECT_ROOT}/docker-compose.yml" down --remove-orphans || true
  fi

  if docker image inspect "${IMAGE_NAME}:${IMAGE_TAG}" >/dev/null 2>&1; then
    echo "[cleanup] Removing project image ${IMAGE_NAME}:${IMAGE_TAG}..."
    docker image rm "${IMAGE_NAME}:${IMAGE_TAG}" || true
  fi
fi

if [[ "${CLEANUP_K8S:-false}" == "true" ]] && command -v kubectl >/dev/null 2>&1; then
  if kubectl get namespace "${NAMESPACE}" >/dev/null 2>&1; then
    echo "[cleanup] Deleting Kubernetes namespace ${NAMESPACE}..."
    kubectl delete namespace "${NAMESPACE}" --ignore-not-found=true
  fi
fi

echo "[cleanup] Completed safe project cleanup."
