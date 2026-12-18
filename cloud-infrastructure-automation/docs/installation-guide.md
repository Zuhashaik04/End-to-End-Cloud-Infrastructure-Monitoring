# Installation Guide (Prerequisites)

## Local Workstation Requirements (Ubuntu Linux / macOS / WSL2)

1. **Docker Engine & Docker Compose v2** (`docker compose version`)
2. **Python 3.11+** with `pip` and `venv`
3. **Git** and **curl**
4. **Optional for Kubernetes:** `kubectl` (>= 1.29) and `minikube` (>= 1.33)
5. **Optional for AWS Provisioning:** `aws` CLI v2 and `terraform` (>= 1.5.0)

## Quick Environment Setup

```bash
git clone <YOUR_REPO_URL>
cd cloud-infrastructure-automation

# Verify prerequisites and create .env from .env.example
chmod +x scripts/*.sh
./scripts/setup_environment.sh
```

## Optional Python Virtual Environment (for running tests & automation scripts locally)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r application/requirements.txt
pytest -v application/tests/
```

## Security Reminder
Edit `.env` and change `GF_SECURITY_ADMIN_PASSWORD` from the example placeholder before starting services in any shared environment.
