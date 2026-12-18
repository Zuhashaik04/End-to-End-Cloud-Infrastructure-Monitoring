#!/usr/bin/env python3
"""Collect and summarize Linux/host infrastructure metrics using psutil."""

import argparse
import json
import platform
import socket
import sys
import time
from datetime import datetime, timezone
from typing import Any, Dict

import psutil


def collect_infrastructure_metrics(disk_path: str = "/") -> Dict[str, Any]:
    """Gather CPU, memory, disk, uptime, and network interface statistics."""
    boot_time = psutil.boot_time()
    uptime_seconds = round(max(0.0, time.time() - boot_time), 1)
    vm = psutil.virtual_memory()
    disk = psutil.disk_usage(disk_path)
    net_io = psutil.net_io_counters()
    load_avg = psutil.getloadavg() if hasattr(psutil, "getloadavg") else (0.0, 0.0, 0.0)

    active_interfaces = []
    for name, stats in psutil.net_if_stats().items():
        if stats.isup and name != "lo":
            active_interfaces.append({"interface": name, "speed_mbps": stats.speed, "mtu": stats.mtu})

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "host": {
            "hostname": socket.gethostname(),
            "os": f"{platform.system()} {platform.release()}",
            "architecture": platform.machine(),
            "uptime_seconds": uptime_seconds,
        },
        "cpu": {
            "logical_cores": psutil.cpu_count(logical=True) or 1,
            "usage_percent": round(psutil.cpu_percent(interval=0.5), 1),
            "load_average_1m_5m_15m": [round(val, 2) for val in load_avg],
        },
        "memory": {
            "total_mb": round(vm.total / (1024 * 1024), 1),
            "available_mb": round(vm.available / (1024 * 1024), 1),
            "used_percent": round(vm.percent, 1),
        },
        "disk": {
            "mount": disk_path,
            "total_gb": round(disk.total / (1024 ** 3), 2),
            "free_gb": round(disk.free / (1024 ** 3), 2),
            "used_percent": round(disk.percent, 1),
        },
        "network": {
            "bytes_sent": net_io.bytes_sent,
            "bytes_recv": net_io.bytes_recv,
            "packets_sent": net_io.packets_sent,
            "packets_recv": net_io.packets_recv,
            "errin": net_io.errin,
            "errout": net_io.errout,
            "active_interfaces": active_interfaces,
        },
    }


def format_summary(metrics: Dict[str, Any]) -> str:
    """Render infrastructure metrics as a readable terminal report."""
    host = metrics["host"]
    cpu = metrics["cpu"]
    mem = metrics["memory"]
    disk = metrics["disk"]
    net = metrics["network"]
    lines = [
        f"Infrastructure Snapshot ({metrics['timestamp']})",
        f"  Host       : {host['hostname']} ({host['os']}, {host['architecture']})",
        f"  Uptime     : {host['uptime_seconds']}s",
        f"  CPU        : {cpu['usage_percent']}% across {cpu['logical_cores']} cores (load: {cpu['load_average_1m_5m_15m']})",
        f"  Memory     : {mem['used_percent']}% used ({mem['available_mb']} MB available / {mem['total_mb']} MB total)",
        f"  Disk ({disk['mount']}): {disk['used_percent']}% used ({disk['free_gb']} GB free / {disk['total_gb']} GB total)",
        f"  Network    : RX {net['bytes_recv']} B / TX {net['bytes_sent']} B (errors in/out: {net['errin']}/{net['errout']})",
        f"  Interfaces : {len(net['active_interfaces'])} active non-loopback",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect system infrastructure metrics.")
    parser.add_argument("--disk-path", default="/", help="Filesystem path to inspect (default: /)")
    parser.add_argument("--json", action="store_true", help="Output metrics in JSON format")
    args = parser.parse_args()

    metrics = collect_infrastructure_metrics(disk_path=args.disk_path)
    if args.json:
        print(json.dumps(metrics, indent=2))
    else:
        print(format_summary(metrics))
    return 0


if __name__ == "__main__":
    sys.exit(main())
