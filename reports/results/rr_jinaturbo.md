### Run `rr_jinaturbo` (2026-12-14T07:32:50+00:00)

Config: `retrieval_strategy=hybrid`, `embedding_model=BAAI/bge-small-en-v1.5`, `top_k=5`, `min_score=0.2`, `chunk_max_chars=1200`, `chunk_overlap_chars=150`, `llm_model=gemma2:2b`, `repeats=3`, `with_llm=False`, `reuse_queries=baseline.json`, `rerank_model=jinaai/jina-reranker-v1-turbo-en`, `rerank_candidates=20`, `hybrid_candidates=20`, `rrf_k=60`

**By split**

| split | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 | latency p50 / p95 ms |
|---|---|---|---|---|---|---|---|
| test | 32 | 0.703 | 0.828 | 0.859 | 0.646 | 0.938 | 1215.178 / 1441.777 |
| dev | 33 | 0.697 | 0.758 | 0.803 | 0.637 | 0.909 | 1286.590 / 1483.523 |
| all | 65 | 0.700 | 0.792 | 0.831 | 0.642 | 0.923 | 1221.774 / 1483.523 |

**By category (dev + test)**

| category | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 |
|---|---|---|---|---|---|---|
| symptom | 15 | 0.467 | 0.533 | 0.567 | 0.522 | 0.800 |
| identifier | 15 | 0.967 | 0.967 | 1.000 | 0.933 | 1.000 |
| typo_slang | 15 | 0.633 | 0.800 | 0.833 | 0.474 | 0.867 |
| multi_doc | 10 | 0.600 | 0.850 | 0.950 | 0.625 | 1.000 |
| follow_up | 10 | 0.850 | 0.850 | 0.850 | 0.650 | 1.000 |
| out_of_scope | 0 | - | - | - | - | - |

**Questions with Recall@3 < 1** (26)

