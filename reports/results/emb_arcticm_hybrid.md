### Run `emb_arcticm_hybrid` (2026-12-14T10:57:25+00:00)

Config: `retrieval_strategy=hybrid`, `embedding_model=snowflake/snowflake-arctic-embed-m`, `top_k=5`, `min_score=0.2`, `chunk_max_chars=1200`, `chunk_overlap_chars=150`, `llm_model=gemma2:2b`, `repeats=3`, `with_llm=False`, `reuse_queries=baseline.json`, `rerank_model=None`, `rerank_candidates=20`, `rerank_annotations=False`, `rerank_fusion=False`, `enrich_chunks=True`, `hybrid_candidates=20`, `rrf_k=60`

**By split**

| split | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 | latency p50 / p95 ms |
|---|---|---|---|---|---|---|---|
| test | 32 | 0.672 | 0.734 | 0.812 | 0.650 | 0.938 | 65.738 / 113.310 |
| dev | 33 | 0.621 | 0.758 | 0.833 | 0.604 | 0.848 | 67.112 / 121.854 |
| all | 65 | 0.646 | 0.746 | 0.823 | 0.627 | 0.892 | 65.960 / 139.566 |

**By category (dev + test)**

| category | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 |
|---|---|---|---|---|---|---|
| symptom | 15 | 0.467 | 0.533 | 0.600 | 0.478 | 0.733 |
| identifier | 15 | 0.800 | 0.867 | 0.867 | 0.833 | 0.933 |
| typo_slang | 15 | 0.600 | 0.700 | 0.933 | 0.583 | 0.933 |
| multi_doc | 10 | 0.550 | 0.850 | 0.900 | 0.653 | 1.000 |
| follow_up | 10 | 0.850 | 0.850 | 0.850 | 0.578 | 0.900 |
| out_of_scope | 0 | - | - | - | - | - |

**Questions with Recall@3 < 1** (32)

