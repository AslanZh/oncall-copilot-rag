### Run `emb_mxbai_hybrid` (2026-12-14T11:06:47+00:00)

Config: `retrieval_strategy=hybrid`, `embedding_model=mixedbread-ai/mxbai-embed-large-v1`, `top_k=5`, `min_score=0.2`, `chunk_max_chars=1200`, `chunk_overlap_chars=150`, `llm_model=gemma2:2b`, `repeats=3`, `with_llm=False`, `reuse_queries=baseline.json`, `rerank_model=None`, `rerank_candidates=20`, `rerank_annotations=False`, `rerank_fusion=False`, `enrich_chunks=True`, `hybrid_candidates=20`, `rrf_k=60`

**By split**

| split | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 | latency p50 / p95 ms |
|---|---|---|---|---|---|---|---|
| test | 32 | 0.656 | 0.750 | 0.875 | 0.610 | 0.906 | 125.551 / 189.004 |
| dev | 33 | 0.545 | 0.697 | 0.818 | 0.578 | 0.818 | 122.057 / 238.234 |
| all | 65 | 0.600 | 0.723 | 0.846 | 0.594 | 0.862 | 122.057 / 256.297 |

**By category (dev + test)**

| category | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 |
|---|---|---|---|---|---|---|
| symptom | 15 | 0.400 | 0.467 | 0.600 | 0.456 | 0.733 |
| identifier | 15 | 0.900 | 0.933 | 0.967 | 0.956 | 1.000 |
| typo_slang | 15 | 0.467 | 0.700 | 0.933 | 0.413 | 0.867 |
| multi_doc | 10 | 0.550 | 0.750 | 0.850 | 0.637 | 0.900 |
| follow_up | 10 | 0.700 | 0.800 | 0.900 | 0.486 | 0.800 |
| out_of_scope | 0 | - | - | - | - | - |

**Questions with Recall@3 < 1** (33)

