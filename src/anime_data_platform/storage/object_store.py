"""Storage backend helpers for raw landing patterns."""

from __future__ import annotations

from anime_data_platform.config import AppConfig
from anime_data_platform.storage.gcs_writer import GCSWriter
from anime_data_platform.storage.local_object_writer import LocalObjectWriter


def get_raw_writer(config: AppConfig):
    """Return the configured raw storage writer."""

    if config.storage_backend == "gcs":
        if not config.gcs_raw_bucket:
            raise ValueError("GCS_RAW_BUCKET is required when STORAGE_BACKEND=gcs.")
        return GCSWriter(
            bucket_name=config.gcs_raw_bucket,
            prefix=config.gcs_raw_prefix,
            project=config.gcp_project_id,
        )
    return LocalObjectWriter(root=config.bronze_storage_root)
