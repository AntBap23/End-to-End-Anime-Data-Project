"""Raw-ingestion flow for official MyAnimeList anime metadata."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import pandas as pd

from anime_data_platform.config import get_config
from anime_data_platform.sources.myanimelist.client import MyAnimeListClient
from anime_data_platform.storage.image_asset_manager import (
    build_image_manifest_records,
    download_images_to_gcs,
)
from anime_data_platform.storage.object_store import get_raw_writer


DEFAULT_RANKING_TYPES = ["all", "bypopularity", "tv", "movie", "ova", "special"]


def _run_prefix(source: str, dataset: str) -> str:
    extract_date = datetime.now(timezone.utc).date().isoformat()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"source={source}/dataset={dataset}/extract_date={extract_date}/run_id={run_id}"


def _build_raw_ranking_frame(payload: dict[str, Any], ranking_type: str) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for entry in payload.get("data", []):
        node = entry.get("node", {})
        ranking = entry.get("ranking", {})
        rows.append(
            {
                "anime_id": node.get("id"),
                "title": node.get("title"),
                "rank": ranking.get("rank"),
                "previous_rank": ranking.get("previous_rank"),
                "ranking_type": ranking_type,
            }
        )
    return pd.DataFrame(rows)


def _collect_ranked_anime(
    client: MyAnimeListClient, ranking_types: list[str], limit_per_type: int
) -> tuple[list[dict[str, Any]], pd.DataFrame, list[int]]:
    ranking_payloads: list[dict[str, Any]] = []
    ranking_frames: list[pd.DataFrame] = []
    anime_ids: list[int] = []

    for ranking_type in ranking_types:
        payload = client.get_anime_ranking_page(ranking_type=ranking_type, limit=limit_per_type, offset=0)
        ranking_payloads.append({"ranking_type": ranking_type, "payload": payload})
        frame = _build_raw_ranking_frame(payload, ranking_type=ranking_type)
        if frame.empty:
            continue
        ranking_frames.append(frame)
        anime_ids.extend(frame["anime_id"].dropna().astype(int).tolist())

    ranking_frame = (
        pd.concat(ranking_frames, ignore_index=True).drop_duplicates(
            subset=["ranking_type", "anime_id"]
        )
        if ranking_frames
        else pd.DataFrame(columns=["anime_id", "title", "rank", "previous_rank", "ranking_type"])
    )
    return ranking_payloads, ranking_frame, sorted(set(anime_ids))


def _build_image_manifest(detail_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    source_records: list[dict[str, Any]] = []
    for record in detail_records:
        anime_id = record["id"]
        main_picture = record.get("main_picture") or {}
        for role in ["medium", "large"]:
            image_url = main_picture.get(role)
            if image_url:
                source_records.append(
                    {
                        "entity_type": "official_mal_anime",
                        "entity_id": anime_id,
                        "image_role": f"main_picture_{role}",
                        "image_url": image_url,
                    }
                )

        for index, picture in enumerate(record.get("pictures") or [], start=1):
            for role in ["medium", "large"]:
                image_url = picture.get(role)
                if image_url:
                    source_records.append(
                        {
                            "entity_type": "official_mal_anime",
                            "entity_id": anime_id,
                            "image_role": f"gallery_{index}_{role}",
                            "image_url": image_url,
                        }
                    )

    return build_image_manifest_records(source_records)


def run_raw_anime_ingestion(
    limit: int = 25,
    ranking_types: list[str] | None = None,
    download_images: bool = False,
) -> dict[str, str]:
    """Fetch official MAL anime metadata and land raw artifacts to local or GCS."""

    config = get_config()
    if not config.mal_client_id:
        raise ValueError("MAL_CLIENT_ID is required before running ingestion.")

    client = MyAnimeListClient(client_id=config.mal_client_id)
    ranking_payloads, ranking_frame, anime_ids = _collect_ranked_anime(
        client=client,
        ranking_types=ranking_types or DEFAULT_RANKING_TYPES,
        limit_per_type=limit,
    )
    detail_records = [
        client.get_anime_details(anime_id=int(anime_id), fields=[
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
        ])
        for anime_id in anime_ids
    ]

    writer = get_raw_writer(config)
    run_prefix = _run_prefix(source="official_mal", dataset="anime")

    outputs = {
        "ranking_manifest": writer.write_text(
            f"{run_prefix}/manifests/ranking_index.json",
            ranking_frame.to_json(orient="records", indent=2),
            content_type="application/json",
        ),
        "detail_manifest": writer.write_text(
            f"{run_prefix}/manifests/anime_ids.json",
            pd.DataFrame({"anime_id": anime_ids}).to_json(orient="records", indent=2),
            content_type="application/json",
        ),
    }

    for payload_info in ranking_payloads:
        ranking_type = payload_info["ranking_type"]
        outputs[f"ranking_{ranking_type}"] = writer.write_json(
            f"{run_prefix}/ranking/{ranking_type}.json",
            payload_info["payload"],
        )

    for record in detail_records:
        outputs[f"anime_{record['id']}"] = writer.write_json(
            f"{run_prefix}/details/anime_id={record['id']}.json",
            record,
        )

    image_manifest = _build_image_manifest(detail_records)
    outputs["image_manifest"] = writer.write_text(
        f"{run_prefix}/manifests/image_manifest.json",
        pd.DataFrame(image_manifest).to_json(orient="records", indent=2),
        content_type="application/json",
    )

    if download_images and image_manifest and config.storage_backend == "gcs":
        landed = download_images_to_gcs(config=config, manifest_records=image_manifest, run_prefix=run_prefix)
        outputs["image_asset_manifest"] = writer.write_text(
            f"{run_prefix}/manifests/image_assets_landed.json",
            pd.DataFrame(landed).to_json(orient="records", indent=2),
            content_type="application/json",
        )

    return outputs
