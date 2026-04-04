"""Configuration helpers for the anime data platform."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    """Minimal runtime configuration loaded from environment variables."""

    app_env: str = os.getenv("APP_ENV", "dev")
    bronze_storage_root: str = os.getenv("BRONZE_STORAGE_ROOT", "data/bronze")
    storage_backend: str = os.getenv("STORAGE_BACKEND", "local")
    gcp_project_id: str | None = os.getenv("GCP_PROJECT_ID")
    gcs_raw_bucket: str | None = os.getenv("GCS_RAW_BUCKET")
    gcs_raw_prefix: str = os.getenv("GCS_RAW_PREFIX", "bronze")
    gcs_image_bucket: str | None = os.getenv("GCS_IMAGE_BUCKET")
    gcs_image_prefix: str = os.getenv("GCS_IMAGE_PREFIX", "raw_assets/images")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    mal_client_id: str | None = os.getenv("MAL_CLIENT_ID")


def get_config() -> AppConfig:
    """Return the current application configuration."""

    return AppConfig()
