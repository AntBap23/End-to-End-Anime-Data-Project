"""Helpers for image manifests and raw image asset landing."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests

from anime_data_platform.config import AppConfig
from anime_data_platform.storage.gcs_writer import GCSWriter


def build_image_manifest_records(source_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Normalize image references into manifest records."""

    records: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    for record in source_records:
        image_url = record.get("image_url")
        entity_id = str(record.get("entity_id"))
        if not image_url:
            continue
        key = (entity_id, image_url)
        if key in seen:
            continue
        seen.add(key)
        suffix = Path(urlparse(image_url).path).suffix or ".img"
        file_hash = hashlib.sha256(image_url.encode("utf-8")).hexdigest()[:16]
        records.append(
            {
                "entity_type": record.get("entity_type"),
                "entity_id": entity_id,
                "image_role": record.get("image_role"),
                "image_url": image_url,
                "asset_file_name": f"{entity_id}_{file_hash}{suffix}",
            }
        )

    return records


def download_images_to_gcs(
    config: AppConfig, manifest_records: list[dict[str, Any]], run_prefix: str
) -> list[dict[str, Any]]:
    """Download image binaries and land them in GCS."""

    if not config.gcs_image_bucket:
        raise ValueError("GCS_IMAGE_BUCKET is required for image asset landing.")

    writer = GCSWriter(
        bucket_name=config.gcs_image_bucket,
        prefix=config.gcs_image_prefix,
        project=config.gcp_project_id,
    )

    landed_records: list[dict[str, Any]] = []
    for record in manifest_records:
        response = requests.get(record["image_url"], timeout=30)
        response.raise_for_status()
        target = (
            f"{run_prefix}/{record['entity_type']}/{record['entity_id']}/"
            f"{record['asset_file_name']}"
        )
        record = record.copy()
        record["gcs_uri"] = writer.write_bytes(
            relative_path=target,
            payload=response.content,
            content_type=response.headers.get("Content-Type", "application/octet-stream"),
        )
        landed_records.append(record)

    return landed_records
