#!/usr/bin/env bash
# Probe Flask application endpoints (/health, /ready, /version, /info, /metrics).
set -euo pipefail

APP_URL="${APP_URL:-http://127.0.0.1:5000}"

command -v curl >/dev/null 2>&1 || { echo "Error: curl is required." >&2; exit 1; }

FAILED=0
for endpoint in /health /ready /version /info /metrics; do
  code=$(curl -sS -o /dev/null -w "%{http_code}" --max-time 5 "${APP_URL}${endpoint}" || echo "000")
  if [[ "$code" == "200" ]]; then
    printf '[PASS] %s%s -> HTTP %s\n' "${APP_URL}" "${endpoint}" "${code}"
  else
    printf '[FAIL] %s%s -> HTTP %s\n' "${APP_URL}" "${endpoint}" "${code}" >&2
    FAILED=1
  fi
done

exit "${FAILED}"
