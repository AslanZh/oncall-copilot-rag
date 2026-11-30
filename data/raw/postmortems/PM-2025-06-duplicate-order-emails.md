---
id: PM-2025-06
title: "Postmortem: customers received duplicate order confirmation emails"
doc_type: postmortem
services: [notification-service, kafka]
severity: SEV3
tags: [kafka, rebalance, duplicates, at-least-once, idempotency, emails]
owner_team: Engagement
last_updated: 2025-06-27
---
# Postmortem: duplicate order confirmation emails

- **Date:** 2025-06-18, 10:30–11:45 CEST
- **Severity:** SEV3
- **Impact:** about 64,000 customers received between 2 and 9 copies of their order confirmation email. No financial impact; 1,900 support contacts; SendGrid sender reputation score dropped temporarily.

## Summary

A deploy of notification-service added PDF invoice rendering into the email handler, which made processing of some batches take longer than `max.poll.interval.ms` (300 s). Consumers were kicked out of the group, triggering continuous **rebalances**. Each rebalance re-delivered the uncommitted batch (Kafka at-least-once delivery) and emails were sent again.

## Timeline (CEST)

- 10:12 Deploy of notification-service v3.18.0.
- 10:30 First duplicate complaints; `NotificationLagHigh` fires at 10:41.
- 10:55 Rebalance storm identified in consumer group `notif-email-sender`.
- 11:20 Rollback to v3.17.2 via Argo CD (RB-010).
- 11:45 Lag drained, no further duplicates.

## Root causes

1. Slow, synchronous work (PDF rendering) inside the poll loop with `MAX_POLL_RECORDS = 500`.
2. No idempotency: the consumer had no record of which notifications were already sent.

## Action items

| # | Action | Owner | Status |
|---|---|---|---|
| 1 | Deduplicate by `notification_id` stored in Redis for 72 h | Engagement | Done |
| 2 | Move PDF rendering to a separate async worker | Engagement | Done |
| 3 | Lower `MAX_POLL_RECORDS` guidance to 100 in RB-005 | Engagement | Done |
| 4 | Alert on rebalance rate above 3 per 10 minutes | Platform Data | Done |
