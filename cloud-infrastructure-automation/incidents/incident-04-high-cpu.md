# Incident Report: High CPU Utilization (Simulated Scenario)

> **Simulation Notice:** This document describes a **controlled, simulated CPU load test**. No real production outage occurred.

- **Incident ID:** SIM-INC-004
- **Severity:** Warning (SEV-3)
- **Component:** Compute Host / Kubernetes Node

## Description
Sustained synthetic CPU load (`stress-ng --cpu 2 --timeout 180s` or Python busy-loop test) pushed host CPU utilization above `80%` for more than 2 minutes.

## Symptoms
- Grafana "CPU Usage (%)" graph climbed above the `80%` orange/red threshold.
- Elevated application p95 response latency on `/info` and `/`.
- In Kubernetes with Metrics Server enabled, HPA began scaling `cloudops-app` replicas upward (from `2` toward `5`).

## Detection
- `python3 automation/incident_detector.py` reported `CPU_WARNING` (>= `75%`) or `CPU_CRITICAL` (>= `90%`).

## Monitoring Alerts
- **Prometheus Alert:** `HighCPUUtilization` (`severity: warning`) fired after `2m` above `80%`.

## Investigation Commands
```bash
./scripts/check_server_health.sh
python3 automation/infrastructure_monitor.py
top -bn1 | head -n 20
kubectl top pods -n cloud-ops
kubectl get hpa -n cloud-ops
```

## Sample Simulated Logs
```text
Incident Detection Status: WARNING (1 finding(s))
  - [WARNING] CPU_WARNING: CPU utilization exceeded warning threshold (>= 75.0%) (value=86.4%)
```

## Root Cause
Controlled synthetic CPU stress test consumed available CPU cycles.

## Resolution
1. Terminate the controlled stress workload (`pkill stress-ng` or wait for its `--timeout` to expire).
2. In Kubernetes, verify HPA automatically scales replicas back down once CPU drops below `70%`.

## Recovery Verification
- Verify CPU utilization drops below `50%` in Grafana and `python3 automation/incident_detector.py` returns `OK` (exit code `0`).

## Prevention
- Set accurate Kubernetes CPU `requests` (`100m`) and `limits` (`300m`) to prevent noisy-neighbor starvation.
- Keep HPA enabled (`minReplicas: 2`, `maxReplicas: 5`).
