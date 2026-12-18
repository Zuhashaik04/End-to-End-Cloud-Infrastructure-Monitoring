# Incident Report: Deployment Failure & Rollback (Simulated Scenario)

> **Simulation Notice:** This document describes a **controlled, simulated bad deployment and rollback drill**. No real production outage occurred.

- **Incident ID:** SIM-INC-007
- **Severity:** High (SEV-2)
- **Component:** Kubernetes Deployment (`cloudops-app`)

## Description
A simulated broken image tag (`cloud-ops-app:invalid-tag`) or misconfigured ConfigMap (`SIMULATE_NOT_READY=true`) was rolled out to `deployment/cloudops-app`.

## Symptoms
- New ReplicaSet Pods entered `ImagePullBackOff`, `ErrImagePull`, or `Running (0/1 Ready)`.
- Because `maxUnavailable: 0` is configured in `kubernetes/deployment.yaml`, existing healthy Pods remained online serving traffic while the rollout stalled.

## Detection
- `kubectl rollout status deployment/cloudops-app -n cloud-ops --timeout=60s` timed out with non-zero exit code.
- `./scripts/check_cluster_health.sh` showed an unready new Pod alongside old healthy Pods.

## Monitoring Alerts
- **Prometheus Alert:** `KubernetesPodUnavailable` (`kube_pod_status_ready{namespace="cloud-ops",condition="true"} == 0` for `2m`).

## Investigation Commands
```bash
kubectl rollout status deployment/cloudops-app -n cloud-ops
kubectl rollout history deployment/cloudops-app -n cloud-ops
kubectl describe pod -n cloud-ops <failing-pod-name>
```

## Sample Simulated Logs
```text
Warning  Failed     18s (x2 over 34s)  kubelet  Failed to pull image "cloud-ops-app:invalid-tag": rpc error: code = Unknown desc = Error response from daemon: pull access denied
Normal   BackOff    4s (x2 over 33s)   kubelet  Back-off pulling image "cloud-ops-app:invalid-tag"
```

## Root Cause
An invalid container image tag (or failing readiness configuration) prevented new Pods from passing startup/readiness checks.

## Resolution
Execute an immediate Kubernetes Deployment rollback to the previous known-good revision:
```bash
kubectl rollout undo deployment/cloudops-app -n cloud-ops
kubectl rollout status deployment/cloudops-app -n cloud-ops
```

## Recovery Verification
```bash
kubectl get pods -n cloud-ops
./scripts/check_cluster_health.sh
```
Confirm all `cloudops-app` Pods are `1/1 Ready` running the previous stable image.

## Prevention
- Validate image builds and manifests in GitHub Actions CI/CD before deployment.
- Keep `strategy.rollingUpdate.maxUnavailable: 0` and `revisionHistoryLimit: 5` so bad rollouts never drop existing healthy capacity and rollbacks remain instantaneous.
