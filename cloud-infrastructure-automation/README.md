# End-to-End Cloud Infrastructure Deployment, Monitoring and Automated Incident Recovery Using AWS, Docker, Kubernetes, Prometheus and Grafana

A complete, beginner-friendly, production-inspired cloud infrastructure project demonstrating how organizations containerize, deploy, monitor, alert, troubleshoot, and recover cloud-hosted applications across Linux, Docker, Kubernetes, and AWS.

---

## Problem Statement

Deploying an application is only half of modern cloud operations. Without real-time observability, actionable alerting, reproducible infrastructure-as-code, and tested recovery workflows, minor host resource exhaustion, container crashes, or bad deployments quickly escalate into prolonged outages. This project simulates a company's end-to-end cloud environment with local-first execution and an optional AWS deployment path.

## Objectives

- Build an instrumented Python Flask microservice exposing operational health, readiness, version, diagnostics, and Prometheus `/metrics`.
- Containerize the service securely (non-root user, lightweight base image, healthchecks) and orchestrate a complete local monitoring stack via Docker Compose.
- Deploy and self-heal the application on Kubernetes (Minikube locally, optional Amazon EKS) using ReplicaSets, liveness/readiness probes, ResourceQuotas, NetworkPolicies, and HPA.
- Design least-privilege AWS cloud infrastructure (VPC, Public/Private Subnets, Security Groups, IAM, EC2, ECR) using modular Terraform files.
- Automate health checks, threshold-based incident detection, diagnostic reporting, and bounded recovery using Python and Bash.
- Validate everything continuously with a GitHub Actions CI/CD pipeline that supports both validation-only mode and AWS ECR/EKS delivery.

## Key Features

- **Instrumented Flask Web Dashboard (`application/`):** Live system overview UI plus `/health`, `/ready`, `/version`, `/info`, and `/metrics` endpoints, structured JSON logging, and graceful `SIGTERM` handling.
- **Full Observability Stack (`monitoring/`):** Prometheus (`v2.53.1`), Node Exporter (`v1.8.2`), Alertmanager (`v0.27.0`), `kube-state-metrics` (`v2.13.0`), and an auto-provisioned 11-panel Grafana (`11.1.0`) dashboard.
- **8 Actionable Alert Rules:** Covers CPU, memory, root disk, Node Exporter availability, application availability, HTTP p95 latency, Pod restarts, and Pod readiness.
- **Kubernetes Self-Healing (`kubernetes/`):** Liveness/readiness probes, ReplicaSet reconciliation, `HorizontalPodAutoscaler`, `ResourceQuota`, `NetworkPolicy`, and optional NGINX `Ingress`.
- **Safe Python & Bash Automation (`automation/`, `scripts/`):** `psutil` host monitoring, HTTP endpoint checks, incident thresholding, bounded non-shell recovery (`recovery_manager.py` with cooldowns/retry caps), and timestamped incident report generation.
- **7 Simulated Incident Playbooks (`incidents/`):** Realistic investigation commands, sample logs, root causes, resolutions, and prevention steps.

## Technologies & Versions

| Layer | Technology | Selected Version / Standard |
| --- | --- | --- |
| Cloud (IaC) | AWS (VPC, EC2, SG, IAM, ECR, optional EKS) | Terraform `>= 1.5.0`, AWS Provider `~> 5.50` |
| Operating System | Ubuntu Linux | `22.04 LTS` |
| Application | Python, Flask, Gunicorn, HTML/CSS | Python `3.11`, Flask `3.0.3`, Gunicorn `22.0.0` |
| Containers | Docker, Docker Compose | `python:3.11-slim-bookworm`, Compose v2 |
| Orchestration | Kubernetes (Minikube / optional EKS) | Kubernetes `1.29+` |
| Monitoring | Prometheus, Grafana, Alertmanager, Node Exporter, kube-state-metrics | `v2.53.1`, `11.1.0`, `v0.27.0`, `v1.8.2`, `v2.13.0` |
| Automation & CI/CD | Bash, Python, GitHub Actions | `pytest 8.3.2`, `psutil 6.0.0` |

## Architecture Diagram

