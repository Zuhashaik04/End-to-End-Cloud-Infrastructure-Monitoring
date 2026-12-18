# AWS Cloud Infrastructure Architecture

## Overview

The AWS architecture is designed around a beginner-friendly, cost-conscious **EC2-based production-style deployment** inside a custom VPC, paired with **Amazon ECR** for container image storage and an **optional Amazon EKS** path for managed Kubernetes workloads.

## Core Components

1. **Amazon VPC (`10.0.0.0/16`)**:
   - **Public Subnet (`10.0.1.0/24`)**: Hosts the Ubuntu Linux EC2 application/monitoring node (or NAT/bastion in expanded topologies).
   - **Private Subnet (`10.0.2.0/24`)**: Reserved for internal workloads, private data tiers, or EKS worker nodes.
   - **Internet Gateway (IGW)**: Provides controlled inbound/outbound internet access for the public subnet.
   - **Route Tables**: Public route table (`0.0.0.0/0 -> IGW`) and isolated private route table (local VPC traffic only by default to avoid NAT Gateway hourly charges).
2. **Security Groups**:
   - **App & Grafana SG**: Restricts SSH (`22`) to the administrator's CIDR block (`allowed_ssh_cidr`), allows HTTP (`80`/`5000`) for the Flask app, and restricts Grafana (`3000`) to trusted admin/VPN CIDRs. Prometheus (`9090`), Alertmanager (`9093`), and Node Exporter (`9100`) are bound to localhost or internal SG rules only.
   - **Private Workload SG**: Allows traffic exclusively from the public/application security group on explicit application ports.
3. **IAM Roles (Least Privilege)**:
   - EC2 Instance Profile with permissions scoped solely to pulling images from the project's ECR repository (`ecr:GetAuthorizationToken`, `ecr:BatchGetImage`, `ecr:GetDownloadUrlForLayer`, `ecr:BatchCheckLayerAvailability`) and optional SSM Session Manager access (`AmazonSSMManagedInstanceCore`) so SSH does not need to remain open to the internet.
4. **Amazon ECR**:
   - Private repository (`cloud-ops-app`) with image vulnerability scanning on push and AES-256 encryption at rest.
5. **Amazon EC2 (Ubuntu 22.04 LTS)**:
   - `t3.micro` (Free Tier eligible in supported regions) or `t3.small` running Docker and Docker Compose (or k3s/Minikube for single-node Kubernetes evaluation).
6. **Optional Amazon EKS**:
   - Documented in [eks-deployment.md](eks-deployment.md) for organizations needing multi-AZ managed Kubernetes orchestration.

## Cost & Free-Tier Considerations

| Resource | Default Choice | Free-Tier / Cost Notes |
| --- | --- | --- |
| VPC, Subnets, IGW, Route Tables, Security Groups | Standard VPC | Free (no hourly charge) |
| NAT Gateway | Omitted by default | Avoided (~$0.045/hr + data processing) to keep beginner cost near zero |
| EC2 Instance | `t3.micro` / `t2.micro` | Free-tier eligible (750 hrs/month for 12 months on new AWS accounts) |
| EBS Root Volume | 20 GB `gp3` | Within 30 GB Free Tier allowance |
| ECR Repository | 1 private repo | 500 MB/month free storage for 12 months; lifecycle policy keeps only recent images |
| Elastic IP | Attached to running EC2 | Free while attached to a running instance; charged if left unattached |
| Amazon EKS (Optional) | Disabled by default | **$0.10/hr (~$73/month)** for control plane alone + worker EC2 nodes |

> **Important:** Always run `terraform destroy` or delete resources via the AWS Console when finished experimenting to avoid ongoing charges.
