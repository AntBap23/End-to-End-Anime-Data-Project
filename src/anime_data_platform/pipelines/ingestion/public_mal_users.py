"""Raw-ingestion flow for publicly visible MyAnimeList user pages."""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from anime_data_platform.config import get_config
from anime_data_platform.sources.public_mal.crawler import PublicMyAnimeListCrawler
from anime_data_platform.storage.image_asset_manager import (
    build_image_manifest_records,
    download_images_to_gcs,
)
from anime_data_platform.storage.object_store import get_raw_writer
from anime_data_platform.transforms.public_mal import (
    build_public_user_animelist_frame,
    build_public_review_frame,
    build_public_user_profile_frame,
    flatten_public_animelist_items,
)


def _run_prefix(source: str, dataset: str) -> str:
    extract_date = datetime.now(timezone.utc).date().isoformat()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"source={source}/dataset={dataset}/extract_date={extract_date}/run_id={run_id}"


def _build_public_image_manifest(
    entries_frame: pd.DataFrame, review_frame: pd.DataFrame
) -> list[dict[str, str]]:
    source_records = [
        {
            "entity_type": "public_mal_user_animelist",
            "entity_id": row["anime_id"],
            "image_role": "cover",
            "image_url": row["anime_image_path"],
        }
        for _, row in entries_frame.iterrows()
        if pd.notna(row.get("anime_image_path"))
    ]
    source_records.extend(
        [
            {
                "entity_type": "public_mal_review_anime",
                "entity_id": row["anime_id"],
                "image_role": "review_anime_thumb",
                "image_url": row["anime_image_url"],
            }
            for _, row in review_frame.iterrows()
            if pd.notna(row.get("anime_image_url"))
        ]
    )
    source_records.extend(
        [
            {
                "entity_type": "public_mal_review_user",
                "entity_id": row["username"],
                "image_role": "review_user_avatar",
                "image_url": row["reviewer_image_url"],
            }
            for _, row in review_frame.iterrows()
            if pd.notna(row.get("reviewer_image_url"))
        ]
    )
    return build_image_manifest_records(source_records)


