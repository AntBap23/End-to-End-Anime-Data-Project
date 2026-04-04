"""Core entities planned for ingestion and analytics modeling."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AnimeRecord:
    """High-level placeholder for anime-level metadata."""

    source_id: int
    title: str
