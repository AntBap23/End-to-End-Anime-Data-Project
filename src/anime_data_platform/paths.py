"""Path utilities used across local development workflows."""

from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIGS_DIR = PROJECT_ROOT / "configs"
DATA_DIR = PROJECT_ROOT / "data"
LOCAL_DATA_DIR = PROJECT_ROOT / "local"
SQL_DIR = PROJECT_ROOT / "sql"
