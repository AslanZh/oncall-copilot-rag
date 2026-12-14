### Run `enr_rr_ann_fuse` (2026-12-14T10:36:08+00:00)

Config: `retrieval_strategy=hybrid`, `embedding_model=BAAI/bge-small-en-v1.5`, `top_k=5`, `min_score=0.2`, `chunk_max_chars=1200`, `chunk_overlap_chars=150`, `llm_model=gemma2:2b`, `repeats=3`, `with_llm=False`, `reuse_queries=baseline.json`, `rerank_model=jinaai/jina-reranker-v1-turbo-en`, `rerank_candidates=20`, `rerank_annotations=True`, `rerank_fusion=True`, `enrich_chunks=True`, `hybrid_candidates=20`, `rrf_k=60`

**By split**

| split | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 | latency p50 / p95 ms |
|---|---|---|---|---|---|---|---|
| test | 32 | 0.688 | 0.797 | 0.875 | 0.646 | 0.969 | 1508.810 / 1925.336 |
| dev | 33 | 0.621 | 0.773 | 0.848 | 0.619 | 0.909 | 1543.968 / 1981.993 |
| all | 65 | 0.654 | 0.785 | 0.862 | 0.632 | 0.938 | 1530.096 / 2002.096 |

**By category (dev + test)**

| category | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 |
|---|---|---|---|---|---|---|
| symptom | 15 | 0.433 | 0.533 | 0.533 | 0.517 | 0.800 |
| identifier | 15 | 0.900 | 0.967 | 1.000 | 0.933 | 1.000 |
| typo_slang | 15 | 0.633 | 0.800 | 0.933 | 0.497 | 0.933 |
| multi_doc | 10 | 0.450 | 0.800 | 0.950 | 0.562 | 1.000 |
| follow_up | 10 | 0.850 | 0.850 | 0.950 | 0.628 | 1.000 |
| out_of_scope | 0 | - | - | - | - | - |

**Questions with Recall@3 < 1** (28)

