---
id: POL-SEVERITY
title: Incident severity levels, roles and escalation
doc_type: policy
services: [all]
severity: null
tags: [incident-management, severity, escalation, incident-commander, pagerduty, communication]
owner_team: SRE
last_updated: 2026-01-12
---
# Incident severity levels, roles and escalation

## Severity levels

| Level | Definition | Examples | Response |
|---|---|---|---|
| **SEV1** | Critical customer impact: checkout, payments, login or the website unavailable for a large share of customers, data loss, or security breach | checkout error rate above 10%, website down, payment data exposure | Page Incident Commander **within 5 minutes**, war room immediately, status page update within 15 minutes, updates every 30 minutes |
| **SEV2** | Significant degradation of a critical flow or full outage of a non-critical one | checkout errors 2–10%, search down, emails delayed over 1 hour | Page owning team, IC within 15 minutes, updates every 60 minutes |
| **SEV3** | Minor impact or risk of impact, workaround exists | single-shard Redis pressure, ES cluster yellow | Owning team during business hours; out-of-hours only if it risks becoming SEV2 |
| **SEV4** | No customer impact | internal tooling issues | Ticket, no page |

When in doubt, **declare the higher severity**; downgrading later is cheap.

## Roles

- **Incident Commander (IC):** coordinates, makes decisions, does not debug. Paged via PagerDuty schedule `incident-commander`. Only an IC may approve risky mitigations such as `checkout.degraded-mode` or emergency changes during a change freeze.
- **Communications Lead:** updates the status page (status.shopwave.com) and `#incident-updates` for customer support and management. For SEV1, the Comms Lead is paged from schedule `incident-comms`.
- **Subject matter experts:** on-call engineers of affected teams.

## How to declare an incident

1. In Slack, run `/incident declare` and choose severity. This creates a dedicated channel `#inc-<date>-<short-name>` and links it in `#inc-war-room`.
2. For SEV1/SEV2 the bot pages the IC automatically.
3. Start the incident document from the template linked in the channel.

## Escalation rules

- No acknowledgment within 5 minutes of a page → PagerDuty escalates to the secondary schedule, then after 10 more minutes to the team's engineering manager.
- SEV1 lasting more than 60 minutes → the IC informs the VP Engineering (Daniel Okafor) by phone.
- Suspected security incident (data exposure, unauthorized access) → page `security-oncall` immediately and treat as SEV1, regardless of customer impact.
