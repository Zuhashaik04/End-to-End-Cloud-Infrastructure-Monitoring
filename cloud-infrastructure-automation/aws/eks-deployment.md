# Optional Amazon EKS Deployment Guide

> **Cost Warning:** Amazon EKS charges **$0.10/hour (~$73/month)** for the Kubernetes control plane alone, plus EC2 worker node, NAT Gateway, and Load Balancer charges. **EKS is NOT included in the AWS Free Tier.** Use local Minikube or single-node EC2 for free/low-cost learning, and deploy EKS only when explicitly required.

## Prerequisites

- `aws` CLI v2 configured with appropriate IAM permissions
- `eksctl` >= `0.185`
- `kubectl` >= `1.29`
- Docker image pushed to Amazon ECR (`<ACCOUNT_ID>.dkr.ecr.<REGION>.amazonaws.com/cloud-ops-app:1.2.0`)

## 1. Provision Minimal EKS Cluster (Optional)

```bash
eksctl create cluster \
  --name cloudops-eks \
  --region us-east-1 \
  --version 1.30 \
  --nodegroup-name standard-workers \
  --node-type t3.small \
  --nodes 2 \
  --nodes-min 1 \
  --nodes-max 3 \
  --managed
```

## 2. Install Metrics Server (Required for HPA)

```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl get deployment metrics-server -n kube-system
```

## 3. Deploy Application Manifests

Update the image reference in `kubernetes/deployment.yaml` (or run `kubectl set image`) to point to your ECR URI, then apply:

```bash
kubectl apply -f kubernetes/namespace.yaml
kubectl apply -f kubernetes/configmap.yaml
kubectl apply -f kubernetes/resource-quota.yaml
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
kubectl apply -f kubernetes/hpa.yaml
# Apply network-policy.yaml only if your CNI supports NetworkPolicy (e.g., AWS VPC CNI with network policy enabled or Calico)
kubectl apply -f kubernetes/network-policy.yaml
```

## 4. Mandatory Cleanup to Stop Charges

```bash
kubectl delete namespace cloud-ops
eksctl delete cluster --name cloudops-eks --region us-east-1
```
