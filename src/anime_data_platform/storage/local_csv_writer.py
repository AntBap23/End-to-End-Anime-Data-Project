"""Writers for local CSV-based testing outputs."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


class LocalCSVWriter:
    """Write DataFrames into a local directory tree for test-mode pipelines."""

    def __init__(self, root: str) -> None:
        self.root = Path(root)

    def write_frame(self, relative_path: str, frame: pd.DataFrame) -> Path:
        target_path = self.root / relative_path
        target_path.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(target_path, index=False)
        return target_path
