# Data Layers

Planned layer intent:

- `bronze`: raw landed source extracts
- `silver`: cleaned, standardized, and relationalized source data
- `gold`: team-facing marts and feature tables

For local validation today:

- `data/bronze` behaves like the local bronze equivalent using object-store style paths
- `silver` and `gold` are still the intended modeled layers, but are not the primary output of the raw-ingestion scripts

Image handling pattern:

- store image metadata as raw manifests in bronze
- store image binaries in object storage under a separate image asset prefix
- reference landed image URIs from downstream modeled tables rather than embedding binaries in the warehouse
