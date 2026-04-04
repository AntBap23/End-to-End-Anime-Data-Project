# Public MAL Collection

This collector is designed for resumable large-scale public ingestion.

Current capabilities:

- discover usernames from public review pages
- discover usernames from public forum pages
- persist crawl state in SQLite
- fetch paginated public user anime lists through `load.json`
- harvest multi-page public review listings
- land raw HTML and JSON artifacts into bronze-style object paths

Current stable join keys:

- `anime_id` for joining public user/review data to official anime metadata
- `username` for joining public user lists and public reviews

Large-scale collection notes:

- runs should be batched and resumable
- the collector should be allowed to skip blocked users and continue
- dedupe is handled by state and natural keys like `username`, `anime_id`, and `review_id`
- deeper scale still depends on expanding discovery sources and pagination breadth over time
