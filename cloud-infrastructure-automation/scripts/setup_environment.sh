#!/usr/bin/env bash
# Verify required tools and prepare local .env configuration for the project.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

log() { printf '[setup] %s\n' "$*"; }
warn() { printf '[setup][WARN] %s\n' "$*" >&2; }

check_cmd() {
  local cmd="$1"
  local required="${2:-required}"
  if command -v "$cmd" >/dev/null 2>&1; then
    log "Found ${cmd}: $(command -v "$cmd")"
  elif [[ "$required" == "required" ]]; then
    warn "Missing required tool: ${cmd}"
    return 1
  else
    warn "Optional tool not found: ${cmd}"
  fi
}

main() {
  log "Checking prerequisites in ${PROJECT_ROOT}..."
  local missing=0
  check_cmd docker required || missing=1
  check_cmd python3 required || missing=1
  check_cmd curl required || missing=1
  check_cmd kubectl optional
  check_cmd minikube optional

  if docker compose version >/dev/null 2>&1; then
    log "Found Docker Compose plugin: $(docker compose version --short 2>/dev/null || echo 'available')"
  else
    warn "Docker Compose v2 plugin ('docker compose') not available."
    missing=1
  fi

  if [[ ! -f "${PROJECT_ROOT}/.env" && -f "${PROJECT_ROOT}/.env.example" ]]; then
    cp "${PROJECT_ROOT}/.env.example" "${PROJECT_ROOT}/.env"
    log "Created .env from .env.example. Update GF_SECURITY_ADMIN_PASSWORD in .env before exposing Grafana."
  elif [[ -f "${PROJECT_ROOT}/.env" ]]; then
    log ".env already exists; leaving untouched."
  fi

  if [[ "$missing" -ne 0 ]]; then
    warn "One or more required tools are missing. Install them before running start_services.sh."
    exit 1
  fi

  log "Environment verification completed successfully."
}

main "$@"