| id | split | recall@3 | recall@5 | question | top-5 retrieved |
|---|---|---|---|---|---|
| S01 | dev | 0.500 | 1.000 | card payments failing for almost half the customers, PSP timeouts on the dashboard, what should I do | RB-002 / When to fail over; SVC-PAYMENTS / SLOs and alerts; RB-002 / Failback; RB-002 / Failover procedure; RB-002 / Overview |
| S02 | test | 0.000 | 0.000 | customers say the payment page shows 'Something went wrong, your card was not charged' | RB-001 / Symptoms; PM-2025-04 / Overview; RB-002 / Known limitations; RB-002 / When to fail over; SVC-PAYMENTS / Dashboards |
| S03 | dev | 0.000 | 0.000 | orders are timing out at checkout and the database seems to refuse new connections | RB-003 / Overview; RB-003 / Verify; RB-001 / Triage: find which dependency is failing (first 5 minutes); SVC-CHECKOUT / Dependencies; RB-003 / Mitigate |
| S04 | test | 0.000 | 0.000 | people are getting logged out in the middle of checkout this morning | PM-2026-08 / Overview; SVC-CHECKOUT / Ownership and contacts; PM-2024-11 / Overview; PM-2024-11 / Action items; PM-2024-11 / What went well |
| S05 | dev | 0.000 | 0.000 | order confirmation emails are arriving half an hour late | RB-005 / Customer impact; PM-2025-06 / Timeline (CEST); PM-2025-06 / Action items; PM-2025-06 / Root causes; PM-2025-06 / Overview |
| S07 | dev | 0.000 | 0.000 | the browser shows a security warning when opening our homepage | POL-SEVERITY / Escalation rules; PM-2025-02 / Overview; PM-2025-02 / Timeline (CET); PM-2025-02 / Action items; RB-007 / Related |
| S08 | test | 0.500 | 1.000 | search results show old prices but checkout charges the new price | PM-2026-03 / Overview; PM-2026-03 / Summary; PM-2026-03 / Action items; SVC-SEARCH / Degradation modes; PM-2026-03 / Mitigation |
| S09 | dev | 0.000 | 0.500 | product search returns partial results and some queries fail completely | PM-2026-03 / Mitigation; SVC-SEARCH / Degradation modes; SVC-SEARCH / Overview; RB-006 / Overview; PM-2026-03 / Action items |
| S10 | test | 0.500 | 0.500 | checkout pods keep restarting with exit code 137 | RB-008 / Diagnose; RB-001 / Triage: find which dependency is failing (first 5 minutes); SVC-CHECKOUT / Architecture; PM-2024-11 / Timeline (CET); RB-008 / Overview |
| S11 | dev | 0.000 | 0.000 | the error rate jumped right after we shipped a new checkout version | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Escalation; RB-001 / Overview; PM-2024-11 / Timeline (CET); SVC-CHECKOUT / SLOs |
| I02 | dev | 0.500 | 1.000 | PgBouncerClientsWaiting | RB-003 / Overview; RB-003 / Verify; PM-2024-11 / Action items; RB-003 / Diagnose; RB-003 / Mitigate |
| I03 | test | 0.500 | 1.000 | pq: sorry, too many clients already | RB-003 / Overview; RB-003 / Mitigate; RB-003 / Verify; RB-003 / Diagnose; RB-001 / Triage: find which dependency is failing (first 5 minutes) |
| I04 | dev | 0.500 | 0.500 | kid not found | PM-2026-08 / Root causes; RB-007 / Overview; PM-2026-08 / Action items; RB-007 / Diagnose; PM-2026-08 / Summary |
| T01 | dev | 0.000 | 0.000 | pgbouncr pool maxd, chekout erroring | PM-2024-11 / Timeline (CET); RB-003 / Verify; RB-003 / Overview; PM-2024-11 / Summary; SVC-DATASTORES / PgBouncer |
| T02 | test | 0.000 | 1.000 | stripe ded, how to swtich cards to adyn | RB-002 / Failback; RB-002 / Known limitations; RB-002 / When to fail over; RB-002 / Overview; RB-002 / Failover procedure |
| T05 | dev | 0.500 | 1.000 | pods oom crashloopin | RB-008 / Diagnose; RB-008 / Verify; RB-008 / Overview; RB-008 / Mitigate; RB-001 / Triage: find which dependency is failing (first 5 minutes) |
| T11 | dev | 0.000 | 1.000 | can i push to prod friday arvo | POL-PEAK-READINESS / Black Friday 2026 specifics; PM-2024-11 / Overview; POL-PEAK-READINESS / Overview; POL-CHANGE / Normal deployment windows; POL-CHANGE / Change freezes |
| T12 | test | 0.000 | 0.000 | pm deadline after a sev1? | POL-POSTMORTEM / Action items; PM-2025-04 / Overview; PM-2024-11 / Overview; POL-SEVERITY / Severity levels; POL-SEVERITY / Escalation rules |
| T15 | dev | 0.000 | 0.000 | bf pgb pool size this yr | PM-2024-11 / Timeline (CET); PM-2024-11 / Summary; PM-2024-11 / Root cause; PM-2024-11 / Action items; SVC-DATASTORES / PgBouncer |
| M01 | test | 0.000 | 0.500 | What changed in the PSP failover procedure after the April 2025 Stripe incident, and why? | PM-2025-04 / Summary; RB-002 / When to fail over; RB-002 / Failback; RB-002 / Failover procedure; PM-2025-04 / Timeline (CEST) |
| M03 | test | 0.500 | 0.500 | How many PgBouncer replicas can run at pool size 120 without exceeding the database connection limit? | RB-003 / Mitigate; SVC-DATASTORES / PgBouncer; PM-2024-11 / Action items; RB-003 / Diagnose; PM-2024-11 / Summary |
| M04 | dev | 0.000 | 1.000 | What prevents duplicate notification emails today, and which incident caused it to be added? | PM-2025-06 / Root causes; PM-2025-06 / Summary; PM-2025-06 / Timeline (CEST); SVC-IDENTITY-NOTIF / notification-service; PM-2025-06 / Action items |
| M05 | test | 0.000 | 0.500 | How is the CDN certificate monitored now, and who owns its renewal? | PM-2025-02 / Summary; RB-009 / Certificate inventory; PM-2025-02 / Root cause; RB-009 / Mitigate; PM-2025-02 / Action items |
| M08 | dev | 0.500 | 1.000 | Which JWKS safeguards were added after the August 2026 outage, and how is the pre-publication window supposed to work? | PM-2026-08 / Summary; RB-007 / Related; PM-2026-08 / Action items; SVC-IDENTITY-NOTIF / auth-service; PM-2026-08 / Root causes |
| M09 | test | 0.000 | 0.500 | What must be verified for PgBouncer and orders-db before a big marketing campaign? | RB-003 / Verify; RB-003 / Mitigate; RB-003 / Overview; SVC-DATASTORES / PgBouncer; SVC-DATASTORES / orders-db (PostgreSQL) |
| M10 | dev | 0.500 | 1.000 | A SEV1 checkout outage has lasted over an hour. Who do I inform, and what does a minute of downtime cost us? | POL-SEVERITY / Severity levels; PM-2024-11 / Overview; POL-SEVERITY / Escalation rules; SVC-CHECKOUT / Overview; RB-001 / Escalation |
| F04 | dev | 0.500 | 0.500 | only checkout-api is failing, the others are fine → *checkout-api 401 errors* | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-007 / Mitigate; SVC-CHECKOUT / SLOs; RB-001 / Escalation; SVC-CHECKOUT / Dependencies |
| F07 | test | 0.000 | 0.000 | where are the credentials for the portal? → *where are the credentials for the portal www.shopwave.com* | PM-2025-02 / Action items; PM-2025-02 / Timeline (CET); PM-2025-02 / Overview; RB-009 / Certificate inventory; PM-2025-02 / Summary |

**Paired bootstrap vs `baseline`** (recall@3, test split, n=32, 10,000 resamples)

| baseline | new | abs. diff | rel. diff | 95% CI of diff | questions better / worse |
|---|---|---|---|---|---|
| 0.625 | 0.688 | +0.062 | +10.0% | [-0.062, +0.203] | 5 / 3 |
