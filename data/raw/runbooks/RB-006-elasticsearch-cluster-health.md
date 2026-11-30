---
id: RB-006
title: Elasticsearch es-catalog-prod cluster yellow or red
doc_type: runbook
services: [catalog-search, elasticsearch]
severity: SEV2
tags: [elasticsearch, cluster-health, shards, disk-watermark, ESClusterRed, ESClusterYellow]
owner_team: Discovery
last_updated: 2026-06-21
---
# RB-006: Elasticsearch es-catalog-prod yellow or red

**Alerts:** `ESClusterYellow` (SEV3: replicas unassigned, search still works) and `ESClusterRed` (SEV2: at least one primary shard unassigned, some searches fail or return partial results).

## Diagnose

All commands run from the `es-tools` pod: `kubectl -n discovery exec -it deploy/es-tools -- bash`.

1. Cluster health and which indices are affected:
   ```
   curl -s es-catalog-prod:9200/_cluster/health?pretty
   curl -s 'es-catalog-prod:9200/_cat/indices?v&health=red'
   ```
2. Why shards are unassigned:
   ```
   curl -s es-catalog-prod:9200/_cluster/allocation/explain?pretty
   ```
3. Disk usage per node — the most common cause:
   ```
   curl -s 'es-catalog-prod:9200/_cat/allocation?v'
   ```
   Elasticsearch stops allocating shards to a node above the **high watermark (90%)** and makes indices read-only above the **flood stage (95%)**.

## Mitigate

- **Disk full**: delete old versioned product indices that no alias points to. Check aliases first: `curl -s 'es-catalog-prod:9200/_cat/aliases?v'`. Never delete the index behind `products-live` or `products-write`. Keep the previous version (N-1) for rollback; anything older can go.
- After freeing disk, remove the read-only block if flood stage was hit:
  ```
  curl -XPUT es-catalog-prod:9200/products-*/_settings -H 'Content-Type: application/json' -d '{"index.blocks.read_only_allow_delete": null}'
  ```
- **Node lost** (node count below 9 in health output): the node auto-replaces via the StatefulSet; replicas recover on their own. Do not manually reroute unless allocation explain says `max_retry` was reached, then run `POST _cluster/reroute?retry_failed=true`.
- **Red index that cannot recover**: switch alias `products-live` to the previous version index (the alias swap command is in PM-2026-03, section "Mitigation") and start `catalog-full-reindex`.

## Verify

Cluster `green`, `CatalogIndexLagHigh` not firing, search p95 below 250 ms.
