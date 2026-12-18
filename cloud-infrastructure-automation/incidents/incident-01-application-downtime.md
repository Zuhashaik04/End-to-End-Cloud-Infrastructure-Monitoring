# Incident Report: Application Downtime (Simulated Scenario)

> **Simulation Notice:** This document describes a **controlled, simulated incident** designed to practice and verify detection, investigation, and recovery procedures. No real production outage occurred.

- **Incident ID:** SIM-INC-001
- **Severity:** Critical (SEV-1)
- **Component:** Flask Application (`cloudops-flask-app`)

## Description
During a simulated outage test, the Flask application container stopped responding on port `5000`, causing HTTP `503`/connection-refused responses on `/` and `/health`.

## Symptoms
- `curl http://127.0.0.1:5000/health` returned connection refused or HTTP `503`.
- Grafana "Application Availability" panel switched from `UP` to `DOWN`.

## Detection
- Automated check via `./scripts/check_application_health.sh` exited with code `1`.
- `python3 automation/health_checker.py` flagged `/health` and `/ready` as failing.

## Monitoring Alerts
- **Prometheus Alert:** `ApplicationUnavailable` (`severity: critical`) triggered after `1m` (`up{job="flask-app"} == 0 or app_health_status == 0`).
- **Alertmanager Route:** Routed to `critical-alerts` receiver.

## Investigation Commands
```bash
./scripts/check_application_health.sh
docker compose ps
docker compose logs --tail=50 flask-app
python3 automation/incident_detector.py --json
```

## Sample Simulated Logs
```text
[FAIL] http://127.0.0.1:5000/health -> HTTP 503
{"timestamp": "2026-12-18T06:15:00Z", "level": "INFO", "logger": "cloudops_app", "message": "HTTP request processed", "path": "/health", "status_code": 503}
```

## Root Cause
In the simulation, either `SIMULATE_UNHEALTHY=true` was injected into the container environment or the `cloudops-flask-app` container was explicitly stopped (`docker stop cloudops-flask-app`).

## Resolution
1. For a stopped local Docker container, run controlled recovery:
   ```bash
   python3 automation/recovery_manager.py restart-docker --container cloudops-flask-app
   ```
2. If triggered by `SIMULATE_UNHEALTHY=true`, reset `SIMULATE_UNHEALTHY=false` in `.env` and recreate the container with `docker compose up -d flask-app`.

## Recovery Verification
```bash
./scripts/check_application_health.sh
curl -s http://127.0.0.1:5000/health
```
Confirm HTTP `200`, `{"status": "healthy"}`, and Prometheus `ApplicationUnavailable` alert clears.

## Prevention
- Enforce Docker `HEALTHCHECK` and Kubernetes `livenessProbe`/`readinessProbe`.
- Run multiple replicas (`replicas: 2`) in Kubernetes so single-instance failure causes zero downtime.
