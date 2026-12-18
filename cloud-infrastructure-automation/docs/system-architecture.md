# System Architecture

## End-to-End Flow

1. **Application Layer (`application/`):** Python Flask service running behind Gunicorn on port `5000`, exposing `/`, `/health`, `/ready`, `/version`, `/info`, and `/metrics`.
2. **Container Layer (`docker/` & `docker-compose.yml`):** Packages the app as a non-root user (`appuser`, UID `10001`) and networks it with Prometheus, Alertmanager, Node Exporter, and Grafana on `cloudops-network`.
3. **Orchestration Layer (`kubernetes/`):** Deploys 2 replicas in namespace `cloud-ops` with liveness/readiness probes, `ResourceQuota`, `HorizontalPodAutoscaler`, optional `NetworkPolicy`, optional `Ingress`, and `kube-state-metrics`.
4. **Monitoring & Alerting (`monitoring/`):** Prometheus scrapes targets every `15s`, evaluates 8 alert rules in `alerts.yml`, sends alerts to Alertmanager (`alertmanager.yml`), and serves Grafana (`cloud-infrastructure.json`).
5. **Automation & Self-Healing (`automation/` & `scripts/`):** Bash operational scripts and Python diagnostics (`infrastructure_monitor.py`, `health_checker.py`, `incident_detector.py`, `recovery_manager.py`).
6. **AWS Cloud Layer (`aws/`):** Terraform configuration (`aws/terraform/`) and guides for VPC, Public/Private Subnets, Security Groups, IAM least-privilege roles, EC2 Ubuntu host, ECR, and optional EKS.

## Architecture Diagrams
- [complete-architecture.mmd](../diagrams/complete-architecture.mmd)
- [application-deployment.mmd](../diagrams/application-deployment.mmd)
- [monitoring-workflow.mmd](../diagrams/monitoring-workflow.mmd)
- [incident-recovery.mmd](../diagrams/incident-recovery.mmd)
- [aws-infrastructure.mmd](../diagrams/aws-infrastructure.mmd)
- [kubernetes-architecture.mmd](../diagrams/kubernetes-architecture.mmd)
- [cicd-workflow.mmd](../diagrams/cicd-workflow.mmd)
