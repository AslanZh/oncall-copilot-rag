---
id: SVC-IDENTITY-NOTIF
title: auth-service and notification-service overview
doc_type: service
services: [auth-service, notification-service]
severity: null
tags: [architecture, jwt, jwks, email, sendgrid, kafka, ownership]
owner_team: Identity
last_updated: 2026-07-30
---
# auth-service and notification-service

## auth-service

- Owning team: **Identity** (Slack `#team-identity`, PagerDuty schedule `identity-primary`).
- Issues customer access tokens as **JWT signed with RS256**, 15-minute lifetime, refresh tokens 30 days.
- Public keys are published at `https://auth.shopwave.com/.well-known/jwks.json`. Every service validates tokens locally and caches the JWKS for **10 minutes**.
- Signing keys are rotated automatically on the **first Tuesday of every month at 09:00 UTC** by the `jwks-rotation` CronJob. The new key is published to JWKS 24 hours before it is used for signing (pre-publication window).
- Kubernetes namespace `identity`, 6 replicas, Go 1.23.

## notification-service

- Owned by the **Engagement** team (Slack `#team-engagement`, PagerDuty schedule `engagement-primary`), even though it is documented here together with auth-service.
- Sends transactional email (order confirmation, shipping updates, password reset) via **SendGrid**, and push notifications via Firebase.
- Consumes Kafka topic `notifications.email` with consumer group **`notif-email-sender`**, 12 partitions, 6 replicas (2 partitions each).
- Delivery SLO: 99% of order confirmation emails sent within 5 minutes of order creation.
- Deduplication: each message carries `notification_id`; sent ids are stored in Redis for 72 hours to prevent duplicates (added after PM-2025-06).
- SendGrid rate limit for ShopWave's plan: 1,500 emails per second. HTTP 429 from SendGrid triggers exponential backoff in the consumer.
