---
id: SVC-CHECKOUT
title: checkout-api service overview
doc_type: service
services: [checkout-api]
severity: null
tags: [architecture, slo, dependencies, ownership]
owner_team: Checkout
last_updated: 2026-09-14
---
# checkout-api service overview

checkout-api turns a shopping cart into a paid order. It is the single most revenue-critical service at ShopWave: every minute of full checkout downtime costs roughly 18,000 EUR in lost GMV at average traffic and about 95,000 EUR at Black Friday peak.

## Ownership and contacts

- Owning team: **Checkout** (Slack `#team-checkout`, PagerDuty service `checkout-api-prod`).
- Engineering manager: Lena Brandt. Tech lead: Omar Haddad.
- Business hours escalation: `#team-checkout`. Out of hours: page the `checkout-primary` PagerDuty schedule; the secondary is `checkout-secondary`.

## Architecture

- Language/runtime: Go 1.23, stateless HTTP service behind the `edge-gateway` (Envoy).
- Runs in Kubernetes cluster `prod-eu-1`, namespace `checkout`, Deployment `checkout-api`, 12 replicas baseline, HPA up to 60 replicas on CPU 65%.
- Each pod opens at most 20 database connections through PgBouncer (`orders-pgbouncer:6432`).
- Idempotency: every `POST /v2/orders` call requires an `Idempotency-Key` header; keys are stored in Redis (`redis-cache`) for 24 hours.

## Dependencies

| Dependency | Purpose | Failure behaviour |
|---|---|---|
| payments-gateway | authorise and capture card payments | checkout fails with `PAYMENT_UNAVAILABLE` (HTTP 503) |
| inventory-service | reserve stock for 15 minutes | checkout fails with `OUT_OF_STOCK_UNKNOWN` (HTTP 503) |
| orders-db (PostgreSQL via PgBouncer) | persist orders | checkout fails with HTTP 500 |
| redis-cache | idempotency keys, cart snapshots | degraded: idempotency falls back to DB, p99 latency +200 ms |
| auth-service | validate customer JWT | requests rejected with HTTP 401 |

## SLOs

- Availability SLO: **99.95%** of `POST /v2/orders` requests succeed (non-5xx) over 28 days. Error budget: about 20 minutes per 28 days.
- Latency SLO: p99 below **800 ms**, p50 below 180 ms.
- Alert `CheckoutHighErrorRate` fires when the 5-minute 5xx ratio exceeds 2% (SEV2) or 10% (SEV1).

## Dashboards and logs

- Grafana: "Checkout / Golden Signals" (`grafana.shopwave.internal/d/checkout-golden`).
- Logs: Kibana index `logs-checkout-*`, filter `kubernetes.namespace:checkout`.
- Traces: Tempo, service name `checkout-api`.

## Feature flags

- `checkout.async-confirmation-email` — sends confirmation emails via Kafka instead of synchronously (default on).
- `checkout.degraded-mode` — skips inventory reservation and accepts orders optimistically; may oversell. Only an Incident Commander may enable it, see RB-001.
