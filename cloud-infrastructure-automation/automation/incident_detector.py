#!/usr/bin/env python3
"""Evaluate host metrics and application probes against warning/critical thresholds."""

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from typing import Dict, List

from health_checker import run_health_checks
from infrastructure_monitor import collect_infrastructure_metrics


@dataclass
class Thresholds:
    cpu_warn: float = 75.0
    cpu_crit: float = 90.0
    mem_warn: float = 80.0
    mem_crit: float = 92.0
    disk_warn: float = 80.0
    disk_crit: float = 90.0


@dataclass
class IncidentFinding:
    code: str
    severity: str
    component: str
    message: str
    value: str


def _evaluate_metric(
    findings: List[IncidentFinding],
    name: str,
    value: float,
    warn: float,
    crit: float,
    code_prefix: str,
) -> None:
    if value >= crit:
        findings.append(
            IncidentFinding(
                code=f"{code_prefix}_CRITICAL",
                severity="critical",
                component="host",
                message=f"{name} reached critical threshold (>= {crit}%)",
                value=f"{value}%",
            )
        )
    elif value >= warn:
        findings.append(
            IncidentFinding(
                code=f"{code_prefix}_WARNING",
                severity="warning",
                component="host",
                message=f"{name} exceeded warning threshold (>= {warn}%)",
                value=f"{value}%",
            )
        )


def detect_incidents(
    app_url: str = "http://127.0.0.1:5000",
    thresholds: Thresholds = Thresholds(),
    skip_app_check: bool = False,
) -> Dict[str, object]:
    """Run infrastructure and application evaluations and return detected incidents."""
    metrics = collect_infrastructure_metrics()
    findings: List[IncidentFinding] = []

    _evaluate_metric(findings, "CPU utilization", metrics["cpu"]["usage_percent"], thresholds.cpu_warn, thresholds.cpu_crit, "CPU")
    _evaluate_metric(findings, "Memory utilization", metrics["memory"]["used_percent"], thresholds.mem_warn, thresholds.mem_crit, "MEMORY")
    _evaluate_metric(findings, "Disk utilization", metrics["disk"]["used_percent"], thresholds.disk_warn, thresholds.disk_crit, "DISK")

    if not skip_app_check:
        health = run_health_checks(app_url=app_url)
        for check in health["checks"]:
            if not check["healthy"] and check["path"] in {"/health", "/ready"}:
                findings.append(
                    IncidentFinding(
                        code="APP_PROBE_FAILED",
                        severity="critical",
                        component="application",
                        message=f"Application endpoint {check['path']} failed health check",
                        value=str(check["error"] or check["status_code"]),
                    )
                )

    highest = "ok"
    if any(f.severity == "critical" for f in findings):
        highest = "critical"
    elif any(f.severity == "warning" for f in findings):
        highest = "warning"

    return {
        "status": highest,
        "incident_count": len(findings),
        "incidents": [asdict(f) for f in findings],
        "metrics_summary": {
            "cpu_percent": metrics["cpu"]["usage_percent"],
            "memory_percent": metrics["memory"]["used_percent"],
            "disk_percent": metrics["disk"]["used_percent"],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect infrastructure and application incidents.")
    parser.add_argument("--app-url", default="http://127.0.0.1:5000", help="Base URL of Flask app")
    parser.add_argument("--skip-app-check", action="store_true", help="Check only host metrics")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    result = detect_incidents(app_url=args.app_url, skip_app_check=args.skip_app_check)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Incident Detection Status: {result['status'].upper()} ({result['incident_count']} finding(s))")
        for inc in result["incidents"]:
            print(f"  - [{inc['severity'].upper()}] {inc['code']}: {inc['message']} (value={inc['value']})")

    return 0 if result["status"] == "ok" else (2 if result["status"] == "critical" else 1)


if __name__ == "__main__":
    sys.exit(main())
