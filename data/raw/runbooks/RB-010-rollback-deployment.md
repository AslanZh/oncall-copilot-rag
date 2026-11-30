---
id: RB-010
title: Roll back a bad deployment with Argo CD
doc_type: runbook
services: [argocd, kubernetes, checkout-api, payments-gateway, catalog-search, notification-service, auth-service]
severity: null
tags: [deployment, rollback, argocd, gitops, release]
owner_team: Platform Infrastructure
last_updated: 2026-07-07
---
# RB-010: Roll back a bad deployment with Argo CD

ShopWave deploys with GitOps: Argo CD syncs each application from the `deploy-config` repository. Rolling back is always the first mitigation when errors start right after a deploy. **Roll back first, debug later.**

## Fast rollback (during an incident)

1. Find the previous healthy revision:
   ```
   argocd app history <app-name>
   ```
   App names follow `<service>-prod`, e.g. `checkout-api-prod`.
2. Disable auto-sync so Argo CD does not immediately re-apply the bad version:
   ```
   argocd app set <app-name> --sync-policy none
   ```
3. Roll back to the previous revision ID:
   ```
   argocd app rollback <app-name> <history-id>
   ```
4. Watch the rollout: `kubectl -n <ns> rollout status deploy/<service>`. Typical time: 2–4 minutes for 12 replicas.
5. Announce in `#inc-war-room` and `#deployments`.

## After the incident

- Revert the offending commit in `deploy-config` (or the image tag bump) via a normal PR.
- Re-enable auto-sync: `argocd app set <app-name> --sync-policy automated --self-heal`.
- Leaving auto-sync disabled for more than 24 hours triggers the `ArgoAutoSyncDisabled` reminder alert.

## Database migrations

Rollback is **not safe** if the bad release ran a non-backward-compatible schema migration. ShopWave's migration policy requires expand/contract migrations, so the previous release should work with the new schema. If in doubt, ask the owning team before rolling back across a migration.

## Feature flags instead of rollback

If the bad behaviour is behind a LaunchDarkly flag, turning the flag off is faster than a rollback and preferred.
