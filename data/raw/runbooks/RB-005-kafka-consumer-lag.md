---
id: RB-005
title: Kafka consumer lag on notification-service (delayed emails)
doc_type: runbook
services: [notification-service, kafka]
severity: SEV3
tags: [kafka, consumer-lag, emails, sendgrid, rebalance, NotificationLagHigh]
owner_team: Engagement
last_updated: 2026-03-02
---
# RB-005: Kafka consumer lag on notification-service

**Alert:** `NotificationLagHigh` — consumer group `notif-email-sender` lag on topic `notifications.email` above **20,000 messages** or oldest unconsumed message older than **5 minutes** (the email delivery SLO).

## Customer impact

Order confirmation and password reset emails arrive late. Password reset delays generate support tickets fast; treat lag on password reset traffic as SEV2.

## Diagnose

1. Grafana "Kafka / Consumer Lag", group `notif-email-sender`. Is lag growing on **all partitions** (throughput problem) or **a few partitions** (stuck consumer / poison message)?
2. Check consumer health:
   ```
   kubectl -n engagement get pods -l app=notification-service
   kafka-consumer-groups.sh --bootstrap-server kafka-prod:9092 --describe --group notif-email-sender
   ```
   Partitions without an assigned consumer, or consumers constantly rejoining, indicate a **rebalance storm**.
3. Logs (Kibana `logs-engagement-*`): look for `SendGrid 429` (rate limiting) or `DeserializationException` (poison message).

## Mitigate

- **Throughput problem, SendGrid healthy**: scale up to at most 12 replicas (one per partition; more replicas sit idle): `kubectl -n engagement scale deploy/notification-service --replicas=12`.
- **SendGrid 429s**: do not scale up; it makes rate limiting worse. Lag will drain at about 1,500 emails/s once the spike passes.
- **Rebalance storm**: usually caused by slow processing exceeding `max.poll.interval.ms` (300 s). Reduce `MAX_POLL_RECORDS` from 500 to 100 via the ConfigMap `notification-service-config` and restart the deployment.
- **Poison message**: the consumer sends messages that fail 5 times to the dead letter topic `notifications.email.dlq` automatically. If a partition is stuck anyway, skip the offset only with Engagement team approval:
  `kafka-consumer-groups.sh --bootstrap-server kafka-prod:9092 --group notif-email-sender --reset-offsets --topic notifications.email:<partition> --shift-by 1 --execute` (group must be stopped first).

## Verify

Lag decreasing steadily and oldest message age below 5 minutes. Check that no duplicate emails were sent (dedup store in Redis, see SVC-IDENTITY-NOTIF).
