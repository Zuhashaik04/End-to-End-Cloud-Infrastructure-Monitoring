# Incident Report: Network Connectivity Failure (Simulated Scenario)

> **Simulation Notice:** This document describes a **controlled, simulated network isolation test**. No real production outage occurred.

- **Incident ID:** SIM-INC-006
- **Severity:** Critical (SEV-1)
- **Component:** Docker Bridge Network / Kubernetes NetworkPolicy / AWS Security Group

## Description
Simulated network disruption between Prometheus and the Flask application (e.g., disconnecting `cloudops-flask-app` from `cloudops-network` or applying an overly restrictive NetworkPolicy).

## Symptoms
- Flask app container remained `Up`, but Prometheus target `flask-app` showed state `DOWN` (`context deadline exceeded` or `connection refused`).
- Grafana panels for "Application Request Rate" and "Response Latency" stopped receiving fresh data points.

## Detection
- Prometheus `/targets` page showed `flask-app` state `DOWN`.
- `python3 automation/health_checker.py --include-monitoring` reported scrape/endpoint reachability failures.

## Monitoring Alerts
- **Prometheus Alert:** `ApplicationUnavailable` (`up{job="flask-app"} == 0`).

## Investigation Commands
```bash
docker network inspect cloudops-network
docker exec cloudops-prometheus wget -qO- http://flask-app:5000/health
kubectl get networkpolicy -n cloud-ops
kubectl get endpoints cloudops-app-service -n cloud-ops
```

## Sample Simulated Logs
```text
Get "http://flask-app:5000/metrics": dial tcp: lookup flask-app on 127.0.0.11:53: no such host
```

## Root Cause
Container was detached from the shared `cloudops-network` bridge (or DNS/port ingress was blocked by firewall/NetworkPolicy rules).

## Resolution
1. Reconnect the container or recreate via Docker Compose:
   ```bash
   docker network connect cloudops-network cloudops-flask-app
   # or:
   docker compose up -d
   ```
2. In Kubernetes, verify `cloudops-app-network-policy` permits TCP `5000` ingress and DNS (`UDP/TCP 53`) egress.

## Recovery Verification
- Confirm Prometheus `/targets` reports `flask-app` as `UP` and `curl http://127.0.0.1:5000/metrics` succeeds.

## Prevention
- Manage service networks declaratively via `docker-compose.yml` and Terraform Security Groups.
- Test NetworkPolicy changes in staging before enforcing on production namespaces.