```mermaid
flowchart TD
    Users["Users & Operators"] --> AWS["AWS Cloud Infrastructure (VPC, SG, IAM, EC2, ECR)"]
    AWS --> Linux["Ubuntu Linux Compute Environment"]
    Linux --> Docker["Docker Containers (Docker Compose)"]
    Docker --> K8s["Kubernetes Cluster (Minikube / Optional EKS)"]

    K8s --> App["Flask Application (cloudops-app)"]
    K8s --> KSM["kube-state-metrics"]
    Linux --> NE["Node Exporter"]

    App -->|"/metrics"| Prom["Prometheus Server"]
    NE -->|":9100/metrics"| Prom
    KSM -->|":8080/metrics"| Prom

    Prom --> Rules["Prometheus Alert Rules"]
    Rules --> AM["Alertmanager"]
    Prom --> Grafana["Grafana Dashboards"]
    Grafana --> Dashboard["Monitoring Dashboard (Port 3000)"]
```

Additional Mermaid diagrams are available in [`diagrams/`](diagrams/):
- [`complete-architecture.mmd`](diagrams/complete-architecture.mmd)
- [`application-deployment.mmd`](diagrams/application-deployment.mmd)
- [`monitoring-workflow.mmd`](diagrams/monitoring-workflow.mmd)
- [`incident-recovery.mmd`](diagrams/incident-recovery.mmd)
- [`aws-infrastructure.mmd`](diagrams/aws-infrastructure.mmd)
- [`kubernetes-architecture.mmd`](diagrams/kubernetes-architecture.mmd)
- [`cicd-workflow.mmd`](diagrams/cicd-workflow.mmd)

## Folder Structure

```text
cloud-infrastructure-automation/
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
├── docker-compose.yml
├── .github/workflows/ci-cd.yml
├── application/
│   ├── app.py
│   ├── config.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── tests/test_app.py
│   ├── templates/index.html
│   └── static/style.css
├── docker/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── .dockerignore
├── aws/
│   ├── architecture.md
│   ├── vpc-setup.md
│   ├── ec2-setup.md
│   ├── security-groups.md
│   ├── iam-configuration.md
│   ├── ecr-setup.md
│   ├── eks-deployment.md
│   └── terraform/
│       ├── main.tf
│       ├── variables.tf
│       ├── networking.tf
│       ├── security.tf
│       ├── compute.tf
│       ├── ecr.tf
│       ├── outputs.tf
│       ├── terraform.tfvars.example
│       └── user_data.sh.tpl
├── kubernetes/
│   ├── namespace.yaml
│   ├── configmap.yaml
│   ├── secret.example.yaml
│   ├── resource-quota.yaml
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── hpa.yaml
│   ├── network-policy.yaml
│   ├── ingress.yaml
│   └── kube-state-metrics.yaml
├── monitoring/
│   ├── prometheus/
│   │   ├── prometheus.yml
│   │   └── alerts.yml
│   ├── grafana/
│   │   ├── provisioning/datasources/datasource.yml
│   │   ├── provisioning/dashboards/dashboard.yml
│   │   └── dashboards/cloud-infrastructure.json
│   └── alertmanager/
│       ├── alertmanager.yml
│       └── alertmanager.yml.template
├── scripts/
│   ├── setup_environment.sh
│   ├── build_image.sh
│   ├── start_services.sh
│   ├── stop_services.sh
│   ├── deploy_kubernetes.sh
│   ├── check_cluster_health.sh
│   ├── check_application_health.sh
│   ├── check_server_health.sh
│   ├── generate_incident_report.sh
│   └── cleanup_environment.sh
├── automation/
│   ├── infrastructure_monitor.py
│   ├── health_checker.py
│   ├── incident_detector.py
│   └── recovery_manager.py
├── github-actions/
│   └── ci-cd.yml
├── incidents/
│   ├── incident-01-application-downtime.md
│   ├── incident-02-pod-failure.md
│   ├── incident-03-container-crash.md
│   ├── incident-04-high-cpu.md
│   ├── incident-05-memory-exhaustion.md
│   ├── incident-06-network-failure.md
│   └── incident-07-deployment-failure.md
├── docs/
│   └── (14 detailed architecture, deployment, security, and operations guides)
├── diagrams/
│   └── (*.mmd Mermaid diagrams)
└── screenshots/
    └── README.md
```

## Installation Instructions

1. **Install prerequisites:** Docker Engine + Compose v2, Python 3.11+, `curl`, `git` (plus `kubectl`/`minikube` for Kubernetes and `terraform`/`aws` CLI for AWS).
2. **Initialize environment configuration:**
   ```bash
   chmod +x scripts/*.sh
   ./scripts/setup_environment.sh
   ```
3. **Update `.env`:** Set `GF_SECURITY_ADMIN_PASSWORD` in `.env` before starting Grafana.

