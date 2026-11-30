---
id: RB-007
title: Spike of 401 errors - JWT signature validation failures
doc_type: runbook
services: [auth-service, checkout-api, edge-gateway]
severity: SEV2
tags: [jwt, jwks, key-rotation, 401, unauthenticated, AuthValidationFailures]
owner_team: Identity
last_updated: 2026-08-25
---
# RB-007: Spike of 401 errors (JWT signature validation failures)

**Alert:** `AuthValidationFailures` — more than 1% of authenticated requests across services rejected with `invalid signature` or `kid not found` for 5 minutes.

## Most likely cause: signing key rotation

Keys rotate on the **first Tuesday of every month at 09:00 UTC**. If a service cached an old JWKS or never received the new key, tokens signed with the new `kid` fail validation. Check the time first: a spike shortly after 09:00 UTC on a first Tuesday is almost certainly rotation-related.

## Diagnose

1. Grafana "Identity / Token Validation": which services report failures? If **only one service** fails, that service has a stale JWKS cache. If **all** services fail, the problem is in auth-service itself.
2. Compare the `kid` in a failing token (decode the header, never paste customer tokens into external websites) with the keys in `https://auth.shopwave.com/.well-known/jwks.json`.
3. Check the rotation job: `kubectl -n identity get jobs -l app=jwks-rotation --sort-by=.metadata.creationTimestamp`.

## Mitigate

- **One service with stale cache**: restart that service's pods to force a JWKS refresh, e.g. `kubectl -n checkout rollout restart deploy/checkout-api`. Services should refresh on unknown `kid` automatically; if this one did not, file a bug with its owners.
- **New key missing from JWKS** (rotation job failed half-way): roll back signing to the previous key:
  `kubectl -n identity create job --from=cronjob/jwks-rotation jwks-rollback -- --rollback`
  Customers holding tokens signed with the broken key must log in again; access tokens expire within 15 minutes anyway.
- Do **not** delete old keys from JWKS during an incident; tokens signed with them would fail too.

## Verify

401 ratio back to baseline (below 0.2%) on all services for 15 minutes.

## Related

PM-2026-08 describes the August 2026 outage caused by a pre-publication window that was accidentally set to 0 hours.
