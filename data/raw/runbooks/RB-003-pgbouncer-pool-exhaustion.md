---
id: RB-003
title: orders-db connection pool exhaustion (PgBouncer)
doc_type: runbook
services: [orders-db, pgbouncer, checkout-api]
severity: SEV1
tags: [postgresql, pgbouncer, connections, too-many-clients, PgBouncerClientsWaiting]
owner_team: Platform Data
last_updated: 2026-10-05
---
# RB-003: orders-db connection pool exhaustion (PgBouncer)

**Alert:** `PgBouncerClientsWaiting` (client waiting connections above 50 for 2 minutes) or checkout errors `DB_UNAVAILABLE`, `no more connections allowed`, `pq: sorry, too many clients already`.

## Diagnose

1. Grafana "Platform Data / PgBouncer": check `cl_waiting` (clients waiting) and `sv_active` per pool. If `sv_active` equals `default_pool_size` (120 per replica) and `cl_waiting` grows, the pool is exhausted.
2. Connect to the PgBouncer admin console and confirm:
   ```
   kubectl -n data exec -it deploy/orders-pgbouncer -- psql -p 6432 -U pgbouncer pgbouncer -c "SHOW POOLS;"
   ```
3. Find what holds server connections. Long transactions are the usual cause:
   ```
   SELECT pid, usename, application_name, state, now() - xact_start AS xact_age, left(query, 80)
   FROM pg_stat_activity WHERE state <> 'idle' ORDER BY xact_age DESC LIMIT 20;
   ```
   Transactions older than 30 seconds in `idle in transaction` state are almost always a bug or a stuck batch job.

## Mitigate

1. **Kill long-running offenders** (not replication or backup processes):
   ```
   SELECT pg_terminate_backend(pid) FROM pg_stat_activity
   WHERE state = 'idle in transaction' AND now() - xact_start > interval '60 seconds';
   ```
2. If a batch job (e.g. `orders-export`, `loyalty-recalc`) is the cause, suspend its CronJob: `kubectl -n <ns> patch cronjob <name> -p '{"spec":{"suspend":true}}'`.
3. If the load is legitimate (peak traffic), scale PgBouncer horizontally: `kubectl -n data scale deploy/orders-pgbouncer --replicas=5`. Each extra replica adds 120 server connections; **stay below the PostgreSQL `max_connections` of 500** including 20 reserved for admin and replication, so the maximum is 4 replicas at pool size 120, or reduce `default_pool_size` to 90 before going to 5 replicas.
4. Do **not** restart PgBouncer during peak traffic unless it is hung: all client connections drop and checkout pods reconnect at once, which caused a thundering herd in PM-2024-11.

## Verify

- `cl_waiting` back to 0, checkout `DB_UNAVAILABLE` errors gone for 10 minutes.

## Escalation

Page `platform-data-primary`. If Patroni leader health is in doubt, also page the database on-call DBA via `platform-data-secondary`.
