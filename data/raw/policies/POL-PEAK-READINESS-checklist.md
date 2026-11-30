---
id: POL-PEAK-READINESS
title: Peak event readiness checklist
doc_type: policy
services: [checkout-api, payments-gateway, orders-db, pgbouncer, redis-cache, kafka, catalog-search]
severity: null
tags: [peak-traffic, black-friday, capacity, load-testing, readiness]
owner_team: SRE
last_updated: 2026-10-28
---
# Peak event readiness checklist

Applies to Black Friday / Cyber Week, the spring sale and any marketing campaign expected to exceed **3x normal traffic**. The checklist must be completed and signed off by each owning team **10 business days** before the event. Introduced after PM-2024-11.

## Capacity

- [ ] checkout-api HPA max replicas (60) multiplied by 20 connections per pod fits through PgBouncer queueing; PgBouncer server connections (replicas x `default_pool_size`) stay below orders-db `max_connections` (500) minus 20 reserved.
- [ ] Kafka partitions for `orders.created` and `notifications.email` allow consumers to scale to the expected throughput.
- [ ] Redis memory below 60% on every shard one week before the event.
- [ ] Elasticsearch disk below 70% on every data node.
- [ ] Stripe and Adyen informed about expected peak volumes (Payments team).

## Load testing

- [ ] Load test at **5x normal traffic** for 30 minutes, including database and payment sandbox, passed within the last 30 days.
- [ ] Partial PSP failover drill (10% to Adyen) executed within the last 30 days (RB-002).

## Operations

- [ ] Change freeze in place (POL-CHANGE).
- [ ] Extended on-call: a second engineer on every critical team's schedule during campaign launches, and an Incident Commander physically or virtually present in `#inc-war-room` at campaign email send time.
- [ ] Marketing shares the exact email send times; large sends are split into batches of at most 500,000 recipients, 10 minutes apart, to avoid a traffic cliff.
- [ ] Runbooks RB-001, RB-002 and RB-003 reviewed by their owners within the last 90 days.

## Black Friday 2026 specifics

- Campaign email batches start **2026-11-27 at 18:00 CET**.
- PgBouncer pre-scaled to 4 replicas with `default_pool_size = 110` from 2026-11-26 to 2026-12-01.
