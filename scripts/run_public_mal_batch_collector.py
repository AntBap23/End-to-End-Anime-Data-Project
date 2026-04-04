"""Run a resumable batch collector for large-scale public MAL ingestion."""

from __future__ import annotations

import argparse
from pathlib import Path
from pprint import pprint
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from anime_data_platform.pipelines.ingestion.public_mal_batch import collect_public_users


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-users", type=int, default=50)
    parser.add_argument("--max-offsets-per-user", type=int, default=5)
    parser.add_argument("--review-pages", type=int, default=3)
    parser.add_argument("--forum-pages", type=int, default=1)
    parser.add_argument("--list-status", type=int, default=7)
    args = parser.parse_args()

    outputs = collect_public_users(
        max_users=args.max_users,
        max_offsets_per_user=args.max_offsets_per_user,
        review_pages=args.review_pages,
        forum_pages=args.forum_pages,
        list_status=args.list_status,
    )
    pprint(outputs)


if __name__ == "__main__":
    main()
