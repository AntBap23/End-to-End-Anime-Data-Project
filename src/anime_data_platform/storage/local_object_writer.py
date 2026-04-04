"""Local filesystem writer for bronze-style raw ingestion."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class LocalObjectWriter:
    """Write raw objects to a local bronze root using object-store-like paths."""

    def __init__(self, root: str) -> None:
        self.root = Path(root)

    def _path(self, relative_path: str) -> Path:
        return self.root / relative_path

    def write_text(self, relative_path: str, text: str, content_type: str = "text/plain") -> str:
        target = self._path(relative_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        return str(target)

    def write_json(self, relative_path: str, payload: Any) -> str:
        return self.write_text(relative_path=relative_path, text=json.dumps(payload, indent=2))

    def write_bytes(
        self, relative_path: str, payload: bytes, content_type: str = "application/octet-stream"
    ) -> str:
        target = self._path(relative_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        return str(target)
