---
id: SVC-DATASTORES
title: Shared data stores - orders-db, PgBouncer, redis-cache, Kafka
doc_type: service
services: [orders-db, pgbouncer, redis-cache, kafka]
severity: null
tags: [postgresql, patroni, pgbouncer, redis, kafka, capacity, ownership]
owner_team: Platform Data
last_updated: 2026-10-05
---
# Shared data stores

The **Platform Data** team (Slack `#team-platform-data`, PagerDuty schedule `platform-data-primary`) owns the shared stateful infrastructure below. Product teams own their schemas and topics; Platform Data owns availability, capacity and upgrades.

## orders-db (PostgreSQL)

- PostgreSQL 15 managed by **Patroni**, 3 nodes: `orders-db-0` (usually leader), `orders-db-1`, `orders-db-2`. Synchronous replication to one replica.
- `max_connections = 500` on the server. Applications must never connect directly; they go through PgBouncer.
- Failover is automatic via Patroni (typically 15–30 s). Manual switchover: `patronictl -c /etc/patroni.yml switchover --leader orders-db-0 --candidate orders-db-1`.
- Backups: pgBackRest full backup daily at 01:00 UTC, WAL archiving continuous, point-in-time recovery window 14 days.

## PgBouncer

- Deployment `orders-pgbouncer` in namespace `data`, 3 replicas, service `orders-pgbouncer:6432`.
- `pool_mode = transaction`, `default_pool_size = 120` per replica (360 server connections total), `max_client_conn = 4000`.
- Key metric: `pgbouncer_pools_client_waiting_connections`. Anything above 0 for more than 1 minute means clients are queueing.
- Since PM-2024-11 the pool size is reviewed before every peak event (see POL-PEAK-READINESS).

## redis-cache

- Redis 7.2 cluster, 6 shards with 1 replica each, 8 GB per shard, `maxmemory-policy allkeys-lru`.
- Used by: checkout-api (idempotency keys, cart snapshots), catalog-search (fallback cache), auth-service (session denylist).
- Alerts: `RedisMemoryHigh` at 90% of maxmemory, `RedisEvictionsHigh` above 500 evictions/s for 5 minutes.

## Kafka

- Kafka 3.7 cluster `kafka-prod` (KRaft), 5 brokers, default replication factor 3, `min.insync.replicas = 2`.
- Important topics: `orders.created`, `inventory.reservations`, `catalog.product-updates`, `notifications.email`.
- Consumer lag dashboard: Grafana "Kafka / Consumer Lag" (Burrow-based).
