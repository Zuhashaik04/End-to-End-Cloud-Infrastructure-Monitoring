# Amazon ECR Setup Guide

Amazon Elastic Container Registry (ECR) stores versioned, vulnerability-scanned Docker images for deployment to EC2 or EKS.

## Repository Settings

- **Repository Name:** `cloud-ops-app`
- **Image Tag Mutability:** `IMMUTABLE` (prevents overwriting release tags such as `1.2.0`)
- **Scan on Push:** Enabled
- **Encryption:** AES-256
- **Lifecycle Policy:** Automatically expire untagged images older than 7 days and retain only the last 10 tagged images to stay within Free Tier storage limits (500 MB/month).

## Manual Push & Pull Workflow

```bash
export AWS_REGION="us-east-1"
export AWS_ACCOUNT_ID="123456789012"
export ECR_REPO="cloud-ops-app"
export IMAGE_TAG="1.2.0"

# 1. Authenticate Docker client to ECR
aws ecr get-login-password --region "$AWS_REGION" | \
  docker login --username AWS --password-stdin "${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

# 2. Build and tag image
docker build -t "${ECR_REPO}:${IMAGE_TAG}" -f docker/Dockerfile .
docker tag "${ECR_REPO}:${IMAGE_TAG}" "${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPO}:${IMAGE_TAG}"

# 3. Push image to ECR
docker push "${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPO}:${IMAGE_TAG}"
```
