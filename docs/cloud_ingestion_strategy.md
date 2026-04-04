# Cloud Ingestion Strategy

## Recommended First Deployment Path

- run extraction jobs from Python
- land raw JSON to object storage
- load normalized outputs into a warehouse

## Good First Cloud Targets

- AWS S3 + Snowflake
- AWS S3 + BigQuery if you are comfortable crossing clouds
- GCS + BigQuery if you want the simplest analytics path

## Suggested Landing Pattern

- partition by dataset and ingestion date
- keep one raw file per API page or response chunk
- store request metadata with each landed object

Example layout:

```text
bronze/anime/ingestion_date=YYYY-MM-DD/batch_<timestamp>.json
bronze/users/username=<user>/ingestion_date=YYYY-MM-DD/batch_<timestamp>.json
```
