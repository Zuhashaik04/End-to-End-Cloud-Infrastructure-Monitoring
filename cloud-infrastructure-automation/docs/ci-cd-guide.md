# CI/CD Pipeline Guide (GitHub Actions)

Workflow files:
- `.github/workflows/ci-cd.yml` (active GitHub Actions path)
- `github-actions/ci-cd.yml` (documented mirror in the project folder structure)

## Pipeline Stages
1. **Validate & Test (`validate-and-test`):**
   - Checks out repository, sets up Python 3.11, installs dependencies.
   - Runs `py_compile` across application and automation Python modules.
   - Executes `pytest -v application/tests/`.
   - Validates all Bash scripts with `bash -n`.
   - Parses all YAML and JSON files.
   - Validates `docker-compose.yml` (`docker compose config -q`) and Kubernetes manifests (`kubectl apply --dry-run=client`).
2. **Build & Optional Push (`build-and-optional-push`):**
   - Always builds the Docker image via `docker/Dockerfile` so broken Dockerfiles fail CI immediately.
   - Automatically detects whether `secrets.AWS_ROLE_ARN` or `secrets.AWS_ACCESS_KEY_ID` is configured. Without AWS secrets, it completes cleanly in **validation-only mode**.
   - On `main` with configured AWS secrets, authenticates via OIDC/IAM and pushes a commit-SHA-tagged image to Amazon ECR.
3. **Optional Kubernetes Deployment (`deploy-kubernetes-optional`):**
   - Runs only on `main` when AWS credentials are present **and** repository variable `ENABLE_K8S_DEPLOY` is set to `'true'`.

## Required GitHub Secrets / Variables (Optional Cloud Mode)
- Secret: `AWS_ROLE_ARN` (recommended OIDC IAM role)
- Secret: `ECR_REGISTRY` (e.g., `<ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com`)
- Variable: `AWS_REGION` (default `us-east-1`)
- Variable: `ENABLE_K8S_DEPLOY` (`true` to enable EKS deploy)
- Variable: `EKS_CLUSTER_NAME` (target EKS cluster name)
