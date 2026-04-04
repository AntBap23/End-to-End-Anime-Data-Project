"""Run the official MAL anime ingestion and land raw artifacts to local or GCS."""

from __future__ import annotations

import argparse
from pprint import pprint
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from anime_data_platform.pipelines.ingestion.myanimelist_anime import run_raw_anime_ingestion


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=25, help="Number of ranked anime to pull")
    parser.add_argument(
        "--ranking-types",
        nargs="*",
        default=None,
        help="Optional ranking types such as all bypopularity tv movie ova special",
    )
    parser.add_argument(
        "--download-images",
        action="store_true",
        help="Download anime image assets when STORAGE_BACKEND=gcs",
    )
    args = parser.parse_args()

    outputs = run_raw_anime_ingestion(
        limit=args.limit,
        ranking_types=args.ranking_types,
        download_images=args.download_images,
    )
    pprint(outputs)


if __name__ == "__main__":
    main()
