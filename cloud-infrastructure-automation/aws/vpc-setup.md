# AWS VPC Setup Guide

This guide describes the custom VPC topology provisioned by `aws/terraform/networking.tf` or manually in the AWS Console.

## Network Design

- **VPC CIDR:** `10.0.0.0/16` (DNS hostnames and DNS support enabled)
- **Public Subnet:** `10.0.1.0/24` in Availability Zone A (`us-east-1a` by default)
- **Private Subnet:** `10.0.2.0/24` in Availability Zone B (`us-east-1b` by default)
- **Internet Gateway:** Attached to the VPC for public subnet ingress/egress
- **Route Tables:**
  - `cloudops-public-rt`: `10.0.0.0/16 -> local`, `0.0.0.0/0 -> igw`
  - `cloudops-private-rt`: `10.0.0.0/16 -> local` (no NAT Gateway by default to avoid unexpected hourly charges)

## AWS CLI Setup Steps (Alternative to Terraform)

```bash
# 1. Create VPC
VPC_ID=$(aws ec2 create-vpc --cidr-block 10.0.0.0/16 \
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=cloudops-vpc},{Key=Project,Value=cloud-infrastructure-automation}]' \
  --query 'Vpc.VpcId' --output text)

aws ec2 modify-vpc-attribute --vpc-id "$VPC_ID" --enable-dns-hostnames '{"Value":true}'

# 2. Create Public and Private Subnets
PUBLIC_SUBNET_ID=$(aws ec2 create-subnet --vpc-id "$VPC_ID" --cidr-block 10.0.1.0/24 --availability-zone us-east-1a \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=cloudops-public-subnet}]' \
  --query 'Subnet.SubnetId' --output text)

PRIVATE_SUBNET_ID=$(aws ec2 create-subnet --vpc-id "$VPC_ID" --cidr-block 10.0.2.0/24 --availability-zone us-east-1b \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=cloudops-private-subnet}]' \
  --query 'Subnet.SubnetId' --output text)

# 3. Create & Attach Internet Gateway
IGW_ID=$(aws ec2 create-internet-gateway \
  --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=cloudops-igw}]' \
  --query 'InternetGateway.InternetGatewayId' --output text)
aws ec2 attach-internet-gateway --vpc-id "$VPC_ID" --internet-gateway-id "$IGW_ID"

# 4. Configure Public Route Table
PUBLIC_RT_ID=$(aws ec2 create-route-table --vpc-id "$VPC_ID" --query 'RouteTable.RouteTableId' --output text)
aws ec2 create-route --route-table-id "$PUBLIC_RT_ID" --destination-cidr-block 0.0.0.0/0 --gateway-id "$IGW_ID"
aws ec2 associate-route-table --subnet-id "$PUBLIC_SUBNET_ID" --route-table-id "$PUBLIC_RT_ID"
```
