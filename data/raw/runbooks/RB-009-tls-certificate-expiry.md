---
id: RB-009
title: TLS certificate expiring or expired
doc_type: runbook
services: [edge-gateway, cdn-edge, cert-manager]
severity: SEV2
tags: [tls, certificates, cert-manager, letsencrypt, CertificateExpiringSoon]
owner_team: Platform Infrastructure
last_updated: 2025-03-15
---
# RB-009: TLS certificate expiring or expired

**Alerts:** `CertificateExpiringSoon` (less than **14 days** to expiry, SEV3) and `CertificateExpired` (SEV1 if customer-facing).

## Certificate inventory

- Kubernetes ingress certificates are issued by **cert-manager** with Let's Encrypt (ClusterIssuer `letsencrypt-prod`) and renew automatically 30 days before expiry.
- The CDN certificate for `www.shopwave.com` and `static.shopwave.com` is **not** managed by cert-manager. It is a DigiCert OV certificate uploaded manually to the CDN, valid for 1 year. Owner: Platform Infrastructure. This is the one that expired in PM-2025-02.

## Diagnose

1. Check what is actually served:
   ```
   echo | openssl s_client -connect www.shopwave.com:443 -servername www.shopwave.com 2>/dev/null | openssl x509 -noout -dates -issuer
   ```
2. For cert-manager certificates:
   ```
   kubectl get certificates -A | grep -v True
   kubectl -n <ns> describe certificate <name>
   kubectl -n <ns> get challenges
   ```
   Failed HTTP-01 challenges usually mean the ingress route for `/.well-known/acme-challenge/` is blocked by an edge-gateway rule.

## Mitigate

- **cert-manager renewal stuck**: delete the failed `CertificateRequest` to retry: `kubectl -n <ns> delete certificaterequest <name>`. If Let's Encrypt rate limits are hit (5 duplicate certificates per week), switch the Certificate to ClusterIssuer `zerossl-prod` temporarily.
- **CDN certificate**: request reissue in the DigiCert portal (Platform Infrastructure has access; break-glass credentials in Vault at `secret/platform/digicert`), then upload via the CDN console and purge nothing; certificate changes propagate in about 15 minutes.

## Prevention

Since PM-2025-02, the CDN certificate is also tracked by the synthetic check `cdn-cert-expiry` which alerts at 30 and 14 days.