| id | split | recall@3 | recall@5 | question | top-5 retrieved |
|---|---|---|---|---|---|
| S01 | dev | 0.500 | 0.500 | card payments failing for almost half the customers, PSP timeouts on the dashboard, what should I do | RB-002 / When to fail over; SVC-PAYMENTS / SLOs and alerts; PM-2025-04 / Overview; RB-002 / Known limitations; SVC-PAYMENTS / Architecture |
| S02 | test | 0.000 | 0.000 | customers say the payment page shows 'Something went wrong, your card was not charged' | RB-001 / Symptoms; RB-002 / Known limitations; PM-2025-04 / Overview; SVC-PAYMENTS / Dashboards; RB-002 / When to fail over |
| S04 | test | 0.000 | 0.000 | people are getting logged out in the middle of checkout this morning | PM-2026-08 / Overview; RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Escalation; PM-2024-11 / Summary; PM-2024-11 / Overview |
| S05 | dev | 0.000 | 0.000 | order confirmation emails are arriving half an hour late | PM-2025-06 / Root causes; RB-005 / Customer impact; PM-2025-06 / Overview; PM-2025-06 / Action items; PM-2025-06 / Summary |
| S06 | test | 0.500 | 1.000 | customers got the same order confirmation email five times | PM-2025-06 / Overview; PM-2025-06 / Root causes; PM-2025-06 / Action items; PM-2025-06 / Timeline (CEST); PM-2025-06 / Summary |
| S07 | dev | 0.000 | 0.000 | the browser shows a security warning when opening our homepage |  |
| S08 | test | 0.500 | 1.000 | search results show old prices but checkout charges the new price | PM-2026-03 / Overview; PM-2026-03 / Action items; PM-2026-03 / Summary; SVC-SEARCH / Degradation modes; PM-2026-03 / Mitigation |
| S09 | dev | 0.000 | 0.000 | product search returns partial results and some queries fail completely | PM-2026-03 / Mitigation; SVC-SEARCH / SLOs; SVC-SEARCH / Architecture; PM-2026-03 / Summary; SVC-SEARCH / Degradation modes |
| S10 | test | 0.500 | 0.500 | checkout pods keep restarting with exit code 137 | RB-008 / Diagnose; RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-008 / Verify; SVC-CHECKOUT / Architecture; RB-008 / Overview |
| S11 | dev | 0.000 | 0.000 | the error rate jumped right after we shipped a new checkout version | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Overview; RB-001 / Mitigation; RB-001 / Escalation; RB-001 / Verification |
| I02 | dev | 0.500 | 1.000 | PgBouncerClientsWaiting | RB-003 / Verify; RB-003 / Overview; RB-003 / Escalation; RB-003 / Diagnose; PM-2024-11 / Action items |
| I03 | test | 0.500 | 0.500 | pq: sorry, too many clients already | RB-003 / Overview; RB-003 / Mitigate; RB-003 / Escalation; RB-003 / Diagnose; RB-003 / Verify |
| I04 | dev | 0.500 | 0.500 | kid not found | RB-007 / Overview; PM-2026-08 / Root causes |
| I06 | dev | 0.000 | 0.000 | OUT_OF_STOCK_UNKNOWN |  |
| I10 | dev | 0.500 | 1.000 | KubePodCrashLooping | RB-008 / Overview; RB-008 / Mitigate; RB-008 / Verify; RB-008 / Diagnose; RB-007 / Mitigate |
| T01 | dev | 0.000 | 0.500 | pgbouncr pool maxd, chekout erroring | PM-2024-11 / Timeline (CET); RB-003 / Verify; SVC-DATASTORES / PgBouncer; RB-003 / Diagnose; RB-003 / Overview |
| T02 | test | 0.000 | 0.000 | stripe ded, how to swtich cards to adyn | RB-002 / Known limitations; RB-002 / Overview; RB-002 / Failback; RB-002 / Partial failover; RB-002 / When to fail over |
| T05 | dev | 0.500 | 1.000 | pods oom crashloopin | RB-008 / Diagnose; RB-008 / Verify; RB-008 / Overview; RB-008 / Mitigate; PM-2024-11 / Summary |
| T09 | dev | 0.500 | 1.000 | cert expird on the cdn again?? | RB-009 / Certificate inventory; PM-2025-02 / Summary; RB-009 / Prevention; PM-2025-02 / Root cause; RB-009 / Mitigate |
| T12 | test | 0.000 | 0.000 | pm deadline after a sev1? | POL-SEVERITY / Escalation rules; POL-POSTMORTEM / Action items; POL-POSTMORTEM / When a postmortem is required; POL-SEVERITY / Severity levels; PM-2025-04 / Overview |
| T14 | test | 0.000 | 0.000 | chkout 5xx spike, triage? | RB-001 / Symptoms; RB-001 / Verification; RB-001 / Overview; RB-001 / Mitigation; RB-001 / Escalation |
| T15 | dev | 0.000 | 0.000 | bf pgb pool size this yr | PM-2024-11 / Timeline (CET); PM-2024-11 / Summary; PM-2024-11 / Root cause; SVC-DATASTORES / PgBouncer; PM-2024-11 / Action items |
| M01 | test | 0.500 | 0.500 | What changed in the PSP failover procedure after the April 2025 Stripe incident, and why? | RB-002 / Failback; PM-2025-04 / Summary; RB-002 / Failover procedure; PM-2025-04 / Action items; RB-002 / When to fail over |
| M02 | dev | 0.500 | 1.000 | Why must we never restart PgBouncer at peak, and what happened when someone did? | PM-2024-11 / Timeline (CET); PM-2024-11 / What went wrong; PM-2024-11 / Action items; RB-003 / Mitigate; PM-2024-11 / Root cause |
| M03 | test | 0.500 | 0.500 | How many PgBouncer replicas can run at pool size 120 without exceeding the database connection limit? | RB-003 / Mitigate; RB-003 / Diagnose; SVC-DATASTORES / PgBouncer; RB-003 / Overview; PM-2024-11 / Timeline (CET) |
| M04 | dev | 0.500 | 1.000 | What prevents duplicate notification emails today, and which incident caused it to be added? | PM-2025-06 / Timeline (CEST); PM-2025-06 / Root causes; PM-2025-06 / Action items; SVC-IDENTITY-NOTIF / notification-service; PM-2025-06 / Summary |
| M05 | test | 0.500 | 1.000 | How is the CDN certificate monitored now, and who owns its renewal? | PM-2025-02 / Summary; RB-009 / Certificate inventory; PM-2025-02 / Action items; PM-2025-02 / Root cause; RB-009 / Prevention |
| M06 | dev | 0.500 | 1.000 | How do I roll search back to the previous index version? | PM-2026-03 / Mitigation; SVC-SEARCH / Architecture; RB-010 / Overview; RB-010 / Fast rollback (during an incident); RB-006 / Mitigate |
| M08 | dev | 0.500 | 1.000 | Which JWKS safeguards were added after the August 2026 outage, and how is the pre-publication window supposed to work? | PM-2026-08 / Summary; RB-007 / Related; SVC-IDENTITY-NOTIF / auth-service; PM-2026-08 / Action items; RB-007 / Mitigate |
| M09 | test | 0.000 | 0.500 | What must be verified for PgBouncer and orders-db before a big marketing campaign? | RB-003 / Verify; SVC-DATASTORES / orders-db (PostgreSQL); RB-003 / Escalation; PM-2024-11 / Timeline (CET); SVC-DATASTORES / PgBouncer |
| F04 | dev | 0.500 | 0.500 | only checkout-api is failing, the others are fine → *checkout-api 401 errors* | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-007 / Related; RB-007 / Mitigate; PM-2026-08 / Overview; RB-007 / Overview |
| F07 | test | 0.000 | 0.000 | where are the credentials for the portal? → *where are the credentials for the portal www.shopwave.com* | PM-2025-02 / Action items; PM-2025-02 / Summary; PM-2025-02 / Timeline (CET); PM-2025-02 / Root cause; PM-2025-02 / Overview |

**Paired bootstrap vs `baseline`** (recall@3, test split, n=32, 10,000 resamples)

| baseline | new | abs. diff | rel. diff | 95% CI of diff | questions better / worse |
|---|---|---|---|---|---|
| 0.625 | 0.672 | +0.047 | +7.5% | [-0.109, +0.203] | 6 / 4 |
