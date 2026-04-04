"""SQLite-backed crawl state for resumable public collection."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class CrawlStateStore:
    """Persist discovered users, user crawl state, and review page state."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS discovered_users (
                username TEXT PRIMARY KEY,
                source TEXT,
                discovered_at TEXT,
                last_seen_at TEXT
            );

            CREATE TABLE IF NOT EXISTS user_crawl_state (
                username TEXT PRIMARY KEY,
                crawl_status TEXT,
                last_offset INTEGER DEFAULT 0,
                max_offset_completed INTEGER DEFAULT -1,
                attempts INTEGER DEFAULT 0,
                last_error TEXT,
                updated_at TEXT
            );

            CREATE TABLE IF NOT EXISTS review_page_state (
                page_number INTEGER PRIMARY KEY,
                crawl_status TEXT,
                attempts INTEGER DEFAULT 0,
                last_error TEXT,
                updated_at TEXT
            );
            """
        )
        self.conn.commit()

    def register_usernames(self, usernames: list[str], source: str) -> None:
        now = _utc_now()
        for username in usernames:
            self.conn.execute(
                """
                INSERT INTO discovered_users (username, source, discovered_at, last_seen_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(username) DO UPDATE SET
                    last_seen_at=excluded.last_seen_at
                """,
                (username, source, now, now),
            )
            self.conn.execute(
                """
                INSERT INTO user_crawl_state (username, crawl_status, updated_at)
                VALUES (?, 'pending', ?)
                ON CONFLICT(username) DO NOTHING
                """,
                (username, now),
            )
        self.conn.commit()

    def get_pending_usernames(self, limit: int) -> list[str]:
        rows = self.conn.execute(
            """
            SELECT username
            FROM user_crawl_state
            WHERE crawl_status IN ('pending', 'partial', 'failed')
            ORDER BY username
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [row["username"] for row in rows]

    def start_user(self, username: str) -> None:
        self.conn.execute(
            """
            UPDATE user_crawl_state
            SET crawl_status='running',
                attempts=attempts+1,
                updated_at=?
            WHERE username=?
            """,
            (_utc_now(), username),
        )
        self.conn.commit()

    def mark_user_progress(self, username: str, offset: int, complete: bool) -> None:
        self.conn.execute(
            """
            UPDATE user_crawl_state
            SET crawl_status=?,
                last_offset=?,
                max_offset_completed=?,
                last_error=NULL,
                updated_at=?
            WHERE username=?
            """,
            ("completed" if complete else "partial", offset, offset, _utc_now(), username),
        )
        self.conn.commit()

    def mark_user_failed(self, username: str, error: str, offset: int | None = None) -> None:
        self.conn.execute(
            """
            UPDATE user_crawl_state
            SET crawl_status='failed',
                last_error=?,
                last_offset=COALESCE(?, last_offset),
                updated_at=?
            WHERE username=?
            """,
            (error, offset, _utc_now(), username),
        )
        self.conn.commit()

    def get_last_offset(self, username: str) -> int:
        row = self.conn.execute(
            "SELECT max_offset_completed FROM user_crawl_state WHERE username=?",
            (username,),
        ).fetchone()
        if row is None:
            return -1
        return int(row["max_offset_completed"])

    def ensure_review_pages(self, pages: list[int]) -> None:
        now = _utc_now()
        for page in pages:
            self.conn.execute(
                """
                INSERT INTO review_page_state (page_number, crawl_status, updated_at)
                VALUES (?, 'pending', ?)
                ON CONFLICT(page_number) DO NOTHING
                """,
                (page, now),
            )
        self.conn.commit()

    def get_pending_review_pages(self, limit: int) -> list[int]:
        rows = self.conn.execute(
            """
            SELECT page_number
            FROM review_page_state
            WHERE crawl_status IN ('pending', 'failed')
            ORDER BY page_number
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [int(row["page_number"]) for row in rows]

    def start_review_page(self, page: int) -> None:
        self.conn.execute(
            """
            UPDATE review_page_state
            SET crawl_status='running',
                attempts=attempts+1,
                updated_at=?
            WHERE page_number=?
            """,
            (_utc_now(), page),
        )
        self.conn.commit()

    def mark_review_page_complete(self, page: int) -> None:
        self.conn.execute(
            """
            UPDATE review_page_state
            SET crawl_status='completed',
                last_error=NULL,
                updated_at=?
            WHERE page_number=?
            """,
            (_utc_now(), page),
        )
        self.conn.commit()

    def mark_review_page_failed(self, page: int, error: str) -> None:
        self.conn.execute(
            """
            UPDATE review_page_state
            SET crawl_status='failed',
                last_error=?,
                updated_at=?
            WHERE page_number=?
            """,
            (error, _utc_now(), page),
        )
        self.conn.commit()