| id | split | recall@3 | recall@5 | question | top-5 retrieved |
|---|---|---|---|---|---|
| S01 | dev | 0.500 | 0.500 | card payments failing for almost half the customers, PSP timeouts on the dashboard, what should I do | RB-002 / When to fail over; SVC-PAYMENTS / SLOs and alerts; RB-002 / Overview; SVC-PAYMENTS / Architecture; PM-2025-04 / Overview |
| S02 | test | 0.000 | 0.000 | customers say the payment page shows 'Something went wrong, your card was not charged' | RB-001 / Symptoms; PM-2025-04 / Overview; RB-002 / Known limitations; RB-002 / When to fail over; PM-2024-11 / What went well |
| S03 | dev | 0.000 | 0.000 | orders are timing out at checkout and the database seems to refuse new connections | RB-003 / Overview; RB-003 / Verify; SVC-CHECKOUT / Dependencies; PM-2024-11 / What went well; RB-003 / Escalation |
| S04 | test | 0.000 | 0.000 | people are getting logged out in the middle of checkout this morning | PM-2026-08 / Overview; PM-2024-11 / Summary; PM-2024-11 / Overview; SVC-CHECKOUT / Ownership and contacts; PM-2024-11 / Action items |
| S05 | dev | 0.000 | 0.000 | order confirmation emails are arriving half an hour late | PM-2025-06 / Root causes; PM-2025-06 / Action items; PM-2025-06 / Overview; PM-2025-06 / Timeline (CEST); RB-005 / Customer impact |
| S06 | test | 0.500 | 1.000 | customers got the same order confirmation email five times | PM-2025-06 / Root causes; PM-2025-06 / Overview; PM-2025-06 / Action items; PM-2025-06 / Timeline (CEST); PM-2025-06 / Summary |
| S07 | dev | 0.000 | 0.000 | the browser shows a security warning when opening our homepage | PM-2025-02 / Overview; PM-2025-02 / Timeline (CET); PM-2025-02 / Action items; PM-2025-02 / Root cause; PM-2026-03 / Detection gap |
| S08 | test | 0.500 | 1.000 | search results show old prices but checkout charges the new price | PM-2026-03 / Overview; PM-2026-03 / Action items; PM-2026-03 / Summary; SVC-SEARCH / Degradation modes; PM-2026-03 / Mitigation |
| S09 | dev | 0.000 | 0.000 | product search returns partial results and some queries fail completely | PM-2026-03 / Summary; PM-2026-03 / Mitigation; SVC-SEARCH / Degradation modes; SVC-SEARCH / Overview; PM-2026-03 / Action items |
| S10 | test | 0.500 | 0.500 | checkout pods keep restarting with exit code 137 | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-008 / Diagnose; RB-008 / Verify; SVC-CHECKOUT / Architecture; PM-2024-11 / Timeline (CET) |
| S11 | dev | 0.000 | 0.000 | the error rate jumped right after we shipped a new checkout version | RB-001 / Overview; RB-001 / Escalation; RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Verification; RB-001 / Symptoms |
| I02 | dev | 0.500 | 0.500 | PgBouncerClientsWaiting | RB-003 / Overview; RB-003 / Escalation; RB-003 / Verify; RB-003 / Mitigate; PM-2024-11 / Action items |
| I03 | test | 0.500 | 0.500 | pq: sorry, too many clients already | RB-003 / Overview; RB-003 / Escalation; RB-003 / Mitigate; PM-2025-06 / Overview; PM-2024-11 / Summary |
| I04 | dev | 0.500 | 1.000 | kid not found | RB-007 / Overview; RB-007 / Diagnose; PM-2026-08 / Root causes; PM-2026-08 / Action items; RB-007 / Most likely cause: signing key rotation |
| T01 | dev | 0.000 | 0.500 | pgbouncr pool maxd, chekout erroring | RB-003 / Verify; RB-003 / Overview; PM-2024-11 / Timeline (CET); RB-003 / Diagnose; SVC-DATASTORES / PgBouncer |
| T02 | test | 0.000 | 1.000 | stripe ded, how to swtich cards to adyn | RB-002 / Overview; RB-002 / Known limitations; RB-002 / Failback; RB-002 / When to fail over; RB-002 / Failover procedure |
| T03 | dev | 0.000 | 1.000 | es clstr red wat do | RB-006 / Overview; RB-006 / Verify; RB-006 / Mitigate; RB-006 / Diagnose; POL-SEVERITY / Severity levels |
| T05 | dev | 0.500 | 1.000 | pods oom crashloopin | RB-008 / Verify; RB-008 / Diagnose; RB-008 / Overview; PM-2024-11 / Summary; RB-008 / Mitigate |
| T09 | dev | 0.500 | 1.000 | cert expird on the cdn again?? | RB-009 / Certificate inventory; PM-2025-02 / Action items; PM-2025-02 / Root cause; PM-2025-02 / Summary; RB-009 / Mitigate |
| T11 | dev | 0.000 | 0.000 | can i push to prod friday arvo | POL-PEAK-READINESS / Black Friday 2026 specifics; PM-2024-11 / Overview; POL-PEAK-READINESS / Overview; PM-2024-11 / Summary; PM-2024-11 / Action items |
| T12 | test | 0.000 | 0.000 | pm deadline after a sev1? | POL-POSTMORTEM / Action items; POL-SEVERITY / Escalation rules; PM-2025-04 / Overview; POL-POSTMORTEM / When a postmortem is required; POL-SEVERITY / Severity levels |
| T14 | test | 0.000 | 0.000 | chkout 5xx spike, triage? | RB-001 / Overview; RB-001 / Verification; RB-001 / Mitigation; RB-001 / Escalation; RB-001 / Symptoms |
| T15 | dev | 0.000 | 0.000 | bf pgb pool size this yr | SVC-DATASTORES / PgBouncer; PM-2024-11 / Root cause; PM-2024-11 / Timeline (CET); RB-003 / Diagnose; PM-2024-11 / Summary |
| M01 | test | 0.000 | 0.500 | What changed in the PSP failover procedure after the April 2025 Stripe incident, and why? | RB-002 / Failback; PM-2025-04 / Summary; PM-2025-04 / Action items; RB-002 / Overview; RB-002 / Failover procedure |
| M03 | test | 0.500 | 0.500 | How many PgBouncer replicas can run at pool size 120 without exceeding the database connection limit? | RB-003 / Mitigate; SVC-DATASTORES / PgBouncer; RB-003 / Diagnose; RB-003 / Overview; PM-2024-11 / Action items |
| M04 | dev | 0.500 | 1.000 | What prevents duplicate notification emails today, and which incident caused it to be added? | PM-2025-06 / Timeline (CEST); PM-2025-06 / Root causes; SVC-IDENTITY-NOTIF / notification-service; PM-2025-06 / Summary; PM-2025-06 / Action items |
| M05 | test | 0.500 | 1.000 | How is the CDN certificate monitored now, and who owns its renewal? | PM-2025-02 / Summary; PM-2025-02 / Action items; RB-009 / Certificate inventory; RB-009 / Mitigate; RB-009 / Prevention |
| M08 | dev | 0.500 | 1.000 | Which JWKS safeguards were added after the August 2026 outage, and how is the pre-publication window supposed to work? | PM-2026-08 / Summary; RB-007 / Related; SVC-IDENTITY-NOTIF / auth-service; RB-007 / Mitigate; PM-2026-08 / Action items |
| M09 | test | 0.000 | 0.000 | What must be verified for PgBouncer and orders-db before a big marketing campaign? | RB-003 / Verify; RB-003 / Overview; RB-003 / Escalation; RB-003 / Diagnose; RB-003 / Mitigate |
| M10 | dev | 0.500 | 0.500 | A SEV1 checkout outage has lasted over an hour. Who do I inform, and what does a minute of downtime cost us? | SVC-CHECKOUT / Overview; PM-2024-11 / Overview; SVC-CHECKOUT / SLOs; PM-2024-11 / Timeline (CET); POL-SEVERITY / Severity levels |
| F04 | dev | 0.000 | 0.000 | only checkout-api is failing, the others are fine → *checkout-api 401 errors* | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Escalation; SVC-CHECKOUT / Dependencies; SVC-CHECKOUT / Ownership and contacts; SVC-CHECKOUT / SLOs |
| F06 | dev | 0.000 | 1.000 | logs are full of SendGrid 429 → *SendGrid 429 logs full* | RB-005 / Diagnose; SVC-IDENTITY-NOTIF / notification-service; PM-2025-06 / Overview; RB-005 / Mitigate; RB-008 / Diagnose |
| F07 | test | 0.000 | 0.000 | where are the credentials for the portal? → *where are the credentials for the portal www.shopwave.com* | PM-2025-02 / Action items; PM-2025-02 / Timeline (CET); PM-2025-02 / Summary; PM-2025-02 / Overview; PM-2025-02 / Root cause |

**Paired bootstrap vs `baseline`** (recall@3, test split, n=32, 10,000 resamples)

| baseline | new | abs. diff | rel. diff | 95% CI of diff | questions better / worse |
|---|---|---|---|---|---|
| 0.625 | 0.656 | +0.031 | +5.0% | [-0.125, +0.188] | 5 / 4 |
