# Kubernetes Deployment & Self-Healing Guide

## Local Minikube Deployment

```bash
# 1. Start Minikube
minikube start --cpus=2 --memory=4096

# 2. Enable Metrics Server (required for HPA)
minikube addons enable metrics-server

# 3. Build image directly into Minikube's Docker daemon
eval $(minikube docker-env)
./scripts/build_image.sh

# 4. Deploy manifests
./scripts/deploy_kubernetes.sh

# 5. Access the application
minikube service cloudops-app-service -n cloud-ops --url
```

## Self-Healing Scenarios (Controlled Verification)

### Scenario 1: Delete a Pod (Automatic ReplicaSet Reconciliation)
```bash
kubectl delete pod -l app=cloudops-app -n cloud-ops --wait=false
kubectl get pods -n cloud-ops -w
```
**Automatic:** ReplicaSet immediately creates a replacement Pod to maintain `replicas: 2`.

### Scenario 2: Stop Application Process Inside Container (Automatic Container Restart)
```bash
POD=$(kubectl get pod -l app=cloudops-app -n cloud-ops -o jsonpath='{.items[0].metadata.name}')
kubectl exec -n cloud-ops "$POD" -- kill 1
kubectl get pods -n cloud-ops -w
```
**Automatic:** `kubelet` restarts the container (`restartPolicy: Always`) and increments `RESTARTS`.

### Scenario 3: Scale Application Replicas
```bash
kubectl scale deployment/cloudops-app -n cloud-ops --replicas=4
kubectl get deployment cloudops-app -n cloud-ops
# Test controlled restoration via automation:
kubectl scale deployment/cloudops-app -n cloud-ops --replicas=1
python3 automation/recovery_manager.py restore-k8s-replicas --replicas 2
```

### Scenario 4: Failed Readiness Probe (Traffic Isolation)
```bash
kubectl set env deployment/cloudops-app SIMULATE_NOT_READY=true -n cloud-ops
kubectl get endpoints cloudops-app-service -n cloud-ops
# Restore:
kubectl set env deployment/cloudops-app SIMULATE_NOT_READY=false -n cloud-ops
```
**Automatic:** Kubernetes removes unready Pod IPs from Service endpoints without restarting healthy processes.

### Scenario 5: Controlled Liveness Failure (Automatic Pod Container Restart)
```bash
kubectl set env deployment/cloudops-app SIMULATE_UNHEALTHY=true -n cloud-ops
kubectl describe pod -l app=cloudops-app -n cloud-ops
# Restore ConfigMap/env:
kubectl set env deployment/cloudops-app SIMULATE_UNHEALTHY=false -n cloud-ops
```
**Automatic vs Manual:** `kubelet` automatically restarts containers failing `/health` (`livenessProbe`), whereas misconfigured environment variables or bad image tags require manual rollback (`kubectl rollout undo deployment/cloudops-app -n cloud-ops`).

## Optional NetworkPolicy & Ingress Notes
- `kubernetes/network-policy.yaml` requires a policy-enforcing CNI (e.g., `minikube start --cni=calico`).
- `kubernetes/ingress.yaml` requires an Ingress controller (`minikube addons enable ingress`).
