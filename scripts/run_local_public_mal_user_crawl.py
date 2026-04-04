"""Run the public MAL user crawler and land raw artifacts to local or GCS."""

from __future__ import annotations

import argparse
from pathlib import Path
from pprint import pprint
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from anime_data_platform.pipelines.ingestion.public_mal_users import run_raw_public_user_crawl


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("usernames", nargs="+", help="Public MAL usernames to crawl")
    parser.add_argument(
        "--review-pages",
        type=int,
        default=1,
        help="Number of public anime review listing pages to ingest",
    )
    parser.add_argument(
        "--download-images",
        action="store_true",
        help="Download anime image assets when STORAGE_BACKEND=gcs",
    )
    args = parser.parse_args()
    outputs = run_raw_public_user_crawl(
        usernames=args.usernames,
        review_pages=args.review_pages,
        download_images=args.download_images,
    )
    pprint(outputs)


if __name__ == "__main__":
    main()
