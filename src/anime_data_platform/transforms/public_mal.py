"""Transforms for publicly crawled MAL user pages."""

from __future__ import annotations

from typing import Any

import pandas as pd


def build_public_user_profile_frame(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Convert public profile crawl summaries into a table."""

    return pd.DataFrame(records)


def build_public_user_animelist_frame(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Convert public anime-list crawl summaries into a table."""

    return pd.DataFrame(records)


def flatten_public_animelist_items(
    username: str, items: list[dict[str, Any]]
) -> dict[str, pd.DataFrame]:
    """Flatten embedded public MAL anime-list items into relational tables."""

    animelist_rows: list[dict[str, Any]] = []
    genre_rows: list[dict[str, Any]] = []
    studio_rows: list[dict[str, Any]] = []
    licensor_rows: list[dict[str, Any]] = []
    demographic_rows: list[dict[str, Any]] = []

    for item in items:
        anime_id = item.get("anime_id")
        animelist_rows.append(
            {
                "username": username,
                "anime_id": anime_id,
                "user_status": item.get("status"),
                "user_score": item.get("score"),
                "tags": item.get("tags"),
                "is_rewatching": item.get("is_rewatching"),
                "num_watched_episodes": item.get("num_watched_episodes"),
                "created_at_epoch": item.get("created_at"),
                "updated_at_epoch": item.get("updated_at"),
                "anime_title": item.get("anime_title"),
                "anime_title_eng": item.get("anime_title_eng"),
                "title_localized": item.get("title_localized"),
                "anime_num_episodes": item.get("anime_num_episodes"),
                "anime_airing_status": item.get("anime_airing_status"),
                "anime_total_members": item.get("anime_total_members"),
                "anime_total_scores": item.get("anime_total_scores"),
                "anime_score_val": item.get("anime_score_val"),
                "anime_score_diff": item.get("anime_score_diff"),
                "anime_popularity": item.get("anime_popularity"),
                "has_episode_video": item.get("has_episode_video"),
                "has_promotion_video": item.get("has_promotion_video"),
                "has_video": item.get("has_video"),
                "video_url": item.get("video_url"),
                "anime_url": item.get("anime_url"),
                "anime_image_path": item.get("anime_image_path"),
                "is_added_to_list": item.get("is_added_to_list"),
                "anime_media_type_string": item.get("anime_media_type_string"),
                "anime_mpaa_rating_string": item.get("anime_mpaa_rating_string"),
                "start_date_string": item.get("start_date_string"),
                "finish_date_string": item.get("finish_date_string"),
                "anime_start_date_string": item.get("anime_start_date_string"),
                "anime_end_date_string": item.get("anime_end_date_string"),
                "days_string": item.get("days_string"),
                "storage_string": item.get("storage_string"),
                "priority_string": item.get("priority_string"),
                "notes": item.get("notes"),
                "editable_notes": item.get("editable_notes"),
                "anime_season_year": (item.get("anime_season") or {}).get("year"),
                "anime_season_name": (item.get("anime_season") or {}).get("season"),
            }
        )

        for genre in item.get("genres") or []:
            genre_rows.append(
                {
                    "username": username,
                    "anime_id": anime_id,
                    "genre_id": genre.get("id"),
                    "genre_name": genre.get("name"),
                }
            )

        for studio in item.get("anime_studios") or []:
            studio_rows.append(
                {
                    "username": username,
                    "anime_id": anime_id,
                    "studio_id": studio.get("id"),
                    "studio_name": studio.get("name"),
                }
            )

        for licensor in item.get("anime_licensors") or []:
            licensor_rows.append(
                {
                    "username": username,
                    "anime_id": anime_id,
                    "licensor_id": licensor.get("id"),
                    "licensor_name": licensor.get("name"),
                }
            )

        for demographic in item.get("demographics") or []:
            demographic_rows.append(
                {
                    "username": username,
                    "anime_id": anime_id,
                    "demographic_id": demographic.get("id"),
                    "demographic_name": demographic.get("name"),
                }
            )

    return {
        "public_user_animelist_entries": pd.DataFrame(animelist_rows),
        "public_user_animelist_genres": pd.DataFrame(genre_rows).drop_duplicates(),
        "public_user_animelist_studios": pd.DataFrame(studio_rows).drop_duplicates(),
        "public_user_animelist_licensors": pd.DataFrame(licensor_rows).drop_duplicates(),
        "public_user_animelist_demographics": pd.DataFrame(demographic_rows).drop_duplicates(),
    }


def build_public_review_frame(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Convert public anime review records into a table."""

    return pd.DataFrame(records)
