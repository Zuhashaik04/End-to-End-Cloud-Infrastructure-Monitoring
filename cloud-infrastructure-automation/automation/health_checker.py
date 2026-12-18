#!/usr/bin/env python3
"""Verify CloudOps Flask application endpoints and optional monitoring targets."""

import argparse
import json
import sys
from typing import Any, Dict, List

import requests


DEFAULT_ENDPOINTS = ["/health", "/ready", "/version", "/info", "/metrics"]


def check_endpoint(base_url: str, path: str, timeout: float = 5.0) -> Dict[str, Any]:
    """Query a single HTTP endpoint and return structured status details."""
    url = f"{base_url.rstrip('/')}{path}"
    try:
        response = requests.get(url, timeout=timeout)
        ok = response.status_code == 200
        return {
            "url": url,
            "path": path,
            "status_code": response.status_code,
            "healthy": ok,
            "latency_ms": round(response.elapsed.total_seconds() * 1000, 2),
            "error": None if ok else f"Unexpected HTTP {response.status_code}",
        }
    except requests.RequestException as exc:
        return {
            "url": url,
            "path": path,
            "status_code": None,
            "healthy": False,
            "latency_ms": None,
            "error": str(exc),
        }


def run_health_checks(
    app_url: str,
    include_monitoring: bool = False,
    prometheus_url: str = "http://127.0.0.1:9090",
    grafana_url: str = "http://127.0.0.1:3000",
    alertmanager_url: str = "http://127.0.0.1:9093",
    timeout: float = 5.0,
) -> Dict[str, Any]:
    """Check all application endpoints and optionally monitoring services."""
    results: List[Dict[str, Any]] = [
        check_endpoint(app_url, path, timeout=timeout) for path in DEFAULT_ENDPOINTS
    ]

    if include_monitoring:
        results.append(check_endpoint(prometheus_url, "/-/healthy", timeout=timeout))
        results.append(check_endpoint(grafana_url, "/api/health", timeout=timeout))
        results.append(check_endpoint(alertmanager_url, "/-/healthy", timeout=timeout))

    all_healthy = all(item["healthy"] for item in results)
    return {
        "overall_healthy": all_healthy,
        "checks": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Check CloudOps application and monitoring health.")
    parser.add_argument("--app-url", default="http://127.0.0.1:5000", help="Base URL of Flask app")
    parser.add_argument("--include-monitoring", action="store_true", help="Also probe Prometheus, Grafana, and Alertmanager")
    parser.add_argument("--timeout", type=float, default=5.0, help="HTTP timeout in seconds")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    report = run_health_checks(
        app_url=args.app_url,
        include_monitoring=args.include_monitoring,
        timeout=args.timeout,
    )

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for check in report["checks"]:
            state = "PASS" if check["healthy"] else "FAIL"
            detail = f"HTTP {check['status_code']} ({check['latency_ms']} ms)" if check["status_code"] else check["error"]
            print(f"[{state}] {check['url']} -> {detail}")

    return 0 if report["overall_healthy"] else 1


if __name__ == "__main__":
    sys.exit(main())
