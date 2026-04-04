"""Google Cloud Storage writer for bronze-style raw ingestion."""

from __future__ import annotations

import json
from typing import Any


class GCSWriter:
    """Write raw objects to GCS using bucket plus prefix conventions."""

    def __init__(self, bucket_name: str, prefix: str = "", project: str | None = None) -> None:
        from google.cloud import storage

        self.bucket_name = bucket_name
        self.prefix = prefix.strip("/")
        self.client = storage.Client(project=project) if project else storage.Client()
        self.bucket = self.client.bucket(bucket_name)

    def _blob_name(self, relative_path: str) -> str:
        relative_path = relative_path.lstrip("/")
        return f"{self.prefix}/{relative_path}" if self.prefix else relative_path

    def write_text(self, relative_path: str, text: str, content_type: str = "text/plain") -> str:
        blob_name = self._blob_name(relative_path)
        blob = self.bucket.blob(blob_name)
        blob.upload_from_string(text, content_type=content_type)
        return f"gs://{self.bucket_name}/{blob_name}"

    def write_json(self, relative_path: str, payload: Any) -> str:
        return self.write_text(
            relative_path=relative_path,
            text=json.dumps(payload, indent=2),
            content_type="application/json",
        )

    def write_bytes(
        self, relative_path: str, payload: bytes, content_type: str = "application/octet-stream"
    ) -> str:
        blob_name = self._blob_name(relative_path)
        blob = self.bucket.blob(blob_name)
        blob.upload_from_string(payload, content_type=content_type)
        return f"gs://{self.bucket_name}/{blob_name}"
