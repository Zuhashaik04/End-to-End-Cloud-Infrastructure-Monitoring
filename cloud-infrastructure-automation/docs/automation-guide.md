# Automation Guide (Python & Bash)

## Python Automation Modules (`automation/`)

### 1. `infrastructure_monitor.py`
Summarizes CPU, memory, disk, uptime, and network statistics via `psutil`:
```bash
python3 automation/infrastructure_monitor.py
python3 automation/infrastructure_monitor.py --json
```

### 2. `health_checker.py`
Checks `/health`, `/ready`, `/version`, `/info`, `/metrics` and optionally Prometheus/Grafana/Alertmanager:
```bash
python3 automation/health_checker.py --include-monitoring
```

### 3. `incident_detector.py`
Evaluates host thresholds and application probes, returning exit code `0` (OK), `1` (Warning), or `2` (Critical):
```bash
python3 automation/incident_detector.py --json
```

### 4. `recovery_manager.py`
Executes explicitly allowlisted, non-shell recovery operations with safeguards:
- Checks if the service is already healthy before restarting.
- Enforces cooldown windows (default `120s`) and `max_retries` (default `2`) to prevent flapping.
- Verifies recovery via `/health` polling (`wait_for_recovery`).
- Supports `--dry-run` for safe testing:
```bash
python3 automation/recovery_manager.py restart-docker --container cloudops-flask-app --dry-run
python3 automation/recovery_manager.py restore-k8s-replicas --replicas 2 --dry-run
```

## Bash Operational Scripts (`scripts/`)
Run `./scripts/generate_incident_report.sh` at any time to capture a timestamped diagnostic snapshot in `reports/`.
