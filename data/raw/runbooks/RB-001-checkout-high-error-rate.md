---
id: RB-001
title: checkout-api high 5xx error rate
doc_type: runbook
services: [checkout-api, payments-gateway, inventory-service, orders-db]
severity: SEV2
tags: [alert, CheckoutHighErrorRate, 5xx, triage, degraded-mode]
owner_team: Checkout
last_updated: 2026-09-20
---
# RB-001: checkout-api high 5xx error rate

**Alert:** `CheckoutHighErrorRate`. SEV2 when the 5-minute 5xx ratio is above 2%, SEV1 above 10% or when the order rate drops more than 50% versus the same time last week.

## Symptoms

- Customers see "Something went wrong, your card was not charged" on the payment page.
- Grafana "Checkout / Golden Signals": error ratio panel red, orders/min dropping.

## Triage: find which dependency is failing (first 5 minutes)

1. Open Grafana "Checkout / Golden Signals" and look at the **"Errors by code"** panel. The error code tells you the failing dependency:
   - `PAYMENT_UNAVAILABLE` → payments-gateway. Go to RB-002.
   - `OUT_OF_STOCK_UNKNOWN` → inventory-service. Page `#team-fulfillment` (schedule `fulfillment-primary`).
   - `DB_UNAVAILABLE` or `pq: sorry, too many clients already` / `no more connections allowed` → orders-db / PgBouncer. Go to RB-003.
   - `UNAUTHENTICATED` spike → auth-service tokens. Go to RB-007.
2. If errors started right after a deploy (check the annotation on the dashboard or `argocd app history checkout-api`), **roll back first, investigate later**. See RB-010.
3. Check pod health: `kubectl -n checkout get pods -l app=checkout-api`. Restarts or `OOMKilled` → RB-008.

## Mitigation

- Bad deploy: roll back with Argo CD (RB-010).
- A single unhealthy dependency you cannot fix quickly: page the owning team and declare an incident in `#inc-war-room` if not already done.
- **Degraded mode** (last resort, inventory-service down only): the Incident Commander can enable the flag `checkout.degraded-mode`, which accepts orders without stock reservation. Expect overselling; Fulfillment must be informed. Never enable it for payment or database problems; it does not help there.

## Verification

- 5xx ratio back below 0.5% for 10 minutes.
- Orders/min within 15% of the same time last week.

## Escalation

- No clear cause after 15 minutes at SEV2: escalate to SEV1 and page the Checkout tech lead via the `checkout-secondary` schedule.