| id | split | recall@3 | recall@5 | question | top-5 retrieved |
|---|---|---|---|---|---|
| S02 | test | 0.000 | 0.000 | customers say the payment page shows 'Something went wrong, your card was not charged' | RB-001 / Symptoms; PM-2024-11 / What went well; POL-SEVERITY / Severity levels; RB-002 / Known limitations; RB-002 / When to fail over |
| S03 | dev | 0.000 | 0.000 | orders are timing out at checkout and the database seems to refuse new connections | RB-003 / Verify; RB-003 / Overview; RB-001 / Triage: find which dependency is failing (first 5 minutes); SVC-CHECKOUT / Dependencies; SVC-CHECKOUT / Architecture |
| S04 | test | 0.000 | 0.000 | people are getting logged out in the middle of checkout this morning | PM-2026-08 / Overview; SVC-CHECKOUT / Dashboards and logs; SVC-CHECKOUT / Ownership and contacts; PM-2026-08 / Timeline (UTC); PM-2024-11 / Action items |
| S05 | dev | 0.000 | 0.000 | order confirmation emails are arriving half an hour late | RB-005 / Customer impact; PM-2025-06 / Timeline (CEST); SVC-IDENTITY-NOTIF / notification-service; PM-2025-06 / Summary; PM-2025-06 / Action items |
| S06 | test | 0.500 | 1.000 | customers got the same order confirmation email five times | PM-2025-06 / Summary; PM-2025-06 / Action items; PM-2025-06 / Overview; PM-2025-06 / Timeline (CEST); PM-2025-06 / Root causes |
| S07 | dev | 0.000 | 0.000 | the browser shows a security warning when opening our homepage | POL-SEVERITY / Escalation rules; PM-2025-02 / Overview; PM-2025-02 / Timeline (CET); POL-CHANGE / Emergency changes; PM-2025-02 / Action items |
| S08 | test | 0.500 | 1.000 | search results show old prices but checkout charges the new price | PM-2026-03 / Overview; PM-2026-03 / Action items; SVC-SEARCH / Degradation modes; PM-2026-03 / Summary; PM-2026-03 / Detection gap |
| S09 | dev | 0.500 | 0.500 | product search returns partial results and some queries fail completely | RB-006 / Overview; RB-006 / Mitigate; PM-2026-03 / Mitigation; SVC-SEARCH / Degradation modes; RB-002 / Partial failover |
| S10 | test | 0.500 | 0.500 | checkout pods keep restarting with exit code 137 | RB-008 / Diagnose; PM-2026-08 / Timeline (UTC); PM-2024-11 / Timeline (CET); SVC-CHECKOUT / Architecture; RB-001 / Triage: find which dependency is failing (first 5 minutes) |
| S11 | dev | 0.000 | 0.000 | the error rate jumped right after we shipped a new checkout version | RB-001 / Triage: find which dependency is failing (first 5 minutes); PM-2026-08 / Timeline (UTC); RB-001 / Escalation; POL-SEVERITY / Severity levels; RB-001 / Mitigation |
| I04 | dev | 0.500 | 0.500 | kid not found | RB-007 / Overview; PM-2026-08 / Root causes; PM-2026-08 / Summary; PM-2026-08 / Action items; RB-007 / Mitigate |
| T01 | dev | 0.000 | 0.000 | pgbouncr pool maxd, chekout erroring | PM-2024-11 / Timeline (CET); PM-2024-11 / Summary; RB-003 / Verify; RB-003 / Overview; PM-2024-11 / What went wrong |
| T04 | test | 0.500 | 1.000 | 401s everywhere after key rotaton | PM-2026-08 / Overview; PM-2026-08 / Timeline (UTC); RB-007 / Most likely cause: signing key rotation; RB-007 / Mitigate; RB-007 / Diagnose |
| T08 | test | 0.000 | 1.000 | kafka lag on notif svc, emails slow af | RB-005 / Verify; RB-005 / Overview; RB-005 / Mitigate; RB-005 / Diagnose; SVC-IDENTITY-NOTIF / notification-service |
| T11 | dev | 0.000 | 0.000 | can i push to prod friday arvo | SVC-SEARCH / Overview; RB-010 / Fast rollback (during an incident); RB-006 / Mitigate; RB-006 / Verify; PM-2024-11 / What went well |
| T12 | test | 0.000 | 0.000 | pm deadline after a sev1? | PM-2025-04 / Overview; PM-2026-08 / Timeline (UTC); PM-2024-11 / Overview; PM-2026-08 / Overview; PM-2025-02 / Action items |
| T15 | dev | 0.000 | 1.000 | bf pgb pool size this yr | PM-2024-11 / Timeline (CET); PM-2024-11 / Summary; PM-2024-11 / Action items; PM-2024-11 / Root cause; POL-PEAK-READINESS / Black Friday 2026 specifics |
| M01 | test | 0.500 | 1.000 | What changed in the PSP failover procedure after the April 2025 Stripe incident, and why? | PM-2025-04 / Summary; RB-002 / Failover procedure; RB-002 / When to fail over; PM-2025-04 / Root causes; PM-2025-04 / Timeline (CEST) |
| M03 | test | 0.500 | 0.500 | How many PgBouncer replicas can run at pool size 120 without exceeding the database connection limit? | RB-003 / Mitigate; PM-2024-11 / Summary; SVC-DATASTORES / PgBouncer; PM-2024-11 / Action items; RB-003 / Diagnose |
| M04 | dev | 0.500 | 0.500 | What prevents duplicate notification emails today, and which incident caused it to be added? | PM-2025-06 / Summary; PM-2025-06 / Root causes; SVC-IDENTITY-NOTIF / notification-service; RB-005 / Verify; PM-2025-06 / Timeline (CEST) |
| M05 | test | 0.000 | 1.000 | How is the CDN certificate monitored now, and who owns its renewal? | PM-2025-02 / Summary; PM-2025-02 / Root cause; RB-009 / Certificate inventory; RB-009 / Prevention; PM-2025-02 / Action items |
| M08 | dev | 0.500 | 1.000 | Which JWKS safeguards were added after the August 2026 outage, and how is the pre-publication window supposed to work? | RB-007 / Related; PM-2026-08 / Summary; PM-2026-08 / Action items; PM-2026-08 / Root causes; SVC-IDENTITY-NOTIF / auth-service |
| M09 | test | 0.500 | 0.500 | What must be verified for PgBouncer and orders-db before a big marketing campaign? | RB-003 / Verify; SVC-DATASTORES / PgBouncer; SVC-DATASTORES / orders-db (PostgreSQL); RB-003 / Mitigate; RB-003 / Overview |
| M10 | dev | 0.500 | 1.000 | A SEV1 checkout outage has lasted over an hour. Who do I inform, and what does a minute of downtime cost us? | POL-SEVERITY / Severity levels; PM-2024-11 / Overview; POL-SEVERITY / Escalation rules; RB-001 / Escalation; SVC-CHECKOUT / Overview |
| F04 | dev | 0.500 | 0.500 | only checkout-api is failing, the others are fine → *checkout-api 401 errors* | RB-007 / Mitigate; SVC-CHECKOUT / Dependencies; SVC-CHECKOUT / SLOs; RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Escalation |
| F07 | test | 0.000 | 0.000 | where are the credentials for the portal? → *where are the credentials for the portal www.shopwave.com* | PM-2025-02 / Action items; PM-2025-02 / Overview; PM-2025-02 / Timeline (CET); RB-009 / Diagnose; RB-009 / Certificate inventory |

**Paired bootstrap vs `baseline`** (recall@3, test split, n=32, 10,000 resamples)

| baseline | new | abs. diff | rel. diff | 95% CI of diff | questions better / worse |
|---|---|---|---|---|---|
| 0.625 | 0.703 | +0.078 | +12.5% | [-0.062, +0.234] | 7 / 4 |
