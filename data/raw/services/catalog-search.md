---
id: SVC-SEARCH
title: catalog-search service overview
doc_type: service
services: [catalog-search, elasticsearch]
severity: null
tags: [architecture, elasticsearch, kafka, indexing, ownership]
owner_team: Discovery
last_updated: 2026-06-21
---
# catalog-search service overview

catalog-search powers product search, category listing pages and autocomplete. It reads from the Elasticsearch cluster `es-catalog-prod` and is fed by an indexing pipeline.

## Ownership

- Owning team: **Discovery** (Slack `#team-discovery`, PagerDuty schedule `discovery-primary`).

## Architecture

- `catalog-search` API: Python 3.12 / FastAPI, namespace `discovery`, 10 replicas.
- Elasticsearch 8.15 cluster `es-catalog-prod`: 3 dedicated master nodes, 6 data nodes (r6g.2xlarge), index alias **`products-live`** pointing to a versioned index such as `products-v42`.
- Indexer: `catalog-indexer` consumes Kafka topic `catalog.product-updates` (12 partitions) and writes into the index behind the alias `products-write`.
- Full reindex: Argo Workflow `catalog-full-reindex` builds a new versioned index, validates document count (must be within 0.5% of the product DB count) and then atomically swaps both aliases.

## SLOs

- Search availability 99.9%, p95 latency below 250 ms.
- Index freshness: price and stock changes visible in search within **2 minutes** (alert `CatalogIndexLagHigh` at 10 minutes).

## Degradation modes

- If Elasticsearch is unavailable, the API serves cached category pages from Redis for up to 30 minutes (`search.fallback-cache` flag, on by default). Free-text search returns HTTP 503.
- Prices shown in search are informational. The authoritative price is always recalculated by checkout-api, so stale search prices cannot cause wrong charges, but they do cause customer complaints and cart abandonment.
