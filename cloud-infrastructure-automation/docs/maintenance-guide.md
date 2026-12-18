# Maintenance & Cleanup Guide

## Routine Maintenance Tasks

1. **Update Dependencies & Base Images:**
   - Pin and review versions in `application/requirements.txt` and `docker/Dockerfile` monthly.
   - Re-run `pytest -v application/tests/` and `docker compose build` after updates.
2. **Monitor Storage Retention:**
   - Prometheus retention is configured to `15d` (`--storage.tsdb.retention.time=15d`).
   - ECR lifecycle policy retains the latest `10` tagged images and expires untagged images after `7` days.
3. **Review Incident Reports & Logs:**
   - Periodically archive or purge old generated reports under `reports/`.

## Safe Cleanup Procedures

### Local Docker Cleanup
```bash
# Stop and remove containers + project network (preserves monitoring volumes)
./scripts/cleanup_environment.sh

# Full local reset including monitoring volumes
REMOVE_VOLUMES=true ./scripts/cleanup_environment.sh
```

### Kubernetes Cleanup
```bash
CLEANUP_K8S=true ./scripts/cleanup_environment.sh
# Or directly:
kubectl delete namespace cloud-ops
```

### AWS Cleanup (Mandatory to Prevent Billing)
```bash
cd aws/terraform
terraform destroy
```
If EKS was created manually, run `eksctl delete cluster --name cloudops-eks --region us-east-1`.
