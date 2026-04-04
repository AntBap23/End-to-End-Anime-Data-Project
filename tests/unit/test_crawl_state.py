from pathlib import Path

from anime_data_platform.storage.crawl_state import CrawlStateStore


def test_crawl_state_basic_flow(tmp_path: Path) -> None:
    db_path = tmp_path / "state.sqlite"
    state = CrawlStateStore(db_path)

    state.register_usernames(["alice", "bob"], source="test")
    assert state.get_pending_usernames(limit=10) == ["alice", "bob"]

    state.start_user("alice")
    state.mark_user_progress("alice", offset=300, complete=False)
    assert state.get_last_offset("alice") == 300

    state.ensure_review_pages([1, 2])
    assert state.get_pending_review_pages(limit=10) == [1, 2]

    state.start_review_page(1)
    state.mark_review_page_complete(1)
    assert state.get_pending_review_pages(limit=10) == [2]
