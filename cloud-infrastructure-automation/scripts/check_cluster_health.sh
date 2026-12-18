#!/usr/bin/env bash
# Check Kubernetes cluster nodes, CloudOps pods, deployments, and HPA status.
set -euo pipefail

NAMESPACE="${KUBE_NAMESPACE:-cloud-ops}"

command -v kubectl >/dev/null 2>&1 || { echo "Error: kubectl is required." >&2; exit 1; }

echo "=== Cluster Nodes ==="
kubectl get nodes -o wide

echo ""
echo "=== Namespace Resources (${NAMESPACE}) ==="
kubectl get deployments,replicasets,pods,svc,hpa -n "${NAMESPACE}"

echo ""
echo "=== Recent Events (${NAMESPACE}) ==="
kubectl get events -n "${NAMESPACE}" --sort-by='.lastTimestamp' | tail -n 15

# Verify at least one Ready pod exists
READY_COUNT=$(kubectl get deployment cloudops-app -n "${NAMESPACE}" -o jsonpath='{.status.readyReplicas}' 2>/dev/null || echo "0")
READY_COUNT="${READY_COUNT:-0}"
echo ""
echo "Ready Replicas: ${READY_COUNT}"
if [[ "${READY_COUNT}" -lt 1 ]]; then
  echo "Error: cloudops-app has 0 ready replicas." >&2
  exit 1
fi
