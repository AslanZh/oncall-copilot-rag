---
id: PM-2025-02
title: "Postmortem: expired CDN TLS certificate took www.shopwave.com down"
doc_type: postmortem
services: [cdn-edge, edge-gateway]
severity: SEV1
tags: [tls, certificate, cdn, expiry, monitoring-gap]
owner_team: Platform Infrastructure
last_updated: 2025-02-21
---
# Postmortem: expired CDN TLS certificate

- **Date:** 2025-02-14, 00:00–02:12 CET (2 h 12 min)
- **Severity:** SEV1
- **Incident Commander:** Marco Ruiz
- **Impact:** browsers showed `NET::ERR_CERT_DATE_INVALID` for www.shopwave.com and static.shopwave.com. The mobile apps kept working because they call `api.shopwave.com`, whose certificate is managed by cert-manager. Estimated 38% traffic loss during the window (night time, Valentine's Day campaign starting at 06:00 was not affected).

## Summary

The CDN certificate is a manually managed DigiCert OV certificate valid for one year. Renewal reminder emails went to the mailbox of an engineer who had left the company in 2024. Our monitoring only covered cert-manager certificates inside Kubernetes, so nothing alerted before expiry.

## Timeline (CET)

- 00:00 Certificate expires.
- 00:07 Synthetic check `homepage-availability` fails; alert routed to SEV3 queue because the check type was "content mismatch", not "down".
- 00:41 Customer complaints on social media; support pages the on-call.
- 01:05 Root cause found with `openssl s_client`.
- 01:20–01:55 Break-glass access to DigiCert portal obtained, certificate reissued.
- 02:12 New certificate active on the CDN; traffic recovered.

## Root cause

Manual certificate outside of automated management, with ownership tied to a single person and no expiry monitoring.

## Action items

| # | Action | Owner | Status |
|---|---|---|---|
| 1 | Synthetic check `cdn-cert-expiry` alerting at 30 and 14 days | Platform Infrastructure | Done |
| 2 | DigiCert notifications to the team mailbox `platform-infra@shopwave.com` | Platform Infrastructure | Done |
| 3 | Break-glass DigiCert credentials stored in Vault `secret/platform/digicert` | Security | Done |
| 4 | TLS errors on synthetic checks always route as SEV1 | SRE | Done |
| 5 | Evaluate moving the CDN certificate to an automated ACME flow | Platform Infrastructure | In progress |
