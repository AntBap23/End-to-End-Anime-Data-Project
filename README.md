# End-to-End Anime Data Platform

A Python data engineering project that separates **official MyAnimeList metadata ingestion** from **public user and review collection**. It develops a layered data path from source extraction to raw landing, normalized entities, and analytical marts.

## Engineering highlights

- Separate source adapters keep API and public-page collection concerns explicit.
- SQLite-backed crawl state supports resume, deduplication, and failure tracking.
- Bronze/silver/gold conventions define the path from raw extracts to analytical products.
- SQL and dbt assets describe marketing and data-science consumers.
- Local storage is the current validation path; cloud deployment remains an integration step.

Start with [architecture](docs/architecture.md), [ingestion scripts](scripts/), and [the source package](src/anime_data_platform/). Some silver/gold, orchestration, and infrastructure work remains planned; the repository should not be read as evidence of an operating cloud deployment.

## Project Goals

- ingest anime metadata from the official MyAnimeList API
- crawl public MyAnimeList user-facing pages for user-domain data
- crawl public MyAnimeList review pages for user-generated review data
- land raw extracts in a bronze layer
- standardize data into silver models
- prepare gold datasets for analytics and downstream consumption
- create analytics-ready datasets for teams like marketing, product, BI, and data science
- support future machine learning feature development and dashboarding use cases
- keep the project ready for cloud storage, orchestration, and infrastructure-as-code

## Cloud Architecture Direction

The documented cloud direction is:

- object storage: GCS
- warehouse: BigQuery
- orchestration: Prefect or Airflow later
- transforms: SQL plus lightweight Python
- secrets: environment variables locally, secret manager in cloud

For now, local validation lands raw artifacts into `data/bronze/` using the same path conventions we will later use in GCS.

## Repository Layout

```text
.
├── configs/
│   ├── base.yml
│   ├── environments/
│   │   └── dev.yml
│   └── sources/
│       └── myanimelist.yml
├── data/
│   ├── bronze/
│   │   ├── anime/
│   │   └── users/
│   ├── silver/
│   ├── gold/
│   └── external/
├── docs/
│   ├── architecture.md
│   ├── cloud_ingestion_strategy.md
│   └── roadmap.md
├── infrastructure/
│   └── terraform/
│       ├── envs/
│       └── modules/
├── local/                      # Local scratch space and private notes only
├── notebooks/
├── scripts/
│   ├── run_local_mal_pipeline.py
│   └── run_local_public_mal_user_crawl.py
│   └── run_public_mal_batch_collector.py
├── sql/
│   ├── ddl/
│   └── queries/
├── src/anime_data_platform/
│   ├── models/
│   ├── orchestration/
│   ├── pipelines/
│   │   └── ingestion/
│   ├── sources/
│   │   ├── myanimelist/
│   │   └── public_mal/
│   ├── storage/
│   ├── transforms/
│   └── utils/
├── tests/
│   └── unit/
├── .env.example
├── Makefile
└── pyproject.toml
```

## Current Focus

This repo currently provides:

- a layered ingestion and analytics folder layout
- a runnable official MAL anime metadata extraction path across multiple ranking slices
- a separate public-user crawl scaffold for MAL user pages
- raw public review ingestion from MAL review listings
- resumable batch collection scaffolding for larger-scale public crawling
- bronze-style raw object landing patterns for local and future GCS ingestion
- MAL-specific flattening logic for broad anime metadata
- storage abstractions for local testing and future cloud landing

## Ingestion Tracks

### Official MAL Anime Metadata

Current official anime metadata coverage includes:

- titles and alternative titles
- synopsis and background
- score, rank, popularity, and member counts
- episode counts, duration, source, rating, and airing status
- media type such as tv, movie, ova, ona, and special
- genres, studios, pictures, related anime, and recommendations
- list status counts such as watching, completed, dropped, and plan to watch

### Public MAL User Crawl

The public crawler is a separate track intended for:

- public user profile pages
- public user anime list pages
- public anime review pages
- later expansion into richer user-level parsing

This path should be treated carefully because public page structure and access patterns can change over time.

Current collector capabilities:

- public username discovery from review pages and forum pages
- paginated user list ingestion through public `load.json` endpoints
- multi-page review harvesting
- SQLite-backed crawl state for resume, dedupe, and failure tracking

## Planned Core Entities

- anime
- anime_genres
- anime_studios
- anime_pictures
- anime_related
- anime_recommendations
- public_user_profiles
- public_user_animelists
- public_reviews

## Planned Downstream Products

- `gold.marketing_anime_catalog` for content mix, score bands, and promotional analysis
- `gold.ds_anime_features` for model training and feature exploration
- future user-level feature tables for data science once the public crawl model is expanded
- future review-aware feature tables using `username + anime_id`

## Near-Term Build Plan

1. Expand the official MAL anime pull with deeper pagination and broader coverage.
2. Flesh out the public MAL crawler into richer user-profile, user-list, and review extraction.
3. Switch the raw landing backend from local bronze paths to GCS object storage.
4. Load normalized silver and gold outputs into the warehouse.
5. Add orchestration and deployment paths.

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python scripts/run_local_mal_pipeline.py --limit 100
python scripts/run_local_public_mal_user_crawl.py some_username --review-pages 2
python scripts/run_public_mal_batch_collector.py --max-users 100 --max-offsets-per-user 5 --review-pages 5
make test
```

## Notes

- Official MAL API usage is reserved for anime metadata in this project.
- Public user crawling is intentionally separated from the official API track.
- Raw image assets should live in object storage, with image manifests stored alongside the raw ingestion metadata.
- Local bronze-style paths in `data/bronze/` are the pre-GCS landing pattern.
- Public user joins currently rely on `username`.
- Public reviews join to anime metadata via `anime_id` and to public users via `username`.
