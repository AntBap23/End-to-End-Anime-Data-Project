# Architecture

## Guiding Principles

- keep ingestion, storage, transformation, and orchestration concerns separated
- preserve raw payloads before normalizing them
- make local development mirror cloud execution as closely as possible
- design for idempotent batch ingestion

## Logical Flow

1. Extract records from MyAnimeList.
2. Write raw API responses to bronze storage.
3. Normalize raw records into silver-ready tabular structures.
4. Publish curated gold datasets for analytics use cases.

## Planned Layers

- `bronze`: raw JSON payloads with ingestion metadata
- `silver`: cleaned, typed, and deduplicated records
- `gold`: business-facing tables and marts for downstream teams

## Planned Components

- `sources/myanimelist`: API client and source-specific request logic
- `pipelines/ingestion`: extraction jobs for anime and user list data
- `storage`: local or cloud landing abstractions
- `sql/ddl`: warehouse object definitions
- `infrastructure/terraform`: cloud resource definitions

## Downstream Consumers

- `marketing`: campaign planning, genre mix analysis, release timing, catalog coverage
- `data_science`: feature engineering, training datasets, experimentation inputs
- `bi/product`: dashboard datasets and KPI-serving tables
