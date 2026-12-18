# Incident Report: Memory Exhaustion (Simulated Scenario)

> **Simulation Notice:** This document describes a **controlled, simulated memory pressure test**. No real production outage occurred.

- **Incident ID:** SIM-INC-005
- **Severity:** Critical (SEV-1)
- **Component:** Host Memory / Container Memory Limit (`256Mi` in Kubernetes)

## Description
Simulated memory pressure raised host memory usage past `85%` (or pushed a container past its `256Mi` cgroup limit, triggering an OOMKill).

## Symptoms
- Host available memory dropped sharply; swap/page fault activity increased.
- Container terminated with `OOMKilled: true` and exit code `137` if cgroup limit was breached.

## Detection
- `python3 automation/incident_detector.py` reported `MEMORY_WARNING` (>= `80%`) or `MEMORY_CRITICAL` (>= `92%`).

## Monitoring Alerts
- **Prometheus Alert:** `HighMemoryUtilization` (`severity: critical`) fired when `(1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes) * 100 > 85` for `2m`.
- **Prometheus Alert:** `KubernetesPodRestarting` if a Pod restarted due to OOMKill.

## Investigation Commands
```bash
free -m
ps aux --sort=-%mem | head -n 15
docker stats --no-stream
kubectl describe pod -n cloud-ops <pod-name> | grep -i -A 5 "State\|Last State"
```

## Sample Simulated Logs
```text
Last State:     Terminated
  Reason:       OOMKilled
  Exit Code:    137
```

## Root Cause
Simulated memory allocation exceeded container memory limits (`256Mi`) or host threshold (`85%`).

## Resolution
1. Stop the simulated memory allocation workload.
2. Inspect application memory footprint; adjust Kubernetes `resources.limits.memory` if legitimate traffic requires more headroom.
3. Verify Pod/container stabilizes with no further OOMKills.

## Recovery Verification
- `free -h` shows normal available memory; Grafana "Memory Usage (%)" returns below `75%`; `HighMemoryUtilization` resolves.

## Prevention
- Always configure container memory `requests` and `limits`.
- Monitor `HighMemoryUtilization` and `HPA` memory target (`80%`).
