#!/usr/bin/env bash
# Deploy CloudOps Kubernetes manifests to the active kubectl context (Minikube or EKS).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
K8S_DIR="${PROJECT_ROOT}/kubernetes"
NAMESPACE="${KUBE_NAMESPACE:-cloud-ops}"

command -v kubectl >/dev/null 2>&1 || { echo "Error: kubectl is required." >&2; exit 1; }

echo "[k8s] Verifying cluster connectivity..."
kubectl cluster-info >/dev/null 2>&1 || { echo "Error: cannot reach Kubernetes cluster." >&2; exit 1; }

echo "[k8s] Applying core manifests in ${K8S_DIR}..."
kubectl apply -f "${K8S_DIR}/namespace.yaml"
kubectl apply -f "${K8S_DIR}/configmap.yaml"
kubectl apply -f "${K8S_DIR}/resource-quota.yaml"
kubectl apply -f "${K8S_DIR}/deployment.yaml"
kubectl apply -f "${K8S_DIR}/service.yaml"

if kubectl get crd >/dev/null 2>&1 && kubectl api-resources | grep -q "horizontalpodautoscalers"; then
  kubectl apply -f "${K8S_DIR}/hpa.yaml"
fi

if [[ "${APPLY_KUBE_STATE_METRICS:-true}" == "true" ]]; then
  kubectl apply -f "${K8S_DIR}/kube-state-metrics.yaml"
fi

if [[ "${APPLY_NETWORK_POLICY:-false}" == "true" ]]; then
  echo "[k8s] Applying NetworkPolicy (requires CNI support such as Calico/Cilium)..."
  kubectl apply -f "${K8S_DIR}/network-policy.yaml"
fi

if [[ "${APPLY_INGRESS:-false}" == "true" ]]; then
  echo "[k8s] Applying optional Ingress..."
  kubectl apply -f "${K8S_DIR}/ingress.yaml"
fi

echo "[k8s] Waiting for cloudops-app rollout..."
kubectl rollout status deployment/cloudops-app -n "${NAMESPACE}" --timeout=120s
kubectl get pods,svc -n "${NAMESPACE}"
