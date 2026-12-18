# Troubleshooting Guide

## Common Issues & Diagnostic Commands

### 1. Docker Compose fails because `GF_SECURITY_ADMIN_PASSWORD` is unset
- **Cause:** `.env` file was not created from `.env.example`.
- **Fix:** Run `cp .env.example .env` (or `./scripts/setup_environment.sh`) and set `GF_SECURITY_ADMIN_PASSWORD`.

### 2. Flask container exits immediately or fails `/health`
- **Check logs:** `docker compose logs --tail=100 flask-app`
- **Check env flags:** Ensure `SIMULATE_UNHEALTHY=false` and `SIMULATE_NOT_READY=false` in `.env`.

### 3. Prometheus shows `flask-app` target `DOWN`
- Verify both containers share `cloudops-network`: `docker network inspect cloudops-network`.
- Test connectivity from Prometheus: `docker exec cloudops-prometheus wget -qO- http://flask-app:5000/metrics`.

### 4. Kubernetes HPA shows `<unknown>` for CPU/Memory targets
- **Cause:** Kubernetes Metrics Server is not installed.
- **Fix (Minikube):** `minikube addons enable metrics-server`.

### 5. Kubernetes Pods stay in `ErrImageNeverPull` or `ImagePullBackOff` on Minikube
- **Cause:** Image was built on host Docker instead of Minikube's Docker daemon.
- **Fix:** Run `eval $(minikube docker-env)` and rebuild `./scripts/build_image.sh`.

### 6. Generate Full Diagnostic Bundle
```bash
./scripts/generate_incident_report.sh
```
See simulated incident playbooks in `incidents/` for detailed step-by-step drills.
