"""Public web crawler for MyAnimeList user-facing pages."""

from __future__ import annotations

import html
import json
import re
from typing import Any

import requests
from bs4 import BeautifulSoup


class PublicMyAnimeListCrawler:
    """Fetch publicly visible MAL pages for user-oriented crawling workflows."""

    def __init__(self, base_url: str = "https://myanimelist.net") -> None:
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
                )
            }
        )

    def fetch_profile_html(self, username: str) -> str:
        """Fetch a public MAL profile page."""

        response = self.session.get(f"{self.base_url}/profile/{username}", timeout=30)
        response.raise_for_status()
        return response.text

    def fetch_animelist_html(self, username: str) -> str:
        """Fetch a public MAL anime list page."""

        response = self.session.get(f"{self.base_url}/animelist/{username}", timeout=30)
        response.raise_for_status()
        return response.text

    def fetch_animelist_page_json(self, username: str, offset: int = 0, status: int = 7) -> list[dict[str, Any]]:
        """Fetch a paginated public MAL anime list JSON page."""

        response = self.session.get(
            f"{self.base_url}/animelist/{username}/load.json",
            params={"offset": offset, "status": status},
            headers={"X-Requested-With": "XMLHttpRequest"},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def fetch_reviews_html(self, page: int = 1) -> str:
        """Fetch a public MAL anime reviews page."""

        params = {"t": "anime"}
        if page > 1:
            params["p"] = page
        response = self.session.get(f"{self.base_url}/reviews.php", params=params, timeout=30)
        response.raise_for_status()
        return response.text

    def fetch_forum_html(self, page: int = 1) -> str:
        """Fetch the MAL forum landing page or a paginated forum view when available."""

        params = {"p": page} if page > 1 else None
        response = self.session.get(f"{self.base_url}/forum/", params=params, timeout=30)
        response.raise_for_status()
        return response.text

    def parse_profile_summary(self, html_text: str, username: str) -> dict[str, Any]:
        """Extract a small public profile summary from HTML."""

        soup = BeautifulSoup(html_text, "html.parser")
        title = soup.title.get_text(" ", strip=True) if soup.title else username
        return {
            "username": username,
            "page_title": title,
            "raw_html_length": len(html_text),
        }

    def parse_animelist_summary(self, html_text: str, username: str) -> dict[str, Any]:
        """Extract a minimal anime-list crawl summary from HTML."""

        soup = BeautifulSoup(html_text, "html.parser")
        title = soup.title.get_text(" ", strip=True) if soup.title else username
        return {
            "username": username,
            "page_title": title,
            "raw_html_length": len(html_text),
            "contains_anime_list_text": "animelist" in html_text.lower(),
        }

    def extract_animelist_items(self, html_text: str) -> list[dict[str, Any]]:
        """Extract the embedded public anime-list JSON payload from the HTML."""

        match = re.search(r'data-items="([^"]*)"', html_text)
        if not match:
            return []

        payload = html.unescape(match.group(1))
        if not payload.strip():
            return []

        return json.loads(payload)

    def parse_review_page_summary(self, html_text: str, page: int) -> dict[str, Any]:
        """Extract a small summary for a reviews listing page."""

        soup = BeautifulSoup(html_text, "html.parser")
        title = soup.title.get_text(" ", strip=True) if soup.title else "Anime Reviews"
        return {
            "page_number": page,
            "page_title": title,
            "raw_html_length": len(html_text),
            "review_element_count": len(soup.select("div.review-element")),
        }

    def extract_review_items(self, html_text: str) -> list[dict[str, Any]]:
        """Parse review listing cards into structured records."""

        soup = BeautifulSoup(html_text, "html.parser")
        items: list[dict[str, Any]] = []

        for review in soup.select("div.review-element"):
            title_link = review.select_one(".titleblock a.title")
            username_link = review.select_one(".username a")
            update_at = review.select_one(".update_at")
            tag = review.select_one(".tags .tag")
            rating = review.select_one(".rating .num")
            reaction = review.select_one(".btn-reaction")
            body = review.select_one(".text")
            reviewer_image = review.select_one(".thumb a img")
            anime_image = review.select_one(".thumb-right a img")

            anime_url = title_link.get("href") if title_link else None
            anime_id_match = re.search(r"/anime/(\d+)/", anime_url or "")
            review_id = reaction.get("data-id") if reaction else None

            full_text = ""
            if body:
                hidden = body.select_one(".js-hidden")
                visible = body.select_one(".js-visible")
                for noisy in body.select(".thumb-right, .js-visible"):
                    noisy.extract()
                if hidden:
                    hidden_text = hidden.get_text("\n", strip=True)
                    hidden.extract()
                else:
                    hidden_text = ""
                body_text = body.get_text("\n", strip=True)
                full_text = f"{body_text} {hidden_text}".strip()
                if visible:
                    visible.extract()

            items.append(
                {
                    "review_id": int(review_id) if review_id else None,
                    "username": username_link.get_text(strip=True) if username_link else None,
                    "user_profile_url": username_link.get("href") if username_link else None,
                    "anime_id": int(anime_id_match.group(1)) if anime_id_match else None,
                    "anime_title": title_link.get_text(strip=True) if title_link else None,
                    "anime_url": anime_url,
                    "review_updated_at": update_at.get_text(strip=True) if update_at else None,
                    "review_updated_time_detail": update_at.get("title") if update_at else None,
                    "review_sentiment_tag": tag.get_text(" ", strip=True) if tag else None,
                    "review_rating": int(rating.get_text(strip=True)) if rating else None,
                    "review_text": full_text,
                    "reviewer_image_url": reviewer_image.get("src") or reviewer_image.get("data-src")
                    if reviewer_image
                    else None,
                    "anime_image_url": anime_image.get("data-src") or anime_image.get("src")
                    if anime_image
                    else None,
                }
            )

        return items

    def discover_usernames_from_html(self, html_text: str) -> list[str]:
        """Extract distinct public profile usernames from arbitrary MAL HTML."""

        usernames = re.findall(r"/profile/([A-Za-z0-9_\-]+)", html_text)
        return sorted(set(usernames))
