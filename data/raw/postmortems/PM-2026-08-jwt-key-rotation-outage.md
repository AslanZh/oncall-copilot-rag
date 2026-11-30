---
id: PM-2026-08
title: "Postmortem: logins and checkout failed after JWT signing key rotation"
doc_type: postmortem
services: [auth-service, checkout-api, edge-gateway]
severity: SEV1
tags: [jwt, jwks, key-rotation, 401, cache, configuration]
owner_team: Identity
last_updated: 2026-08-14
---
# Postmortem: JWT signing key rotation outage

- **Date:** 2026-08-04 (first Tuesday of August), 09:00–09:34 UTC
- **Severity:** SEV1
- **Impact:** 61% of authenticated requests failed with HTTP 401 for 34 minutes. Customers were logged out mid-checkout; about 3,800 checkouts failed.

## Summary

A refactoring of the `jwks-rotation` job in July changed the configuration key for the pre-publication window from `PREPUBLISH_HOURS` to `prepublishWindow`. The Helm values still used the old key, so the window silently defaulted to **0 hours**. At 09:00 UTC the new key was published to JWKS and used for signing at the same moment. Services that cached the JWKS for up to 10 minutes rejected all new tokens. edge-gateway had an additional bug: it did not refresh JWKS on unknown `kid`, so it failed until its pods were restarted.

## Timeline (UTC)

- 09:00 Rotation job runs; new key used immediately.
- 09:02 `AuthValidationFailures` fires; SEV2.
- 09:06 Escalated to SEV1 as checkout errors (`UNAUTHENTICATED`) spike.
- 09:10 Most services recover on their own as their JWKS cache expires.
- 09:25 edge-gateway identified as still failing; pods restarted.
- 09:34 401 ratio back to baseline.

## Root causes

1. Configuration key rename without validation; unknown keys were ignored.
2. edge-gateway JWKS client did not refetch on unknown `kid`.

## Action items

| # | Action | Owner | Status |
|---|---|---|---|
| 1 | Rotation job refuses to run with a pre-publication window under 24 h | Identity | Done |
| 2 | Strict config parsing: fail on unknown keys | Identity | Done |
| 3 | edge-gateway refetches JWKS on unknown `kid` (rate limited to once per 30 s) | Platform Infrastructure | Done |
| 4 | RB-007 updated with rotation-specific triage | Identity | Done |
| 5 | Move rotation from 09:00 UTC to 05:00 UTC (lower traffic) | Identity | Planned |
