### Run `enr_dense` (2026-12-14T10:25:08+00:00)

Config: `retrieval_strategy=dense`, `embedding_model=BAAI/bge-small-en-v1.5`, `top_k=5`, `min_score=0.2`, `chunk_max_chars=1200`, `chunk_overlap_chars=150`, `llm_model=gemma2:2b`, `repeats=3`, `with_llm=False`, `reuse_queries=baseline.json`, `rerank_model=None`, `rerank_candidates=20`, `hybrid_candidates=20`, `rrf_k=60`

**By split**

| split | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 | latency p50 / p95 ms |
|---|---|---|---|---|---|---|---|
| test | 32 | 0.625 | 0.688 | 0.859 | 0.523 | 0.969 | 45.594 / 78.263 |
| dev | 33 | 0.515 | 0.636 | 0.758 | 0.540 | 0.818 | 45.441 / 84.802 |
| all | 65 | 0.569 | 0.662 | 0.808 | 0.532 | 0.892 | 45.441 / 83.244 |

**By category (dev + test)**

| category | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 |
|---|---|---|---|---|---|---|
| symptom | 15 | 0.433 | 0.500 | 0.633 | 0.411 | 0.733 |
| identifier | 15 | 0.667 | 0.700 | 0.800 | 0.711 | 0.933 |
| typo_slang | 15 | 0.467 | 0.733 | 0.933 | 0.391 | 0.867 |
| multi_doc | 10 | 0.500 | 0.550 | 0.850 | 0.520 | 1.000 |
| follow_up | 10 | 0.850 | 0.850 | 0.850 | 0.667 | 1.000 |
| out_of_scope | 0 | - | - | - | - | - |

**Questions with Recall@3 < 1** (35)

