"""MyAnimeList API client."""

from __future__ import annotations

from typing import Any
from urllib.parse import parse_qs, urlparse

import requests


class MyAnimeListClient:
    """Thin wrapper around the MyAnimeList REST API."""

    def __init__(self, client_id: str, base_url: str = "https://api.myanimelist.net/v2") -> None:
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"X-MAL-CLIENT-ID": client_id})

    def get_anime_ranking(self, ranking_type: str = "all", limit: int = 10) -> dict[str, Any]:
        """Fetch a small ranking sample for smoke-test style ingestion."""

        response = self.session.get(
            f"{self.base_url}/anime/ranking",
            params={"ranking_type": ranking_type, "limit": limit},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def get_anime_ranking_page(
        self, ranking_type: str = "all", limit: int = 100, offset: int = 0
    ) -> dict[str, Any]:
        """Fetch a page of ranked anime."""

        response = self.session.get(
            f"{self.base_url}/anime/ranking",
            params={"ranking_type": ranking_type, "limit": limit, "offset": offset},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def get_anime_details(self, anime_id: int, fields: list[str]) -> dict[str, Any]:
        """Fetch detailed metadata for a single anime."""

        response = self.session.get(
            f"{self.base_url}/anime/{anime_id}",
            params={"fields": ",".join(fields)},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()


    @staticmethod
    def extract_next_offset(payload: dict[str, Any]) -> int | None:
        """Parse the next page offset from the paging link when present."""

        next_url = payload.get("paging", {}).get("next")
        if not next_url:
            return None
        parsed = urlparse(next_url)
        offsets = parse_qs(parsed.query).get("offset")
        if not offsets:
            return None
        return int(offsets[0])
