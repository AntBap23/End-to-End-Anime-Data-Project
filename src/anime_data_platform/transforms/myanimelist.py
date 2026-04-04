"""Transform raw MyAnimeList API payloads into tabular datasets."""

from __future__ import annotations

from typing import Any

import pandas as pd


DETAIL_FIELDS = [
    "id",
    "title",
    "main_picture",
    "pictures",
    "alternative_titles",
    "start_date",
    "end_date",
    "synopsis",
    "background",
    "mean",
    "rank",
    "popularity",
    "num_list_users",
    "num_scoring_users",
    "nsfw",
    "created_at",
    "updated_at",
    "media_type",
    "status",
    "genres",
    "num_episodes",
    "start_season",
    "broadcast",
    "source",
    "average_episode_duration",
    "rating",
    "studios",
    "statistics",
    "related_anime",
    "recommendations",
]


def flatten_anime_details(records: list[dict[str, Any]]) -> dict[str, pd.DataFrame]:
    """Convert MAL anime detail payloads into silver-layer DataFrames."""

    anime_rows: list[dict[str, Any]] = []
    genre_rows: list[dict[str, Any]] = []
    studio_rows: list[dict[str, Any]] = []
    picture_rows: list[dict[str, Any]] = []
    recommendation_rows: list[dict[str, Any]] = []
    related_anime_rows: list[dict[str, Any]] = []

    for record in records:
        anime_id = record["id"]
        stats = record.get("statistics", {})
        status_stats = stats.get("status", {})
        anime_rows.append(
            {
                "anime_id": anime_id,
                "title": record.get("title"),
                "english_title": record.get("alternative_titles", {}).get("en"),
                "japanese_title": record.get("alternative_titles", {}).get("ja"),
                "start_date": record.get("start_date"),
                "end_date": record.get("end_date"),
                "synopsis": record.get("synopsis"),
                "background": record.get("background"),
                "mean_score": record.get("mean"),
                "rank": record.get("rank"),
                "popularity": record.get("popularity"),
                "num_list_users": record.get("num_list_users"),
                "num_scoring_users": record.get("num_scoring_users"),
                "nsfw": record.get("nsfw"),
                "created_at": record.get("created_at"),
                "updated_at": record.get("updated_at"),
                "media_type": record.get("media_type"),
                "status": record.get("status"),
                "num_episodes": record.get("num_episodes"),
                "season": record.get("start_season", {}).get("season"),
                "season_year": record.get("start_season", {}).get("year"),
                "broadcast_day_of_week": record.get("broadcast", {}).get("day_of_the_week"),
                "broadcast_start_time": record.get("broadcast", {}).get("start_time"),
                "source": record.get("source"),
                "average_episode_duration_seconds": record.get("average_episode_duration"),
                "rating": record.get("rating"),
                "main_picture_medium": record.get("main_picture", {}).get("medium"),
                "main_picture_large": record.get("main_picture", {}).get("large"),
                "watching_users": status_stats.get("watching"),
                "completed_users": status_stats.get("completed"),
                "on_hold_users": status_stats.get("on_hold"),
                "dropped_users": status_stats.get("dropped"),
                "plan_to_watch_users": status_stats.get("plan_to_watch"),
            }
        )

        for genre in record.get("genres", []):
            genre_rows.append(
                {
                    "anime_id": anime_id,
                    "genre_id": genre.get("id"),
                    "genre_name": genre.get("name"),
                }
            )

        for studio in record.get("studios", []):
            studio_rows.append(
                {
                    "anime_id": anime_id,
                    "studio_id": studio.get("id"),
                    "studio_name": studio.get("name"),
                }
            )

        for picture in record.get("pictures", []):
            picture_rows.append(
                {
                    "anime_id": anime_id,
                    "medium": picture.get("medium"),
                    "large": picture.get("large"),
                }
            )

        for recommendation in record.get("recommendations", []):
            node = recommendation.get("node", {})
            recommendation_rows.append(
                {
                    "anime_id": anime_id,
                    "recommended_anime_id": node.get("id"),
                    "recommended_title": node.get("title"),
                    "num_recommendations": recommendation.get("num_recommendations"),
                }
            )

        for related in record.get("related_anime", []):
            node = related.get("node", {})
            related_anime_rows.append(
                {
                    "anime_id": anime_id,
                    "related_anime_id": node.get("id"),
                    "related_title": node.get("title"),
                    "relationship_type": related.get("relation_type"),
                    "relationship_type_formatted": related.get("relation_type_formatted"),
                }
            )

    anime_frame = pd.DataFrame(anime_rows).sort_values(by=["rank", "anime_id"], na_position="last")
    genre_frame = pd.DataFrame(genre_rows).drop_duplicates()
    studio_frame = pd.DataFrame(studio_rows).drop_duplicates()
    picture_frame = pd.DataFrame(picture_rows).drop_duplicates()
    recommendation_frame = pd.DataFrame(recommendation_rows).drop_duplicates()
    related_anime_frame = pd.DataFrame(related_anime_rows).drop_duplicates()

    return {
        "anime": anime_frame,
        "anime_genres": genre_frame,
        "anime_studios": studio_frame,
        "anime_pictures": picture_frame,
        "anime_recommendations": recommendation_frame,
        "anime_related": related_anime_frame,
    }


def build_marketing_mart(anime_frame: pd.DataFrame) -> pd.DataFrame:
    """Create a simple marketing-facing catalog summary."""

    frame = anime_frame.copy()
    frame["score_band"] = pd.cut(
        frame["mean_score"],
        bins=[0, 6, 7, 8, 10],
        labels=["low", "mid", "high", "elite"],
        include_lowest=True,
    )
    frame["popularity_tier"] = pd.cut(
        frame["popularity"],
        bins=[0, 250, 1000, 5000, 1000000],
        labels=["top_250", "top_1000", "top_5000", "long_tail"],
        include_lowest=True,
    )
    return frame[
        [
            "anime_id",
            "title",
            "media_type",
            "status",
            "season",
            "season_year",
            "mean_score",
            "rank",
            "popularity",
            "score_band",
            "popularity_tier",
            "num_list_users",
            "num_scoring_users",
            "watching_users",
            "completed_users",
            "plan_to_watch_users",
        ]
    ].sort_values(by=["rank", "popularity"], na_position="last")


def build_data_science_features(anime_frame: pd.DataFrame) -> pd.DataFrame:
    """Create a starter feature-style dataset for ML exploration."""

    frame = anime_frame.copy()
    frame["title_length"] = frame["title"].fillna("").str.len()
    frame["is_finished_airing"] = (frame["status"] == "finished_airing").astype(int)
    frame["episodes_known"] = frame["num_episodes"].fillna(0)
    frame["score_per_user_k"] = (
        frame["mean_score"].fillna(0) / frame["num_scoring_users"].replace({0: pd.NA})
    ) * 1000
    frame["score_per_user_k"] = frame["score_per_user_k"].fillna(0)
    return frame[
        [
            "anime_id",
            "title",
            "mean_score",
            "rank",
            "popularity",
            "num_episodes",
            "episodes_known",
            "average_episode_duration_seconds",
            "num_list_users",
            "num_scoring_users",
            "watching_users",
            "completed_users",
            "on_hold_users",
            "dropped_users",
            "plan_to_watch_users",
            "title_length",
            "is_finished_airing",
            "score_per_user_k",
        ]
    ].sort_values(by=["rank", "popularity"], na_position="last")