| id | split | recall@3 | recall@5 | question | top-5 retrieved |
|---|---|---|---|---|---|
| S01 | dev | 0.500 | 1.000 | card payments failing for almost half the customers, PSP timeouts on the dashboard, what should I do | RB-002 / When to fail over; RB-002 / Failback; SVC-PAYMENTS / SLOs and alerts; RB-002 / Overview; RB-002 / Failover procedure |
| S02 | test | 0.000 | 0.000 | customers say the payment page shows 'Something went wrong, your card was not charged' | RB-001 / Symptoms; PM-2025-04 / Overview; RB-002 / When to fail over; RB-002 / Failback; PM-2025-04 / Timeline (CEST) |
| S03 | dev | 0.000 | 0.000 | orders are timing out at checkout and the database seems to refuse new connections | RB-003 / Verify; RB-003 / Overview; RB-003 / Escalation; SVC-CHECKOUT / Dependencies; RB-003 / Mitigate |
| S04 | test | 0.000 | 0.000 | people are getting logged out in the middle of checkout this morning | PM-2026-08 / Overview; PM-2024-11 / Summary; PM-2024-11 / What went well; PM-2024-11 / Overview; PM-2024-11 / Timeline (CET) |
| S05 | dev | 0.000 | 0.000 | order confirmation emails are arriving half an hour late | PM-2025-06 / Root causes; RB-005 / Verify; PM-2025-06 / Overview; PM-2025-06 / Timeline (CEST); PM-2025-06 / Action items |
| S07 | dev | 0.000 | 0.000 | the browser shows a security warning when opening our homepage | RB-007 / Related; RB-007 / Overview; RB-004 / Overview; PM-2026-08 / Overview; RB-007 / Most likely cause: signing key rotation |
| S08 | test | 0.500 | 1.000 | search results show old prices but checkout charges the new price | PM-2026-03 / Overview; PM-2026-03 / Action items; PM-2026-03 / Summary; SVC-SEARCH / Degradation modes; PM-2026-03 / Mitigation |
| S09 | dev | 0.000 | 0.000 | product search returns partial results and some queries fail completely | SVC-SEARCH / Degradation modes; SVC-SEARCH / Overview; PM-2026-03 / Mitigation; SVC-SEARCH / Architecture; PM-2026-03 / Action items |
| S10 | test | 0.500 | 0.500 | checkout pods keep restarting with exit code 137 | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-008 / Diagnose; RB-008 / Verify; RB-001 / Mitigation; RB-008 / Overview |
| S11 | dev | 0.000 | 0.000 | the error rate jumped right after we shipped a new checkout version | RB-001 / Mitigation; RB-001 / Escalation; RB-001 / Overview; RB-001 / Symptoms; RB-001 / Triage: find which dependency is failing (first 5 minutes) |
| I02 | dev | 0.500 | 1.000 | PgBouncerClientsWaiting | RB-003 / Overview; RB-003 / Mitigate; RB-003 / Verify; RB-003 / Diagnose; PM-2024-11 / What went wrong |
| I03 | test | 0.500 | 0.500 | pq: sorry, too many clients already | RB-003 / Overview; RB-003 / Verify; PM-2024-11 / Timeline (CET); PM-2024-11 / Action items; RB-003 / Mitigate |
| I04 | dev | 0.000 | 0.000 | kid not found | PM-2026-08 / Root causes; PM-2026-08 / Action items; POL-POSTMORTEM / Required sections; PM-2025-02 / Root cause; POL-POSTMORTEM / When a postmortem is required |
| I06 | dev | 0.000 | 0.000 | OUT_OF_STOCK_UNKNOWN | RB-001 / Mitigation; PM-2024-11 / What went well; PM-2024-11 / Overview; PM-2026-03 / Action items; PM-2024-11 / Timeline (CET) |
| I12 | dev | 0.500 | 0.500 | CatalogIndexLagHigh | SVC-SEARCH / Architecture; SVC-SEARCH / Overview; SVC-SEARCH / SLOs; RB-006 / Verify; RB-006 / Mitigate |
| I13 | test | 0.500 | 0.500 | max.poll.interval.ms exceeded | POL-PEAK-READINESS / Capacity; POL-PEAK-READINESS / Operations; PM-2025-06 / Summary; RB-003 / Overview; RB-003 / Mitigate |
| I15 | test | 0.000 | 0.000 | notifications.email.dlq | RB-005 / Overview; PM-2025-06 / Action items; PM-2025-06 / Summary; SVC-IDENTITY-NOTIF / notification-service; PM-2025-06 / Timeline (CEST) |
| T01 | dev | 0.500 | 1.000 | pgbouncr pool maxd, chekout erroring | RB-003 / Verify; RB-003 / Overview; RB-003 / Diagnose; RB-003 / Mitigate; PM-2024-11 / Root cause |
| T02 | test | 0.000 | 1.000 | stripe ded, how to swtich cards to adyn | RB-002 / Partial failover; RB-002 / Known limitations; RB-002 / Failback; RB-002 / Overview; RB-002 / Failover procedure |
| T03 | dev | 0.000 | 1.000 | es clstr red wat do | RB-006 / Overview; RB-006 / Verify; RB-006 / Mitigate; RB-006 / Diagnose; RB-004 / Overview |
| T07 | dev | 0.000 | 1.000 | redis evictons thru the roof, big keys? | RB-004 / Why it matters; RB-004 / Overview; RB-004 / Mitigate; RB-004 / Diagnose; RB-004 / Verify |
| T09 | dev | 0.500 | 1.000 | cert expird on the cdn again?? | RB-009 / Mitigate; PM-2025-02 / Summary; RB-009 / Prevention; RB-009 / Certificate inventory; RB-009 / Overview |
| T11 | dev | 0.000 | 0.000 | can i push to prod friday arvo | POL-PEAK-READINESS / Black Friday 2026 specifics; POL-PEAK-READINESS / Operations; POL-PEAK-READINESS / Overview; POL-PEAK-READINESS / Load testing; PM-2024-11 / Root cause |
| T12 | test | 0.000 | 0.000 | pm deadline after a sev1? | POL-POSTMORTEM / Action items; POL-SEVERITY / Escalation rules; POL-POSTMORTEM / When a postmortem is required; POL-SEVERITY / Severity levels; PM-2025-04 / Overview |
| T14 | test | 0.000 | 0.000 | chkout 5xx spike, triage? | RB-001 / Overview; RB-001 / Escalation; RB-001 / Symptoms; RB-001 / Mitigation; RB-001 / Verification |
| T15 | dev | 0.000 | 0.000 | bf pgb pool size this yr | PM-2024-11 / Root cause; PM-2024-11 / Action items; PM-2024-11 / Timeline (CET); PM-2024-11 / Overview; PM-2024-11 / Summary |
| M01 | test | 0.000 | 0.500 | What changed in the PSP failover procedure after the April 2025 Stripe incident, and why? | PM-2025-04 / Summary; RB-002 / Failback; PM-2025-04 / Timeline (CEST); PM-2025-04 / Action items; PM-2025-04 / Root causes |
| M03 | test | 0.500 | 0.500 | How many PgBouncer replicas can run at pool size 120 without exceeding the database connection limit? | RB-003 / Mitigate; RB-003 / Overview; RB-003 / Diagnose; SVC-DATASTORES / PgBouncer; RB-003 / Verify |
| M04 | dev | 0.500 | 0.500 | What prevents duplicate notification emails today, and which incident caused it to be added? | PM-2025-06 / Root causes; PM-2025-06 / Timeline (CEST); PM-2025-06 / Action items; PM-2025-06 / Summary; PM-2025-06 / Overview |
| M05 | test | 0.500 | 0.500 | How is the CDN certificate monitored now, and who owns its renewal? | PM-2025-02 / Summary; RB-009 / Certificate inventory; RB-009 / Prevention; RB-009 / Mitigate; PM-2025-02 / Root cause |
| M08 | dev | 0.500 | 0.500 | Which JWKS safeguards were added after the August 2026 outage, and how is the pre-publication window supposed to work? | PM-2026-08 / Summary; RB-007 / Related; PM-2026-08 / Action items; PM-2026-08 / Timeline (UTC); RB-007 / Mitigate |
| M09 | test | 0.000 | 0.000 | What must be verified for PgBouncer and orders-db before a big marketing campaign? | RB-003 / Verify; RB-003 / Mitigate; POL-PEAK-READINESS / Overview; RB-003 / Overview; POL-PEAK-READINESS / Black Friday 2026 specifics |
| M10 | dev | 0.000 | 0.000 | A SEV1 checkout outage has lasted over an hour. Who do I inform, and what does a minute of downtime cost us? | PM-2025-04 / Overview; PM-2024-11 / Timeline (CET); PM-2024-11 / Overview; POL-SEVERITY / Severity levels; PM-2024-11 / What went well |
| F04 | dev | 0.500 | 0.500 | only checkout-api is failing, the others are fine → *checkout-api 401 errors* | RB-007 / Related; RB-007 / Mitigate; RB-007 / Verify; PM-2026-08 / Overview; RB-007 / Overview |
| F07 | test | 0.000 | 0.000 | where are the credentials for the portal? → *where are the credentials for the portal www.shopwave.com* | PM-2025-02 / Timeline (CET); PM-2025-02 / Action items; SVC-PAYMENTS / Overview; PM-2025-02 / Overview; RB-009 / Certificate inventory |

**Paired bootstrap vs `baseline`** (recall@3, test split, n=32, 10,000 resamples)

| baseline | new | abs. diff | rel. diff | 95% CI of diff | questions better / worse |
|---|---|---|---|---|---|
| 0.625 | 0.625 | +0.000 | +0.0% | [-0.125, +0.125] | 4 / 3 |
