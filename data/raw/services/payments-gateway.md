---
id: SVC-PAYMENTS
title: payments-gateway service overview
doc_type: service
services: [payments-gateway]
severity: null
tags: [architecture, psp, stripe, adyen, pci, ownership]
owner_team: Payments
last_updated: 2026-08-02
---
# payments-gateway service overview

payments-gateway is ShopWave's abstraction over external payment service providers (PSPs). It authorises, captures and refunds payments and hides PSP-specific APIs from checkout-api.

## Ownership and contacts

- Owning team: **Payments** (Slack `#team-payments`, PagerDuty schedule `payments-primary`).
- The service is in **PCI DSS scope**. Only members of the `pci-operators` group may exec into pods or read raw request logs.

## Architecture

- Java 21 / Spring Boot 3, Kubernetes namespace `payments` (cluster `prod-eu-1`), 8 replicas.
- PSPs: **Stripe** is primary for cards. **Adyen** is the fallback for cards and the primary for iDEAL and Klarna.
- Routing is controlled at runtime by feature flags in LaunchDarkly, project `payments`:
  - `psp.failover.enabled` — when `true`, card traffic is routed to Adyen.
  - `psp.failover.percentage` — percentage of card traffic sent to Adyen when failover is enabled (0–100).
- Circuit breaker (Resilience4j) per PSP opens after 50% failures over 20 calls, half-open after 30 s.

## SLOs and alerts

- Authorisation success SLO: 99.9% of attempts reach a definitive PSP answer (approved or declined).
- Alert `PaymentsPSPErrorRate` fires when PSP technical errors (timeouts, 5xx) exceed 5% for 3 minutes.
- Note: card **declines** are business outcomes, not errors. A spike in declines with error code `do_not_honor` is usually a fraud-rule or issuer problem, not an outage.

## Dashboards

- Grafana "Payments / PSP Health" shows auth rate, latency and error codes per PSP.
- Stripe status page: status.stripe.com. Adyen status page: status.adyen.com.

## Settlement and reconciliation

Payments captured during a failover window are reconciled by the nightly `psp-reconciliation` CronJob at 02:30 UTC. Finance must be notified in `#finance-ops` about every failover longer than 30 minutes so they can expect split settlement reports.
