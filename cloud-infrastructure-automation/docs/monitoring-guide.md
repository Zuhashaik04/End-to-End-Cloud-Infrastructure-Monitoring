# Monitoring Guide (Prometheus & Grafana)

## Prometheus Scrape Targets (`monitoring/prometheus/prometheus.yml`)
- `prometheus`: `localhost:9090` (self-monitoring)
- `node-exporter`: `node-exporter:9100` (Linux CPU, memory, disk, network, uptime)
- `flask-app`: `flask-app:5000/metrics` (HTTP request counts, latency histogram, liveness/readiness gauges, uptime)
- `kube-state-metrics`: `kube-state-metrics.cloud-ops.svc.cluster.local:8080` (Kubernetes Pod phase, readiness, container restarts)

## Grafana Provisioning
- Datasource auto-provisioned via `monitoring/grafana/provisioning/datasources/datasource.yml` (`uid: prometheus`).
- Dashboard auto-loaded from `monitoring/grafana/dashboards/cloud-infrastructure.json` via `monitoring/grafana/provisioning/dashboards/dashboard.yml`.
- Default refresh: `15s`; default range: `Last 1 hour`.

## Accessing Grafana Locally
1. Open `http://127.0.0.1:3000`.
2. Sign in with `GF_SECURITY_ADMIN_USER` and `GF_SECURITY_ADMIN_PASSWORD` defined in your `.env` file.
3. Open **Dashboards -> Cloud Infrastructure -> Cloud Infrastructure & Application Observability**.
