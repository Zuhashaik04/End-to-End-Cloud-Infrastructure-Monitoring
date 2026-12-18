#!/usr/bin/env bash
# Collect Linux system administration health diagnostics (CPU, memory, disk, network, services).
set -euo pipefail

echo "=== Host & Uptime ==="
uname -a
uptime

echo ""
echo "=== Memory Usage ==="
free -h 2>/dev/null || vm_stat 2>/dev/null || echo "Memory command unavailable"

echo ""
echo "=== Disk Utilization ==="
df -h /

echo ""
echo "=== Listening Ports (TCP) ==="
ss -tlnp 2>/dev/null || netstat -tln 2>/dev/null || echo "Socket inspection tool unavailable"

echo ""
echo "=== Docker Container Status ==="
if command -v docker >/dev/null 2>&1; then
  docker ps --filter "name=cloudops-" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" || true
else
  echo "Docker not installed."
fi
