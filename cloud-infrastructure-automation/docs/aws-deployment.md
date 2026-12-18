# AWS Deployment Guide

> **Cost Notice:** Do not provision AWS resources unless you intend to manage or destroy them afterward. The default EC2 architecture (`t3.micro`, no NAT Gateway) minimizes cost; **Amazon EKS is optional and billed at $0.10/hr + compute**.

## Beginner-Friendly EC2 Deployment (Terraform)

1. Configure AWS CLI credentials locally (`aws configure` or SSO):
   ```bash
   aws sts get-caller-identity
   ```
2. Prepare variables in `aws/terraform/`:
   ```bash
   cd aws/terraform
   cp terraform.tfvars.example terraform.tfvars
   # Edit terraform.tfvars and set allowed_admin_cidr & allowed_app_cidr to YOUR public IP/32
   ```
3. Initialize, validate, and preview the plan:
   ```bash
   terraform init
   terraform validate
   terraform plan
   ```
4. Apply (only when ready to provision):
   ```bash
   terraform apply
   ```
5. Connect via AWS Systems Manager Session Manager (recommended over opening SSH):
   ```bash
   aws ssm start-session --target <ec2_instance_id_from_output>
   ```
6. Deploy the application on the EC2 Ubuntu host:
   ```bash
   git clone <YOUR_REPO_URL> /opt/cloudops/repo
   cd /opt/cloudops/repo
   cp .env.example .env
   # Set a strong GF_SECURITY_ADMIN_PASSWORD in .env
   ./scripts/start_services.sh
   ```

## Mandatory AWS Cleanup (Avoid Charges)

```bash
cd aws/terraform
terraform destroy
```
Verify in the AWS Console (EC2, VPC, ECR, IAM) that no instances, EBS volumes, or Elastic IPs remain.
