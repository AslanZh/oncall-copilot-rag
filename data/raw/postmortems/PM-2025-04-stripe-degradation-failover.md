---
id: PM-2025-04
title: "Postmortem: Stripe degradation and a failover that routed nothing"
doc_type: postmortem
services: [payments-gateway, checkout-api]
severity: SEV1
tags: [stripe, adyen, psp, failover, feature-flags, launchdarkly]
owner_team: Payments
last_updated: 2025-04-30
---
# Postmortem: Stripe degradation and a failover that routed nothing

- **Date:** 2025-04-22, 14:10–15:02 CEST (52 minutes)
- **Severity:** SEV1
- **Incident Commander:** Lena Brandt
- **Impact:** about 42% of card payments failed with `PAYMENT_UNAVAILABLE` for 52 minutes. iDEAL and Klarna (routed via Adyen) were unaffected.

## Summary

Stripe had a partial API degradation in the EU region (timeouts on about 45% of authorisation calls). On-call enabled `psp.failover.enabled` at 14:21, but `psp.failover.percentage` was still at its old default of **0**, so no traffic moved. Nobody noticed for 26 minutes because the dashboards showed the flag as "on".

## Timeline (CEST)

- 14:10 `PaymentsPSPErrorRate` fires.
- 14:14 status.stripe.com shows "All systems operational" (it was updated only at 14:35).
- 14:21 `psp.failover.enabled` set to true; error rate unchanged.
- 14:47 Engineer notices the Adyen auth volume panel is flat; `psp.failover.percentage` set to 100.
- 14:49 Card errors drop below 1%.
- 15:02 Stripe recovers; failback done gradually over 40 minutes.

## Root causes

1. The two-flag design is unintuitive: "enabled" without a percentage does nothing.
2. The runbook at that time only mentioned `psp.failover.enabled`.
3. Waiting for the Stripe status page delayed the decision.

## Action items

| # | Action | Owner | Status |
|---|---|---|---|
| 1 | Update RB-002: set percentage first, then enabled; do not wait for Stripe status page | Payments | Done |
| 2 | Add "Adyen auth volume" panel next to the flag state on the PSP Health dashboard | Payments | Done |
| 3 | Merge the two flags into one percentage flag | Payments | Planned for 2027-Q1 |
| 4 | Monthly failover drill at 10% traffic | Payments | Done |