## Deployment Instructions

### Option A: Local Docker Compose (Default, Zero Cost)
```bash
./scripts/start_services.sh
./scripts/check_application_health.sh
```
- Flask Dashboard: `http://127.0.0.1:5000`
- Grafana UI: `http://127.0.0.1:3000`
- Prometheus UI: `http://127.0.0.1:9090` (localhost-bound)
- Alertmanager UI: `http://127.0.0.1:9093` (localhost-bound)

### Option B: Local Kubernetes (Minikube)
```bash
minikube start --cpus=2 --memory=4096
minikube addons enable metrics-server
eval $(minikube docker-env)
./scripts/build_image.sh
./scripts/deploy_kubernetes.sh
./scripts/check_cluster_health.sh
```

### Option C: AWS EC2 + VPC + ECR (Terraform)
See [docs/aws-deployment.md](docs/aws-deployment.md) and [aws/architecture.md](aws/architecture.md):
```bash
cd aws/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit allowed_admin_cidr and allowed_app_cidr in terraform.tfvars
terraform init
terraform plan
terraform apply
```
*(Optional EKS instructions are in [aws/eks-deployment.md](aws/eks-deployment.md); destroy AWS resources with `terraform destroy` when finished.)*

## Monitoring Instructions

1. Open Grafana at `http://127.0.0.1:3000` and log in using the credentials from `.env`.
2. Navigate to **Dashboards -> Cloud Infrastructure -> Cloud Infrastructure & Application Observability**.
3. Verify Prometheus targets at `http://127.0.0.1:9090/targets` and alert rules at `http://127.0.0.1:9090/alerts`.
4. See [docs/monitoring-guide.md](docs/monitoring-guide.md) and [docs/alerting-guide.md](docs/alerting-guide.md) for details.

## Incident Simulation Instructions

Run controlled simulations and verify detection, alerting, and recovery:
```bash
# 1. Host & endpoint diagnostics
python3 automation/infrastructure_monitor.py
python3 automation/health_checker.py --include-monitoring
python3 automation/incident_detector.py

# 2. Dry-run controlled recovery manager
python3 automation/recovery_manager.py restart-docker --dry-run
python3 automation/recovery_manager.py restore-k8s-replicas --replicas 2 --dry-run

# 3. Generate a diagnostic report
./scripts/generate_incident_report.sh
```
Explore all 7 simulated incident playbooks in [`incidents/`](incidents/) and Kubernetes self-healing drills in [docs/kubernetes-guide.md](docs/kubernetes-guide.md).

## Screenshots

See [`screenshots/README.md`](screenshots/README.md) for the checklist of dashboard and cluster verification screenshots to capture after local deployment.

## Security Considerations

- **No committed secrets:** `.env`, `terraform.tfvars`, and `kubernetes/secret.yaml` are excluded via `.gitignore`.
- **Non-root execution:** Containers run as `appuser` (UID `10001`); Kubernetes Pods enforce `runAsNonRoot` and drop all Linux capabilities.
- **Least-privilege network & IAM:** Internal monitoring ports bind to `127.0.0.1` in Compose; AWS Security Groups restrict admin/Grafana access to explicit CIDRs; EC2 IAM role only grants SSM + scoped ECR pull permissions.

## Limitations

- Local Docker Compose serves HTTP without TLS termination (terminate TLS via NGINX Ingress or AWS ALB for public endpoints).
- Alertmanager uses safe localhost SMTP placeholders by default; real email delivery requires rendering `alertmanager.yml.template` with SMTP credentials.
- `NetworkPolicy` requires a compatible CNI (such as Calico on Minikube or AWS VPC CNI Network Policy on EKS).

## Future Improvements

- Add an AWS Application Load Balancer (ALB) + ACM TLS certificate module in Terraform.
- Integrate centralized log aggregation (Loki + Promtail or CloudWatch Logs).
- Add synthetic blackbox probing (`prometheus/blackbox-exporter`) and load-testing scripts (`k6` / `locust`).

## Learning Outcomes

- Designing multi-tier AWS VPC networks, least-privilege IAM roles, and cost-aware Terraform modules.
- Instrumenting Python Flask services with Prometheus metrics and health/readiness probes.
- Operating Docker Compose observability stacks (Prometheus, Grafana, Alertmanager, Node Exporter).
- Implementing Kubernetes self-healing, autoscaling, resource quotas, and rollback workflows.
- Writing safe, idempotent Bash and Python incident-detection and recovery automation.
