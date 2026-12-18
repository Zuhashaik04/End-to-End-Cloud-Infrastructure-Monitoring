"""CloudOps Monitor Service - Flask Web Application with Prometheus Metrics & Health Probes."""

import json
import logging
import os
import platform
import signal
import socket
import sys
import threading
import time
from datetime import datetime, timezone
from typing import Any, Dict, Tuple

import psutil
from flask import Flask, Response, g, jsonify, render_template, request
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Gauge,
    Histogram,
    Info,
    generate_latest,
)

from config import Config


class JsonFormatter(logging.Formatter):
    """Emit structured JSON log lines for cloud-native log aggregation."""

    def format(self, record: logging.LogRecord) -> str:
        log_record: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if hasattr(record, "extra_data") and isinstance(record.extra_data, dict):
            log_record.update(record.extra_data)
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_record)


def configure_logging(level_name: str) -> logging.Logger:
    """Configure structured stdout logging."""
    logger = logging.getLogger("cloudops_app")
    level = getattr(logging, level_name.upper(), logging.INFO)
    logger.setLevel(level)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    logger.propagate = False
    return logger


# Prometheus metric definitions
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total number of HTTP requests handled by the application",
    ["method", "endpoint", "status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)
REQUESTS_IN_PROGRESS = Gauge(
    "http_requests_in_progress",
    "Number of HTTP requests currently in progress",
    ["method", "endpoint"],
)
APP_HEALTH_GAUGE = Gauge(
    "app_health_status",
    "Application liveness status (1 = healthy, 0 = unhealthy)",
)
APP_READINESS_GAUGE = Gauge(
    "app_readiness_status",
    "Application readiness status (1 = ready, 0 = not ready)",
)
APP_UPTIME_GAUGE = Gauge(
    "app_uptime_seconds",
    "Application uptime in seconds",
)
APP_INFO = Info(
    "app_build",
    "Static application metadata",
)


def create_app(config_obj: type = Config) -> Flask:
    """Application factory creating and configuring the Flask instance."""
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config_obj)

    logger = configure_logging(app.config.get("LOG_LEVEL", "INFO"))
    start_time = time.time()
    shutting_down = threading.Event()

    APP_INFO.info(
        {
            "app_name": str(app.config["APP_NAME"]),
            "version": str(app.config["APP_VERSION"]),
            "environment": str(app.config["APP_ENV"]),
            "build_sha": str(app.config["BUILD_SHA"]),
        }
    )

    def _is_healthy() -> bool:
        return not bool(app.config.get("SIMULATE_UNHEALTHY", False))

    def _is_ready() -> bool:
        if shutting_down.is_set():
            return False
        if bool(app.config.get("SIMULATE_NOT_READY", False)):
            return False
        return _is_healthy()

    def _uptime_seconds() -> float:
        return round(max(0.0, time.time() - start_time), 2)

    def _update_status_gauges() -> Tuple[bool, bool, float]:
        healthy = _is_healthy()
        ready = _is_ready()
        uptime = _uptime_seconds()
        APP_HEALTH_GAUGE.set(1 if healthy else 0)
        APP_READINESS_GAUGE.set(1 if ready else 0)
        APP_UPTIME_GAUGE.set(uptime)
        return healthy, ready, uptime

    def _collect_server_metrics() -> Dict[str, Any]:
        """Collect non-sensitive host/container diagnostics safely."""
        vm = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        cpu_percent = psutil.cpu_percent(interval=None)
        return {
            "hostname": socket.gethostname(),
            "platform": platform.system(),
            "platform_release": platform.release(),
            "architecture": platform.machine(),
            "python_version": platform.python_version(),
            "cpu_count": os.cpu_count() or 1,
            "cpu_usage_percent": round(cpu_percent, 1),
            "memory_usage_percent": round(vm.percent, 1),
            "memory_used_mb": round(vm.used / (1024 * 1024), 1),
            "memory_total_mb": round(vm.total / (1024 * 1024), 1),
            "disk_usage_percent": round(disk.percent, 1),
            "pid": os.getpid(),
        }

    @app.before_request
    def before_request() -> None:
        g.start_time = time.perf_counter()
        endpoint = request.path or "unknown"
        REQUESTS_IN_PROGRESS.labels(method=request.method, endpoint=endpoint).inc()

    @app.after_request
    def after_request(response: Response) -> Response:
        endpoint = request.path or "unknown"
        duration = time.perf_counter() - getattr(g, "start_time", time.perf_counter())
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=endpoint,
            status=str(response.status_code),
        ).inc()
        REQUEST_LATENCY.labels(method=request.method, endpoint=endpoint).observe(duration)
        REQUESTS_IN_PROGRESS.labels(method=request.method, endpoint=endpoint).dec()

        if endpoint != "/metrics":
            logger.info(
                "HTTP request processed",
                extra={
                    "extra_data": {
                        "method": request.method,
                        "path": endpoint,
                        "status_code": response.status_code,
                        "duration_ms": round(duration * 1000, 2),
                        "remote_addr": request.remote_addr,
                    }
                },
            )
        return response

    @app.route("/", methods=["GET"])
    def dashboard() -> str:
        healthy, ready, uptime = _update_status_gauges()
        server = _collect_server_metrics()
        status_label = "Healthy" if (healthy and ready) else ("Degraded" if healthy else "Unhealthy")
        context = {
            "app_name": app.config["APP_NAME"],
            "app_version": app.config["APP_VERSION"],
            "environment": app.config["APP_ENV"],
            "deployment_target": app.config["DEPLOYMENT_TARGET"],
            "build_sha": app.config["BUILD_SHA"],
            "healthy": healthy,
            "ready": ready,
            "status_label": status_label,
            "uptime_seconds": uptime,
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            "server": server,
        }
        return render_template("index.html", **context)

    @app.route("/health", methods=["GET"])
    def health() -> Tuple[Response, int]:
        healthy, _, uptime = _update_status_gauges()
        payload = {
            "status": "healthy" if healthy else "unhealthy",
            "application": app.config["APP_NAME"],
            "version": app.config["APP_VERSION"],
            "uptime_seconds": uptime,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        return jsonify(payload), 200 if healthy else 503

    @app.route("/ready", methods=["GET"])
    def ready() -> Tuple[Response, int]:
        _, is_ready_flag, uptime = _update_status_gauges()
        reason = "ready"
        if shutting_down.is_set():
            reason = "shutting_down"
        elif app.config.get("SIMULATE_NOT_READY", False):
            reason = "simulated_not_ready"
        elif app.config.get("SIMULATE_UNHEALTHY", False):
            reason = "unhealthy"

        payload = {
            "status": "ready" if is_ready_flag else "not_ready",
            "reason": reason,
            "uptime_seconds": uptime,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        return jsonify(payload), 200 if is_ready_flag else 503

    @app.route("/version", methods=["GET"])
    def version() -> Tuple[Response, int]:
        return (
            jsonify(
                {
                    "application": app.config["APP_NAME"],
                    "version": app.config["APP_VERSION"],
                    "build_sha": app.config["BUILD_SHA"],
                    "environment": app.config["APP_ENV"],
                }
            ),
            200,
        )

    @app.route("/info", methods=["GET"])
    def info() -> Tuple[Response, int]:
        healthy, is_ready_flag, uptime = _update_status_gauges()
        server = _collect_server_metrics()
        return (
            jsonify(
                {
                    "application": {
                        "name": app.config["APP_NAME"],
                        "version": app.config["APP_VERSION"],
                        "environment": app.config["APP_ENV"],
                        "deployment_target": app.config["DEPLOYMENT_TARGET"],
                        "build_sha": app.config["BUILD_SHA"],
                        "status": "operational" if (healthy and is_ready_flag) else "degraded",
                        "healthy": healthy,
                        "ready": is_ready_flag,
                        "uptime_seconds": uptime,
                    },
                    "server": server,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
            ),
            200,
        )

    @app.route("/metrics", methods=["GET"])
    def metrics() -> Response:
        _update_status_gauges()
        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

    @app.errorhandler(404)
    def handle_not_found(error: Exception) -> Tuple[Response, int]:
        return (
            jsonify(
                {
                    "error": "Not Found",
                    "message": "The requested endpoint does not exist.",
                    "path": request.path,
                }
            ),
            404,
        )

    @app.errorhandler(500)
    def handle_internal_error(error: Exception) -> Tuple[Response, int]:
        logger.error("Unhandled internal server error", exc_info=error)
        return (
            jsonify(
                {
                    "error": "Internal Server Error",
                    "message": "An unexpected application error occurred.",
                }
            ),
            500,
        )

    def _graceful_shutdown(signum: int, _frame: Any) -> None:
        logger.info(
            "Received shutdown signal, marking application not ready",
            extra={"extra_data": {"signal": signum}},
        )
        shutting_down.set()
        APP_READINESS_GAUGE.set(0)

    if threading.current_thread() is threading.main_thread():
        signal.signal(signal.SIGTERM, _graceful_shutdown)
        signal.signal(signal.SIGINT, _graceful_shutdown)

    _update_status_gauges()
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=Config.APP_HOST, port=Config.APP_PORT)
