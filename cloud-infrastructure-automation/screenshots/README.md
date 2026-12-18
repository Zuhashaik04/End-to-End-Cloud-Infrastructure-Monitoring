# Screenshots Directory

Store visual verification screenshots captured after running the stack locally or on AWS/Kubernetes:

- `01-flask-dashboard.png` — CloudOps Monitor Service dashboard (`http://127.0.0.1:5000`)
- `02-prometheus-targets.png` — Prometheus `/targets` showing healthy `flask-app` and `node-exporter` scrapes (`http://127.0.0.1:9090/targets`)
- `03-grafana-dashboard.png` — Provisioned "Cloud Infrastructure & Application Observability" dashboard (`http://127.0.0.1:3000`)
- `04-alertmanager-status.png` — Alertmanager UI and active/silenced alerts (`http://127.0.0.1:9093`)
- `05-kubernetes-self-healing.png` — `kubectl get pods -n cloud-ops` demonstrating ReplicaSet recovery
