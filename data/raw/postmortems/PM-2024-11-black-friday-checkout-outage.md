---
id: PM-2024-11
title: "Postmortem: Black Friday 2024 checkout outage (PgBouncer pool exhaustion)"
doc_type: postmortem
services: [checkout-api, orders-db, pgbouncer]
severity: SEV1
tags: [black-friday, peak-traffic, pgbouncer, connections, thundering-herd, capacity]
owner_team: Platform Data
last_updated: 2024-12-06
---
# Postmortem: Black Friday 2024 checkout outage

- **Date:** 2024-11-29, 18:04–18:51 CET (47 minutes)
- **Severity:** SEV1
- **Incident Commander:** Priya Natarajan
- **Impact:** checkout success rate dropped to 31% for 47 minutes at peak traffic. About 11,400 orders were lost or abandoned; estimated revenue impact 2.1 M EUR.

## Summary

The Black Friday evening campaign email went out at 18:00 CET. Checkout traffic rose to 4.5x normal and checkout-api scaled from 12 to 58 pods via HPA. Each pod opened up to 20 connections to PgBouncer, which at the time ran with `default_pool_size = 60` on 2 replicas (120 server connections). Clients queued, request timeouts cascaded, and the error ratio reached 69%.

## Timeline (CET)

- 18:00 Campaign email sent to 3.2 M customers.
- 18:04 `CheckoutHighErrorRate` fires (SEV2), errors `DB_UNAVAILABLE`.
- 18:09 Escalated to SEV1, war room opened in `#inc-war-room`.
- 18:17 On-call restarted PgBouncer, hoping to clear stuck connections. All 58 checkout pods reconnected at once (**thundering herd**), making things worse for 6 minutes.
- 18:31 Root cause identified: pool size too small for peak.
- 18:38 PgBouncer scaled to 3 replicas and `default_pool_size` raised to 120.
- 18:51 Error ratio below 1%, incident mitigated.

## Root cause

PgBouncer pool capacity was sized for normal traffic and was not part of the peak readiness review. HPA scaled the application tier but the connection tier could not follow.

## What went well

- Payments and inventory were unaffected; no customer was charged without an order.

## What went wrong

- No load test covered the database connection tier.
- Restarting PgBouncer under load was attempted without a runbook and amplified the outage.

## Action items

| # | Action | Owner | Status |
|---|---|---|---|
| 1 | Raise PgBouncer to 3 replicas x 120 pool size permanently | Platform Data | Done |
| 2 | Add alert `PgBouncerClientsWaiting` | Platform Data | Done |
| 3 | Write runbook RB-003, including "do not restart PgBouncer under load" | Platform Data | Done |
| 4 | Add connection tier to peak readiness checklist (POL-PEAK-READINESS) | SRE | Done |
| 5 | Cap checkout-api HPA at 60 replicas to bound total DB connections | Checkout | Done |
| 6 | Quarterly load test at 5x normal traffic including database | SRE | Done |
