# Security Guide

## Implemented Security Controls

1. **Zero Hardcoded Secrets:**
   - `.env`, `*.tfvars`, `kubernetes/secret.yaml`, and private keys are excluded in `.gitignore`.
   - `.env.example`, `terraform.tfvars.example`, and `kubernetes/secret.example.yaml` provide safe non-secret templates.
2. **Non-Root Containers & Hardened Pods:**
   - Dockerfiles create and run as `appuser` (UID `10001`).
   - Kubernetes `Deployment` enforces `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, and `capabilities.drop: ["ALL"]`.
3. **Network Isolation:**
   - Prometheus (`9090`), Alertmanager (`9093`), and Node Exporter (`9100`) bind to `127.0.0.1` in Docker Compose rather than `0.0.0.0`.
   - Terraform Security Groups restrict SSH (`22`) and Grafana (`3000`) to `var.allowed_admin_cidr`.
   - Kubernetes `NetworkPolicy` restricts Pod ingress to TCP `5000`.
4. **Least-Privilege AWS IAM & IMDSv2:**
   - EC2 IAM role only grants `AmazonSSMManagedInstanceCore` and scoped ECR pull actions on the project's repository.
   - EC2 enforces IMDSv2 (`http_tokens = "required"`) and encrypted `gp3` root EBS volumes.
5. **Safe Automation:**
   - `recovery_manager.py` uses `shell=False`, strict identifier regex validation, cooldown windows, and retry caps.

## Assumptions & Limitations
- Local Docker Compose defaults to HTTP on `127.0.0.1`; terminate TLS at an ALB, CloudFront, or NGINX Ingress before exposing over untrusted networks.
- Kubernetes `NetworkPolicy` requires a compatible CNI plugin (Calico, Cilium, or AWS VPC CNI Network Policy).
- Alertmanager defaults to localhost SMTP; configure TLS/auth credentials securely before production alerting.
