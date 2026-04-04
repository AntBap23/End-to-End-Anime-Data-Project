"""Batch-scale public MAL collection with discovery, pagination, and resume state."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from anime_data_platform.config import get_config
from anime_data_platform.sources.public_mal.crawler import PublicMyAnimeListCrawler
from anime_data_platform.storage.crawl_state import CrawlStateStore
from anime_data_platform.storage.object_store import get_raw_writer


def _run_prefix() -> str:
    extract_date = datetime.now(timezone.utc).date().isoformat()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"source=public_mal/dataset=collector/extract_date={extract_date}/run_id={run_id}"


def _state_path() -> Path:
    return Path("data/crawl_state/public_mal_collector.sqlite")


def discover_usernames(
    crawler: PublicMyAnimeListCrawler,
    state: CrawlStateStore,
    review_pages: int,
    forum_pages: int,
    writer,
    run_prefix: str,
) -> dict[str, int]:
    discovered_total = 0

    for page in range(1, review_pages + 1):
        html = crawler.fetch_reviews_html(page=page)
        writer.write_text(f"{run_prefix}/discovery/reviews/page={page}.html", html, "text/html")
        usernames = crawler.discover_usernames_from_html(html)
        state.register_usernames(usernames, source=f"reviews_page_{page}")
        discovered_total += len(usernames)

    for page in range(1, forum_pages + 1):
        html = crawler.fetch_forum_html(page=page)
        writer.write_text(f"{run_prefix}/discovery/forum/page={page}.html", html, "text/html")
        usernames = crawler.discover_usernames_from_html(html)
        state.register_usernames(usernames, source=f"forum_page_{page}")
        discovered_total += len(usernames)

    return {"discovered_usernames": discovered_total}


def collect_public_users(
    max_users: int = 50,
    max_offsets_per_user: int = 5,
    review_pages: int = 3,
    forum_pages: int = 1,
    list_status: int = 7,
) -> dict[str, int | str]:
    """Run a resumable batch collector for public MAL users and reviews."""

    crawler = PublicMyAnimeListCrawler()
    config = get_config()
    writer = get_raw_writer(config)
    state = CrawlStateStore(_state_path())
    run_prefix = _run_prefix()

    discovery_summary = discover_usernames(
        crawler=crawler,
        state=state,
        review_pages=review_pages,
        forum_pages=forum_pages,
        writer=writer,
        run_prefix=run_prefix,
    )

    pending_users = state.get_pending_usernames(limit=max_users)
    crawled_users = 0

    for username in pending_users:
        state.start_user(username)
        try:
            profile_html = crawler.fetch_profile_html(username)
            writer.write_text(f"{run_prefix}/profiles/username={username}/profile.html", profile_html, "text/html")

            last_completed_offset = state.get_last_offset(username)
            start_offset = 0 if last_completed_offset < 0 else last_completed_offset + 300
            current_offset = start_offset
            processed_pages = 0

            while processed_pages < max_offsets_per_user:
                items = crawler.fetch_animelist_page_json(
                    username=username,
                    offset=current_offset,
                    status=list_status,
                )
                writer.write_json(
                    f"{run_prefix}/animelists/username={username}/offset={current_offset}.json",
                    items,
                )
                if not items:
                    state.mark_user_progress(username, offset=current_offset, complete=True)
                    break

                state.mark_user_progress(username, offset=current_offset, complete=False)
                current_offset += 300
                processed_pages += 1

            else:
                state.mark_user_progress(username, offset=current_offset - 300, complete=False)

            crawled_users += 1
        except Exception as exc:
            state.mark_user_failed(username, error=str(exc), offset=state.get_last_offset(username))

    state.ensure_review_pages(list(range(1, review_pages + 1)))
    pending_review_pages = state.get_pending_review_pages(limit=review_pages)
    crawled_review_pages = 0

    for page in pending_review_pages:
        try:
            state.start_review_page(page)
            html = crawler.fetch_reviews_html(page=page)
            writer.write_text(f"{run_prefix}/reviews/page={page}/reviews.html", html, "text/html")
            items = crawler.extract_review_items(html)
            writer.write_json(f"{run_prefix}/reviews/page={page}/items.json", items)
            usernames = [item["username"] for item in items if item.get("username")]
            state.register_usernames(usernames, source=f"review_items_page_{page}")
            state.mark_review_page_complete(page)
            crawled_review_pages += 1
        except Exception as exc:
            state.mark_review_page_failed(page, error=str(exc))

    return {
        "state_db": str(_state_path()),
        "run_prefix": run_prefix,
        "discovered_usernames": discovery_summary["discovered_usernames"],
        "queued_users": len(pending_users),
        "crawled_users": crawled_users,
        "crawled_review_pages": crawled_review_pages,
    }
