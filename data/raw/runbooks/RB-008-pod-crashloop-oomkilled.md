---
id: RB-008
title: Pods in CrashLoopBackOff or OOMKilled
doc_type: runbook
services: [kubernetes, checkout-api, payments-gateway, catalog-search, notification-service]
severity: SEV3
tags: [kubernetes, crashloopbackoff, oomkilled, memory-limits, KubePodCrashLooping]
owner_team: Platform Infrastructure
last_updated: 2026-02-10
---
# RB-008: Pods in CrashLoopBackOff or OOMKilled

**Alert:** `KubePodCrashLooping` (a pod restarted more than 3 times in 10 minutes). Applies to any service in clusters `prod-eu-1` and `prod-eu-2`. Owner of this generic runbook: **Platform Infrastructure** (`#team-platform-infra`, schedule `platform-infra-primary`); the owning service team stays responsible for their service.

## Diagnose

1. Identify the reason for the last termination:
   ```
   kubectl -n <ns> get pods -l app=<service>
   kubectl -n <ns> describe pod <pod> | grep -A5 "Last State"
   ```
2. Read the logs of the **previous** container, not the current one:
   ```
   kubectl -n <ns> logs <pod> --previous --tail=200
   ```
3. Typical reasons:
   - `OOMKilled` (exit code 137): memory limit too low or a memory leak.
   - Exit code 1 with config errors (missing env var, secret not mounted): usually a bad deploy or a rotated secret.
   - Failing liveness probe: the app is too slow to start or is blocked on a dependency.

## Mitigate

- **Started after a deploy**: roll back (RB-010).
- **OOMKilled, no recent deploy**: raise the memory limit temporarily by 50% via the service's Helm values in the `deploy-config` repository and sync in Argo CD. Emergency patch is allowed during SEV1/SEV2 only:
  `kubectl -n <ns> set resources deploy/<service> --limits=memory=<new>`; then open a PR in `deploy-config` within 24 hours, because Argo CD will revert the manual change on next sync (self-heal is on).
- **Liveness probe kills a slow-starting app**: check that the service defines a `startupProbe`; if not, temporarily increase `initialDelaySeconds`.
- **Dependency-induced crash** (e.g. app exits when Kafka is unreachable): fix the dependency first; restarting pods won't help.

## Verify

No restarts for 15 minutes, `kubectl top pods` shows memory below 80% of the limit.
