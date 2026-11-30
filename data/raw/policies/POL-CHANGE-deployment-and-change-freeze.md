---
id: POL-CHANGE
title: Production change policy and change freezes
doc_type: policy
services: [all]
severity: null
tags: [deployment, change-freeze, release, approvals, emergency-change]
owner_team: SRE
last_updated: 2026-10-20
---
# Production change policy and change freezes

## Normal deployment windows

- Production deploys are allowed **Monday to Thursday 09:00–17:00 CET** and **Friday 09:00–13:00 CET**.
- No deploys on weekends or public holidays in Germany and the Netherlands, unless it is an emergency change.
- Every production change goes through a PR in `deploy-config`, reviewed by a second engineer from the owning team, and is announced automatically in `#deployments`.

## Change freezes

| Freeze | 2026 dates | Scope |
|---|---|---|
| Black Friday / Cyber Week | 2026-11-23 00:00 to 2026-12-02 23:59 CET | all customer-facing services and shared data stores |
| Holiday freeze | 2026-12-18 00:00 to 2027-01-04 09:00 CET | all production systems |

During a freeze, only **emergency changes** are allowed.

## Emergency changes

An emergency change fixes or mitigates an ongoing incident or an imminent risk (e.g. a security vulnerability being exploited, a certificate about to expire). Requirements:

1. A declared incident or a security ticket.
2. Approval from the **Incident Commander** on duty (for incidents) or the **Head of SRE** (for risk mitigation outside an incident), recorded in the incident channel.
3. Rollback plan stated before execution.
4. Feature-flag changes and rollbacks to a previously deployed version count as emergency changes during a freeze but need only the IC's approval, not the Head of SRE.

## Database and infrastructure changes

- Schema migrations must follow the expand/contract pattern and must not run during peak hours (18:00–22:00 CET).
- Kubernetes node pool, Kafka and PostgreSQL upgrades require a change request reviewed by Platform Data or Platform Infrastructure at least 5 business days in advance.
