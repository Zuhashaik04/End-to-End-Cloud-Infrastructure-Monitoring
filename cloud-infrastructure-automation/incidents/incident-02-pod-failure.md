# Incident Report: Kubernetes Pod Failure (Simulated Scenario)

> **Simulation Notice:** This document describes a **controlled, simulated incident** verifying Kubernetes self-healing behavior. No real production outage occurred.

- **Incident ID:** SIM-INC-002
- **Severity:** High (SEV-2)
- **Component:** Kubernetes Deployment (`cloudops-app` in namespace `cloud-ops`)

## Description
One running `cloudops-app` Pod was manually deleted (`kubectl delete pod <pod-name> -n cloud-ops`) to simulate unexpected Pod termination or node eviction.

## Symptoms
- Momentary drop in available Pod count from `2` to `1`.
- Kubernetes events show `Killing` on the terminated Pod and `SuccessfulCreate` on a replacement Pod.

## Detection
- Observed via `kubectl get pods -n cloud-ops -w` and `./scripts/check_cluster_health.sh`.

## Monitoring Alerts
- **Prometheus Alert:** `KubernetesPodUnavailable` (`severity: critical`) fires if a Pod remains unready beyond `2m`. In normal ReplicaSet self-healing, the replacement Pod typically becomes ready before the `2m` `for` threshold elapses.

## Investigation Commands
```bash
kubectl get pods -n cloud-ops -o wide
kubectl describe deployment cloudops-app -n cloud-ops
kubectl get events -n cloud-ops --sort-by='.lastTimestamp'
```

## Sample Simulated Logs
```text
NAME                            READY   STATUS        RESTARTS   AGE
cloudops-app-6d9f8c7b9-abc12    1/1     Terminating   0          12m
cloudops-app-6d9f8c7b9-def34    1/1     Running       0          12m
cloudops-app-6d9f8c7b9-ghi56    0/1     ContainerCreating   0    2s
```

## Root Cause
Simulated Pod deletion caused the actual replica count (`1`) to diverge from the Deployment's desired replica count (`2`).

## Resolution
- **Automatic Self-Healing:** No manual intervention required. The Kubernetes `ReplicaSet` controller automatically scheduled and started a replacement Pod (`cloudops-app-6d9f8c7b9-ghi56`), and `readinessProbe` added it back to Service endpoints once `/ready` returned HTTP `200`.

## Recovery Verification
```bash
kubectl rollout status deployment/cloudops-app -n cloud-ops
./scripts/check_cluster_health.sh
```
Verify `2/2` Pods in `Running` state with `READY 1/1`.

## Prevention
- Maintain `replicas >= 2` and configure PodDisruptionBudgets for production clusters.
- Avoid duplicating Kubernetes ReplicaSet reconciliation in external scripts.
