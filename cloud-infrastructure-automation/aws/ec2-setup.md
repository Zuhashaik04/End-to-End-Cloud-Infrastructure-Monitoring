# AWS EC2 Setup Guide (Ubuntu Linux)

## Instance Specification

- **AMI:** Ubuntu Server 22.04 LTS (HVM, SSD Volume Type)
- **Instance Type:** `t3.micro` (or `t2.micro` depending on region Free Tier availability)
- **Storage:** 20 GB `gp3` encrypted EBS volume
- **IAM Instance Profile:** `cloudops-ec2-profile` (least-privilege ECR read + SSM access)
- **Placement:** Public Subnet (`10.0.1.0/24`) with public IP enabled

## Post-Launch Bootstrap (Automated via `user_data.sh.tpl`)

1. Update APT package index and install security updates.
2. Install Docker Engine, Docker Compose plugin, AWS CLI v2, and `jq`.
3. Add `ubuntu` user to the `docker` group.
4. Enable `ufw` or rely on AWS Security Groups for port restriction.
5. Clone the project repository, copy `.env.example` to `.env`, set a strong Grafana admin password, and run `./scripts/start_services.sh`.

## Manual Verification on EC2

```bash
# Connect via AWS SSM Session Manager (recommended, no SSH key exposure)
aws ssm start-session --target <INSTANCE_ID>

# Or connect via SSH from your restricted IP
ssh -i ~/.ssh/<your-key>.pem ubuntu@<EC2_PUBLIC_IP>

# Verify Docker & running containers
docker --version
docker compose ps
./scripts/check_server_health.sh
./scripts/check_application_health.sh
```
