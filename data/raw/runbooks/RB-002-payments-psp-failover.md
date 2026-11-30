---
id: RB-002
title: Fail over card payments from Stripe to Adyen
doc_type: runbook
services: [payments-gateway, checkout-api]
severity: SEV1
tags: [psp, stripe, adyen, failover, launchdarkly, PaymentsPSPErrorRate]
owner_team: Payments
last_updated: 2026-05-11
---
# RB-002: Fail over card payments from Stripe to Adyen

Use this runbook when Stripe (primary card PSP) is degraded and `PaymentsPSPErrorRate` is firing.

## When to fail over

Fail over when **all** of the following are true:

1. Grafana "Payments / PSP Health" shows Stripe technical errors (timeouts, HTTP 5xx) above 5% for at least 3 minutes.
2. Adyen error rate on the same dashboard is normal (below 1%).
3. The problem is not a spike in **declines** (`do_not_honor`, `insufficient_funds`). Declines are not a PSP outage; do not fail over for them.

Checking status.stripe.com is useful but do not wait for Stripe to confirm an incident; in PM-2025-04 their status page lagged by 25 minutes.

## Failover procedure

1. Announce in `#inc-war-room`: "Failing over card payments to Adyen per RB-002".
2. In LaunchDarkly, project `payments`, environment `production`:
   - set `psp.failover.percentage` to **100**,
   - then set `psp.failover.enabled` to **true**.
   The order matters: since PM-2025-04, the percentage defaults to 0, and enabling the flag with 0% routes nothing.
3. Within 1–2 minutes the "Adyen auth volume" panel should rise and Stripe volume drop to near zero.
4. Inform `#finance-ops` if the failover lasts longer than 30 minutes (split settlement reports).

## Partial failover

If Stripe is only partially degraded, you can route a share of traffic, e.g. `psp.failover.percentage = 50`. Use this to test Adyen capacity before a full failover during peak traffic.

## Failback

1. Wait until Stripe errors have been normal for **at least 30 minutes** and Stripe reports the incident resolved.
2. Reduce `psp.failover.percentage` in steps: 100 → 50 → 10 → 0, waiting 5 minutes between steps and watching the Stripe error rate.
3. Set `psp.failover.enabled` to **false**.
4. Note the failover start/end times in the incident document for reconciliation.

## Known limitations

- Saved cards tokenised only at Stripe (about 7% of returning customers) cannot be charged via Adyen; these customers must re-enter card details. Expect a small conversion drop.
- Refunds for payments captured by Stripe must still go to Stripe; payments-gateway handles this automatically using the stored PSP reference.
