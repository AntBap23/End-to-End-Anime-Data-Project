# GCP Storage Strategy

Recommended pattern:

- `GCS`: bronze raw landing for JSON, HTML, manifests, and image assets
- `BigQuery`: silver and gold modeled analytics tables
- `Firestore` or `Bigtable`: optional document or key-value serving layer for crawl state, entity caches, and app-serving workloads

Suggested usage:

- keep raw source payloads and raw public crawl artifacts in GCS
- keep modeled joins and DS feature tables in BigQuery
- use Firestore only if you need document retrieval by username, review, or crawl job state

Join strategy:

- `official anime`: join on `anime_id`
- `public users`: join on `username`
- `public reviews`: join on both `username` and `anime_id`
