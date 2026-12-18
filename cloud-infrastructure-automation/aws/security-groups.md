# AWS Security Groups Configuration

All security groups follow least-privilege network access and avoid exposing internal monitoring endpoints (`9090`, `9093`, `9100`) to the public internet.

## 1. Public Application Security Group (`cloudops-app-sg`)

### Inbound Rules

| Port / Protocol | Source | Purpose | Notes |
| --- | --- | --- | --- |
| TCP `5000` | `0.0.0.0/0` (or trusted CIDR) | Flask application dashboard & `/health` | Restrict to ALB/CloudFront CIDR in production |
| TCP `3000` | `<ADMIN_CIDR>/32` | Grafana dashboard UI | **Never open `3000` to `0.0.0.0/0`** |
| TCP `22` | `<ADMIN_CIDR>/32` | Optional SSH administration | Omit completely if using AWS SSM Session Manager |

### Outbound Rules

- Allow HTTPS (`443`) and HTTP (`80`) outbound for OS updates, container image pulls from ECR, and package installation.
- Restrict internal monitoring ports (`9090`, `9093`, `9100`) to `127.0.0.1` inside Docker Compose (`127.0.0.1:9090:9090`).

## 2. Private Tier Security Group (`cloudops-private-sg`)

### Inbound Rules

| Port / Protocol | Source | Purpose |
| --- | --- | --- |
| TCP `5000` | `cloudops-app-sg` | Internal service-to-service communication only |

## Security Best Practices

- Never configure `0.0.0.0/0` on port `22`, `3000`, `9090`, or `9093`.
- Use SSH tunnels or AWS SSM port forwarding to view Prometheus (`9090`) and Alertmanager (`9093`) remotely:

```bash
ssh -i <key.pem> -L 9090:127.0.0.1:9090 -L 9093:127.0.0.1:9093 ubuntu@<EC2_PUBLIC_IP>
```
