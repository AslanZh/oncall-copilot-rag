---
id: RB-004
title: redis-cache memory pressure and high evictions
doc_type: runbook
services: [redis-cache, checkout-api, catalog-search]
severity: SEV3
tags: [redis, memory, evictions, RedisMemoryHigh, RedisEvictionsHigh, big-keys]
owner_team: Platform Data
last_updated: 2026-04-18
---
# RB-004: redis-cache memory pressure and high evictions

**Alerts:** `RedisMemoryHigh` (used memory above 90% of `maxmemory` on any shard) and `RedisEvictionsHigh` (above 500 evictions/s for 5 minutes).

## Why it matters

redis-cache uses `allkeys-lru`, so it never rejects writes; it evicts the least recently used keys instead. Heavy eviction means checkout idempotency keys can disappear early (risk of duplicate orders on client retries) and the catalog fallback cache becomes useless.

## Diagnose

1. Grafana "Platform Data / Redis": find which shard is hot. One hot shard usually means a **big key** or a hot key, all shards hot means general growth.
2. Find big keys on the hot shard (safe in production, uses SCAN):
   ```
   kubectl -n data exec -it redis-cache-<shard>-0 -- redis-cli --bigkeys -i 0.1
   ```
3. Check key counts per prefix with `redis-cli --scan --pattern 'cart:*' | head`. Known prefixes: `idem:` (checkout idempotency, TTL 24h), `cart:` (cart snapshots, TTL 7d), `searchcache:` (catalog fallback, TTL 30m), `denylist:` (auth sessions).
4. Keys without TTL are a bug. Count them with the `ttl-audit` script: `kubectl -n data create job --from=cronjob/redis-ttl-audit redis-ttl-audit-manual`.

## Mitigate

- If a new deploy started writing keys without TTL, roll it back (RB-010) and ask the owning team to delete the keys with a `SCAN` + `UNLINK` script. **Never run `KEYS *` or `FLUSHALL` in production.**
- If `cart:` snapshots dominate, the Checkout team may temporarily reduce cart TTL via config `CART_SNAPSHOT_TTL=72h`.
- For sustained organic growth, Platform Data can add shards (planned change, not during incidents) or raise `maxmemory` up to 12 GB per shard (node limit).

## Verify

Evictions below 50/s and memory below 80% for 30 minutes.
