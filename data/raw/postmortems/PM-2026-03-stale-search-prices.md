---
id: PM-2026-03
title: "Postmortem: search showed stale prices after a full reindex"
doc_type: postmortem
services: [catalog-search, elasticsearch, kafka]
severity: SEV2
tags: [elasticsearch, alias, reindex, stale-data, pricing]
owner_team: Discovery
last_updated: 2026-03-19
---
# Postmortem: stale prices in search after full reindex

- **Date:** 2026-03-10, 09:15 – 2026-03-10 16:40 CET (7 h 25 min)
- **Severity:** SEV2
- **Impact:** search and category pages showed prices up to 7 hours old during the spring sale. Checkout charged correct prices (recalculated server-side), but 12% more carts were abandoned at checkout when the price changed, and 2,300 complaints were received.

## Summary

The `catalog-full-reindex` workflow was run manually to pick up a new mapping. A manual step swapped the **`products-live`** alias to the new index `products-v42` but forgot to move **`products-write`**. The `catalog-indexer` kept writing live price updates into the old index `products-v41`, which no longer served reads.

## Detection gap

`CatalogIndexLagHigh` measures Kafka consumer lag, which stayed at zero because the indexer was consuming normally; it just wrote to the wrong index. A freshness check on the actual served data did not exist.

## Mitigation

Both aliases were moved atomically in one request, then a catch-up replay of the last 8 hours from Kafka was run:

```
POST _aliases
{ "actions": [
  { "remove": { "index": "products-v41", "alias": "products-write" } },
  { "add":    { "index": "products-v42", "alias": "products-write" } }
] }
```

Replay: `kubectl -n discovery create job --from=cronjob/catalog-replay catalog-replay-manual -- --since=8h`.

The same `_aliases` request (swapping `products-live` instead) is the procedure to roll search back to the previous index version.

## Action items

| # | Action | Owner | Status |
|---|---|---|---|
| 1 | Forbid manual alias swaps; only the workflow may swap, and it swaps both aliases in one request | Discovery | Done |
| 2 | Synthetic freshness probe: update a canary product price every minute and alert if search does not reflect it within 5 minutes | Discovery | Done |
| 3 | Show "price updated at checkout" banner to reduce surprise | Checkout | Done |
