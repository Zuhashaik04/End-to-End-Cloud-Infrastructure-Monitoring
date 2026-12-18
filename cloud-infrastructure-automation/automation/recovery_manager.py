#!/usr/bin/env python3
"""Controlled incident recovery manager with retry limits, cooldowns, and safe allowlisted actions.

Note on Kubernetes self-healing:
Kubernetes controllers (kubelet liveness probes, ReplicaSet reconciliation, HPA) already
handle ordinary container restarts and Pod replacement. This manager complements Kubernetes
for explicit administrative scenarios (e.g., restarting a failed local Docker container or
restoring a scaled-down Deployment replica count) without duplicating ordinary Pod restarts.
"""

import argparse
import json
import logging
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

from health_checker import check_endpoint

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("recovery_manager")

SAFE_NAME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,62}$")
DEFAULT_STATE_FILE = Path("/tmp/cloudops_recovery_state.json")


def _validate_identifier(value: str, label: str) -> str:
    """Reject unsafe identifiers so subprocess arguments stay strictly controlled."""
    if not SAFE_NAME_RE.match(value):
        raise ValueError(f"Invalid {label}: {value!r}")
    return value


def _load_state(state_file: Path) -> Dict[str, float]:
    if not state_file.exists():
        return {}
    try:
        return json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _save_state(state_file: Path, state: Dict[str, float]) -> None:
    try:
        state_file.parent.mkdir(parents=True, exist_ok=True)
        state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
    except OSError as exc:
        logger.warning("Could not persist recovery cooldown state: %s", exc)


def _run_safe_command(cmd: List[str], timeout: int = 30, dry_run: bool = False) -> subprocess.CompletedProcess:
    """Execute a fixed, non-shell command list with timeout enforcement."""
    if dry_run:
        logger.info("[DRY-RUN] Would execute: %s", " ".join(cmd))
        return subprocess.CompletedProcess(cmd, 0, stdout="dry-run", stderr="")
    return subprocess.run(cmd, shell=False, capture_output=True, text=True, timeout=timeout, check=False)


def wait_for_recovery(app_url: str, timeout_seconds: int = 45, poll_interval: int = 5) -> bool:
    """Poll /health until the application becomes healthy or timeout expires."""
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        result = check_endpoint(app_url, "/health", timeout=3.0)
        if result["healthy"]:
            logger.info("Recovery verified: %s/health returned HTTP 200.", app_url.rstrip("/"))
            return True
        time.sleep(poll_interval)
    logger.error("Application did not become healthy within %ds.", timeout_seconds)
    return False


def recover_docker_container(
    container_name: str,
    app_url: str,
    max_retries: int = 2,
    cooldown_seconds: int = 120,
    state_file: Path = DEFAULT_STATE_FILE,
    dry_run: bool = False,
) -> int:
    """Restart a failed Docker container only when unhealthy and outside cooldown."""
    _validate_identifier(container_name, "container_name")

    if not shutil.which("docker") and not dry_run:
        logger.error("Docker CLI is not installed on this host.")
        return 1

    # Guard 1: Do not restart an already healthy service
    initial_check = check_endpoint(app_url, "/health", timeout=3.0)
    if initial_check["healthy"]:
        logger.info("Application %s is already healthy; no restart needed.", app_url)
        return 0

    # Guard 2: Respect cooldown window to prevent restart flapping
    state = _load_state(state_file)
    last_attempt = state.get(f"docker:{container_name}", 0.0)
    elapsed = time.time() - last_attempt
    if elapsed < cooldown_seconds:
        logger.warning(
            "Cooldown active for container %s (%ds remaining). Skipping restart to avoid flapping.",
            container_name,
            int(cooldown_seconds - elapsed),
        )
        return 2

    for attempt in range(1, max_retries + 1):
        logger.info("Restart attempt %d/%d for container %s...", attempt, max_retries, container_name)
        state[f"docker:{container_name}"] = time.time()
        _save_state(state_file, state)

        proc = _run_safe_command(["docker", "restart", container_name], timeout=30, dry_run=dry_run)
        if proc.returncode != 0:
            logger.error("docker restart failed: %s", proc.stderr.strip())
            continue

        if dry_run or wait_for_recovery(app_url, timeout_seconds=30, poll_interval=5):
            return 0

    logger.error("Container %s failed to recover after %d attempts. Escalate to operator.", container_name, max_retries)
    return 1


