"""Unit tests for the CloudOps Monitor Flask application."""

import sys
from pathlib import Path

import pytest

# Ensure application directory is importable regardless of test runner cwd
APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from app import create_app  # noqa: E402
from config import Config  # noqa: E402


class HealthyTestConfig(Config):
    TESTING = True
    SIMULATE_UNHEALTHY = False
    SIMULATE_NOT_READY = False
    APP_ENV = "test"
    APP_VERSION = "1.2.0-test"


class UnhealthyTestConfig(HealthyTestConfig):
    SIMULATE_UNHEALTHY = True


class NotReadyTestConfig(HealthyTestConfig):
    SIMULATE_NOT_READY = True


@pytest.fixture
def client():
    app = create_app(HealthyTestConfig)
    with app.test_client() as test_client:
        yield test_client


def test_dashboard_returns_html(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"CloudOps Monitor Service" in response.data
    assert b"v1.2.0-test" in response.data


def test_health_endpoint_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["status"] == "healthy"
    assert payload["version"] == "1.2.0-test"


def test_health_endpoint_unhealthy():
    app = create_app(UnhealthyTestConfig)
    with app.test_client() as test_client:
        response = test_client.get("/health")
        assert response.status_code == 503
        assert response.get_json()["status"] == "unhealthy"


def test_ready_endpoint_ok(client):
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ready"


def test_ready_endpoint_not_ready():
    app = create_app(NotReadyTestConfig)
    with app.test_client() as test_client:
        response = test_client.get("/ready")
        assert response.status_code == 503
        payload = response.get_json()
        assert payload["status"] == "not_ready"
        assert payload["reason"] == "simulated_not_ready"


def test_version_endpoint(client):
    response = client.get("/version")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["version"] == "1.2.0-test"
    assert payload["environment"] == "test"


def test_info_endpoint(client):
    response = client.get("/info")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["application"]["healthy"] is True
    assert "hostname" in payload["server"]
    assert "cpu_usage_percent" in payload["server"]


def test_metrics_endpoint_prometheus_format(client):
    client.get("/health")
    response = client.get("/metrics")
    assert response.status_code == 200
    body = response.data.decode("utf-8")
    assert "http_requests_total" in body
    assert "http_request_duration_seconds" in body
    assert "app_health_status" in body
    assert "app_readiness_status" in body


def test_404_returns_json(client):
    response = client.get("/nonexistent-endpoint")
    assert response.status_code == 404
    assert response.get_json()["error"] == "Not Found"
