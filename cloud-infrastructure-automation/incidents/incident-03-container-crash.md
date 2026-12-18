# Incident Report: Docker Container Crash (Simulated Scenario)

> **Simulation Notice:** This document describes a **controlled, simulated incident** where the application process inside a container is terminated. No real production outage occurred.

- **Incident ID:** SIM-INC-003
- **Severity:** Critical (SEV-1)
- **Component:** Container Runtime (`cloudops-flask-app` / `cloudops-app` container)

## Description
The main Gunicorn/Flask process inside the running container was terminated (simulated `SIGKILL`), causing the container to exit unexpectedly.

## Symptoms
- Container exited with code `137` (`SIGKILL`) or `1`.
- Docker `restart: unless-stopped` or Kubernetes `restartPolicy: Always` restarted the container, incrementing the restart counter.

## Detection
- `docker ps` showed restart count increasing or brief `Restarting` state.
- In Kubernetes, `RESTARTS` column incremented in `kubectl get pods -n cloud-ops`.

## Monitoring Alerts
- **Prometheus Alert:** `KubernetesPodRestarting` (`severity: warning`) triggered via `increase(kube_pod_container_status_restarts_total{namespace="cloud-ops"}[15m]) > 0`.
- **Prometheus Alert:** `ApplicationUnavailable` if the container remained down > `1m`.

## Investigation Commands
```bash
docker inspect cloudops-flask-app --format '{{.State.ExitCode}} {{.RestartCount}} {{.State.OOMKilled}}'
docker logs --tail=100 cloudops-flask-app
kubectl logs -n cloud-ops <pod-name> --previous
```

## Sample Simulated Logs
```text
[CRITICAL] Worker (pid:12) was sent SIGKILL! Perhaps out of memory?
Exit Code: 137 | RestartCount: 1
```

## Root Cause
Simulated sudden termination of PID 1 inside the container (representative of unhandled fatal exceptions or `SIGKILL` signals).

## Resolution
- **Automatic:** Docker `restart: unless-stopped` (or Kubernetes `kubelet` with `restartPolicy: Always`) restarted the container automatically.
- **Controlled Automation Fallback:** If a stopped container is not under an auto-restart policy, `python3 automation/recovery_manager.py restart-docker` performs bounded recovery with cooldown protection.

## Recovery Verification
```bash
./scripts/check_application_health.sh
docker ps --filter "name=cloudops-flask-app"
```

## Prevention
- Configure graceful `SIGTERM` handling (implemented in `application/app.py`).
- Enforce memory limits and inspect `--previous` container logs on every restart event.