def restore_k8s_replicas(
    deployment: str,
    namespace: str,
    desired_replicas: int,
    dry_run: bool = False,
) -> int:
    """Restore a Kubernetes Deployment to its desired replica count if scaled below target."""
    _validate_identifier(deployment, "deployment")
    _validate_identifier(namespace, "namespace")
    if desired_replicas < 1 or desired_replicas > 20:
        raise ValueError("desired_replicas must be between 1 and 20")

    if not shutil.which("kubectl") and not dry_run:
        logger.error("kubectl is not installed on this host.")
        return 1

    if not dry_run:
        inspect = _run_safe_command(
            ["kubectl", "get", "deployment", deployment, "-n", namespace, "-o", "jsonpath={.spec.replicas}"],
            timeout=15,
        )
        if inspect.returncode != 0:
            logger.error("Unable to inspect deployment %s/%s: %s", namespace, deployment, inspect.stderr.strip())
            return 1
        current = int(inspect.stdout.strip() or "0")
        if current >= desired_replicas:
            logger.info("Deployment %s/%s already has %d replicas (>= %d); no scaling needed.", namespace, deployment, current, desired_replicas)
            return 0

    proc = _run_safe_command(
        ["kubectl", "scale", f"deployment/{deployment}", "-n", namespace, f"--replicas={desired_replicas}"],
        timeout=20,
        dry_run=dry_run,
    )
    if proc.returncode != 0:
        logger.error("kubectl scale failed: %s", proc.stderr.strip())
        return 1

    logger.info("Deployment %s/%s scaled to %d replicas.", namespace, deployment, desired_replicas)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Controlled recovery actions with safeguards.")
    subparsers = parser.add_subparsers(dest="action", required=True)

    docker_cmd = subparsers.add_parser("restart-docker", help="Restart an unhealthy Docker application container")
    docker_cmd.add_argument("--container", default="cloudops-flask-app", help="Target container name")
    docker_cmd.add_argument("--app-url", default="http://127.0.0.1:5000", help="Health check base URL")
    docker_cmd.add_argument("--max-retries", type=int, default=2, help="Maximum restart attempts")
    docker_cmd.add_argument("--cooldown", type=int, default=120, help="Cooldown seconds between recovery runs")
    docker_cmd.add_argument("--dry-run", action="store_true", help="Print actions without executing")

    k8s_cmd = subparsers.add_parser("restore-k8s-replicas", help="Restore Kubernetes Deployment desired replicas")
    k8s_cmd.add_argument("--deployment", default="cloudops-app", help="Kubernetes Deployment name")
    k8s_cmd.add_argument("--namespace", default="cloud-ops", help="Kubernetes Namespace")
    k8s_cmd.add_argument("--replicas", type=int, default=2, help="Desired replica count (1-20)")
    k8s_cmd.add_argument("--dry-run", action="store_true", help="Print actions without executing")

    args = parser.parse_args()
    try:
        if args.action == "restart-docker":
            return recover_docker_container(
                container_name=args.container,
                app_url=args.app_url,
                max_retries=args.max_retries,
                cooldown_seconds=args.cooldown,
                dry_run=args.dry_run,
            )
        if args.action == "restore-k8s-replicas":
            return restore_k8s_replicas(
                deployment=args.deployment,
                namespace=args.namespace,
                desired_replicas=args.replicas,
                dry_run=args.dry_run,
            )
    except ValueError as exc:
        logger.error("Validation error: %s", exc)
        return 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
