"""Configuration module for the CloudOps Monitor Flask application."""

import os


def _parse_bool(value: str, default: bool = False) -> bool:
    """Convert string environment variable values into booleans safely."""
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    """Environment-driven application configuration with safe defaults."""

    APP_NAME: str = os.getenv("APP_NAME", "CloudOps Monitor Service")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.2.0")
    APP_ENV: str = os.getenv("APP_ENV", "development")
    APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT: int = int(os.getenv("APP_PORT", "5000"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()

    # Controlled simulation toggles for local testing and self-healing demos
    SIMULATE_UNHEALTHY: bool = _parse_bool(os.getenv("SIMULATE_UNHEALTHY"), False)
    SIMULATE_NOT_READY: bool = _parse_bool(os.getenv("SIMULATE_NOT_READY"), False)

    # Git/build metadata (optional, injected at build or deploy time)
    BUILD_SHA: str = os.getenv("BUILD_SHA", "local-dev")
    DEPLOYMENT_TARGET: str = os.getenv("DEPLOYMENT_TARGET", "local-docker")