def run_raw_public_user_crawl(
    usernames: list[str], download_images: bool = False, review_pages: int = 1
) -> dict[str, str]:
    """Fetch public MAL user pages and land raw crawl artifacts to local or GCS."""

    crawler = PublicMyAnimeListCrawler()
    writer = get_raw_writer(get_config())
    config = get_config()
    run_prefix = _run_prefix(source="public_mal", dataset="users")

    profile_records = []
    animelist_records = []
    crawl_status_records = []
    entry_frames = []
    genre_frames = []
    studio_frames = []
    licensor_frames = []
    demographic_frames = []
    review_page_records = []
    review_records = []
    outputs: dict[str, str] = {}

    for username in usernames:
        try:
            profile_html = crawler.fetch_profile_html(username)
            animelist_html = crawler.fetch_animelist_html(username)
            outputs[f"profile_html_{username}"] = writer.write_text(
                f"{run_prefix}/profiles/username={username}/profile.html",
                profile_html,
                content_type="text/html",
            )
            outputs[f"animelist_html_{username}"] = writer.write_text(
                f"{run_prefix}/animelists/username={username}/animelist.html",
                animelist_html,
                content_type="text/html",
            )

            items = crawler.extract_animelist_items(animelist_html)
            outputs[f"animelist_items_{username}"] = writer.write_json(
                f"{run_prefix}/animelists/username={username}/items.json",
                items,
            )

            profile_records.append(crawler.parse_profile_summary(profile_html, username=username))
            animelist_records.append(crawler.parse_animelist_summary(animelist_html, username=username))
            flattened = flatten_public_animelist_items(username=username, items=items)
            entry_frames.append(flattened["public_user_animelist_entries"])
            genre_frames.append(flattened["public_user_animelist_genres"])
            studio_frames.append(flattened["public_user_animelist_studios"])
            licensor_frames.append(flattened["public_user_animelist_licensors"])
            demographic_frames.append(flattened["public_user_animelist_demographics"])
            crawl_status_records.append({"username": username, "status": "success", "error": None})
        except Exception as exc:
            crawl_status_records.append({"username": username, "status": "failed", "error": str(exc)})

    for page in range(1, review_pages + 1):
        reviews_html = crawler.fetch_reviews_html(page=page)
        outputs[f"reviews_html_page_{page}"] = writer.write_text(
            f"{run_prefix}/reviews/page={page}/reviews.html",
            reviews_html,
            content_type="text/html",
        )
        page_summary = crawler.parse_review_page_summary(reviews_html, page=page)
        review_page_records.append(page_summary)
        page_reviews = crawler.extract_review_items(reviews_html)
        review_records.extend(page_reviews)
        outputs[f"reviews_items_page_{page}"] = writer.write_json(
            f"{run_prefix}/reviews/page={page}/items.json",
            page_reviews,
        )

    profile_frame = build_public_user_profile_frame(profile_records)
    animelist_frame = build_public_user_animelist_frame(animelist_records)
    review_page_frame = pd.DataFrame(review_page_records)
    review_frame = build_public_review_frame(review_records)
    entries_frame = pd.concat(entry_frames, ignore_index=True) if entry_frames else pd.DataFrame()
    genres_frame = pd.concat(genre_frames, ignore_index=True) if genre_frames else pd.DataFrame()
    studios_frame = pd.concat(studio_frames, ignore_index=True) if studio_frames else pd.DataFrame()
    licensors_frame = pd.concat(licensor_frames, ignore_index=True) if licensor_frames else pd.DataFrame()
    demographics_frame = (
        pd.concat(demographic_frames, ignore_index=True) if demographic_frames else pd.DataFrame()
    )
    crawl_status_frame = pd.DataFrame(crawl_status_records)

    outputs["profile_manifest"] = writer.write_text(
        f"{run_prefix}/manifests/public_user_profiles.json",
        profile_frame.to_json(orient="records", indent=2),
        content_type="application/json",
    )
    outputs["animelist_manifest"] = writer.write_text(
        f"{run_prefix}/manifests/public_user_animelists.json",
        animelist_frame.to_json(orient="records", indent=2),
        content_type="application/json",
    )
    outputs["crawl_status"] = writer.write_text(
        f"{run_prefix}/manifests/crawl_status.json",
        crawl_status_frame.to_json(orient="records", indent=2),
        content_type="application/json",
    )
    outputs["animelist_entries_manifest"] = writer.write_text(
        f"{run_prefix}/manifests/public_user_animelist_entries.json",
        entries_frame.to_json(orient="records", indent=2),
        content_type="application/json",
    )
    outputs["animelist_genres_manifest"] = writer.write_text(
        f"{run_prefix}/manifests/public_user_animelist_genres.json",
        genres_frame.to_json(orient="records", indent=2),
        content_type="application/json",
    )
    outputs["animelist_studios_manifest"] = writer.write_text(
        f"{run_prefix}/manifests/public_user_animelist_studios.json",
        studios_frame.to_json(orient="records", indent=2),
        content_type="application/json",
    )
    outputs["animelist_licensors_manifest"] = writer.write_text(
        f"{run_prefix}/manifests/public_user_animelist_licensors.json",
        licensors_frame.to_json(orient="records", indent=2),
        content_type="application/json",
    )
    outputs["animelist_demographics_manifest"] = writer.write_text(
        f"{run_prefix}/manifests/public_user_animelist_demographics.json",
        demographics_frame.to_json(orient="records", indent=2),
        content_type="application/json",
    )
    outputs["review_pages_manifest"] = writer.write_text(
        f"{run_prefix}/manifests/public_review_pages.json",
        review_page_frame.to_json(orient="records", indent=2),
        content_type="application/json",
    )
    outputs["reviews_manifest"] = writer.write_text(
        f"{run_prefix}/manifests/public_reviews.json",
        review_frame.to_json(orient="records", indent=2),
        content_type="application/json",
    )

    image_manifest = _build_public_image_manifest(entries_frame, review_frame)
    outputs["image_manifest"] = writer.write_text(
        f"{run_prefix}/manifests/public_user_image_manifest.json",
        pd.DataFrame(image_manifest).to_json(orient="records", indent=2),
        content_type="application/json",
    )

    if download_images and image_manifest and config.storage_backend == "gcs":
        landed = download_images_to_gcs(config=config, manifest_records=image_manifest, run_prefix=run_prefix)
        outputs["image_asset_manifest"] = writer.write_text(
            f"{run_prefix}/manifests/public_user_image_assets_landed.json",
            pd.DataFrame(landed).to_json(orient="records", indent=2),
            content_type="application/json",
        )

    return outputs
