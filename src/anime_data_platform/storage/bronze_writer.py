"""Utilities for writing raw payloads into the bronze layer."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class BronzeWriter:
    """Simple local bronze writer that mirrors future object-storage layout."""

    def __init__(self, root: str) -> None:
        self.root = Path(root)

    def write_json(self, dataset: str, payload: dict[str, Any]) -> Path:
        ingestion_date = datetime.now(timezone.utc).date().isoformat()
        target_dir = self.root / dataset / f"ingestion_date={ingestion_date}"
        target_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        target_path = target_dir / f"batch_{timestamp}.json"
        target_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return target_path
