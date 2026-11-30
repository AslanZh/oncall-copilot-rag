---
id: POL-POSTMORTEM
title: Postmortem process
doc_type: policy
services: [all]
severity: null
tags: [postmortem, blameless, action-items, review, incident-management]
owner_team: SRE
last_updated: 2025-09-03
---
# Postmortem process

## When a postmortem is required

- Every **SEV1** and **SEV2** incident.
- Any SEV3 with a near miss that could have become SEV1, or with data inconsistency.
- Any incident that consumed more than 50% of a service's monthly error budget.

## Timeline

- Draft within **5 business days** after the incident is resolved, written by the IC or a delegate from the owning team.
- Review in the weekly **Reliability Review** meeting (Thursdays 15:00 CET), where the SRE team and the owning team's engineering manager attend.
- Published in the postmortem archive with id `PM-YYYY-MM` within 10 business days.

## Principles

- **Blameless:** describe what happened and why the system allowed it, not who made a mistake. Names appear only for roles (IC, Comms Lead).
- Focus on detection, mitigation and prevention gaps.
- Customer impact must be quantified (duration, affected users or orders, revenue estimate).

## Required sections

Summary, impact, timeline with timezone, root causes (can be several), what went well, what went wrong, action items.

## Action items

- Each action item has exactly one owning team and a ticket in Jira project `REL`.
- Action items from SEV1 postmortems are due within **30 days**; SEV2 within 60 days.
- Overdue SEV1 action items are reviewed monthly by the VP Engineering.
- If an action item changes a procedure, the related runbook must be updated and linked in the postmortem.
