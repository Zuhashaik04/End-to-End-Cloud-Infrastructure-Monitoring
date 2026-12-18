#!/usr/bin/env bash
# Generate a timestamped diagnostic incident report under reports/.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
REPORT_DIR="${PROJECT_ROOT}/reports"
TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"
REPORT_FILE="${REPORT_DIR}/incident-report-${TIMESTAMP}.txt"
APP_URL="${APP_URL:-http://127.0.0.1:5000}"

mkdir -p "${REPORT_DIR}"

{
  echo "===================================================================="
  echo "CloudOps Incident Diagnostic Report"
  echo "Generated UTC: ${TIMESTAMP}"
  echo "===================================================================="
  echo ""
  echo "--- Server Health ---"
  bash "${SCRIPT_DIR}/check_server_health.sh" || true
  echo ""
  echo "--- Application Endpoint Checks ---"
  bash "${SCRIPT_DIR}/check_application_health.sh" || true
  echo ""
  echo "--- Application /info Payload ---"
  if command -v curl >/dev/null 2>&1; then
    curl -sS --max-time 5 "${APP_URL}/info" || echo "Unavailable"
  fi
  echo ""
  echo "--- Docker Compose Logs (tail 50) ---"
  if command -v docker >/dev/null 2>&1 && [[ -f "${PROJECT_ROOT}/docker-compose.yml" ]]; then
    docker compose -f "${PROJECT_ROOT}/docker-compose.yml" logs --tail=50 2>&1 || true
  fi
  echo ""
  echo "--- Kubernetes Cluster Health (if configured) ---"
  if command -v kubectl >/dev/null 2>&1 && kubectl cluster-info >/dev/null 2>&1; then
    bash "${SCRIPT_DIR}/check_cluster_health.sh" || true
  else
    echo "No active Kubernetes cluster detected."
  fi
} > "${REPORT_FILE}"

echo "[report] Incident diagnostic report written to: ${REPORT_FILE}"
