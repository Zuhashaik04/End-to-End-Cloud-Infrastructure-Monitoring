# Local Deployment Guide

Local deployment using Docker Compose is the **default, zero-cost** path for running the full stack.

## 1. Start the Stack

```bash
cp -n .env.example .env
./scripts/start_services.sh
```

## 2. Verify Running Services

```bash
docker compose ps
./scripts/check_application_health.sh
python3 automation/health_checker.py --include-monitoring
```

## 3. Access Endpoints

| Service | URL | Binding |
| --- | --- | --- |
| Flask Dashboard | `http://127.0.0.1:5000` | `0.0.0.0:5000` |
| Grafana UI | `http://127.0.0.1:3000` | `0.0.0.0:3000` |
| Prometheus UI | `http://127.0.0.1:9090` | `127.0.0.1:9090` |
| Alertmanager UI | `http://127.0.0.1:9093` | `127.0.0.1:9093` |
| Node Exporter Metrics | `http://127.0.0.1:9100/metrics` | `127.0.0.1:9100` |

## 4. Stop or Clean Up

```bash
# Stop containers (preserves Grafana/Prometheus data volumes)
./scripts/stop_services.sh

# Remove containers & project network (keeps volumes unless REMOVE_VOLUMES=true)
./scripts/cleanup_environment.sh
```
