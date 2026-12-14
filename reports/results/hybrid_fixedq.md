### Run `hybrid_fixedq` (2026-12-14T07:23:55+00:00)

Config: `retrieval_strategy=hybrid`, `embedding_model=BAAI/bge-small-en-v1.5`, `top_k=5`, `min_score=0.2`, `chunk_max_chars=1200`, `chunk_overlap_chars=150`, `llm_model=gemma2:2b`, `repeats=3`, `with_llm=False`, `reuse_queries=baseline.json`, `rerank_model=None`, `rerank_candidates=20`, `hybrid_candidates=20`, `rrf_k=60`

**By split**

| split | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 | latency p50 / p95 ms |
|---|---|---|---|---|---|---|---|
| test | 32 | 0.646 | 0.750 | 0.875 | 0.606 | 0.969 | 57.233 / 121.671 |
| dev | 33 | 0.606 | 0.682 | 0.803 | 0.538 | 0.879 | 57.830 / 115.019 |
| all | 65 | 0.626 | 0.715 | 0.838 | 0.571 | 0.923 | 57.252 / 128.624 |

**By category (dev + test)**

| category | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 |
|---|---|---|---|---|---|---|
| symptom | 15 | 0.467 | 0.500 | 0.633 | 0.422 | 0.800 |
| identifier | 15 | 0.867 | 0.900 | 1.000 | 0.889 | 1.000 |
| typo_slang | 15 | 0.600 | 0.767 | 0.867 | 0.506 | 0.867 |
| multi_doc | 10 | 0.400 | 0.600 | 0.800 | 0.498 | 1.000 |
| follow_up | 10 | 0.767 | 0.800 | 0.900 | 0.490 | 1.000 |
| out_of_scope | 0 | - | - | - | - | - |

**Questions with Recall@3 < 1** (31)

| id | split | recall@3 | recall@5 | question | top-5 retrieved |
|---|---|---|---|---|---|
| S02 | test | 0.000 | 0.000 | customers say the payment page shows 'Something went wrong, your card was not charged' | RB-001 / Symptoms; RB-002 / Known limitations; RB-002 / When to fail over; RB-002 / Overview; RB-002 / Failover procedure |
| S03 | dev | 0.000 | 0.000 | orders are timing out at checkout and the database seems to refuse new connections | RB-003 / Overview; RB-003 / Mitigate; RB-003 / Verify; SVC-CHECKOUT / Dependencies; RB-001 / Triage: find which dependency is failing (first 5 minutes) |
| S04 | test | 0.000 | 0.000 | people are getting logged out in the middle of checkout this morning | PM-2026-08 / Overview; PM-2024-11 / Summary; RB-001 / Escalation; PM-2024-11 / Action items; PM-2024-11 / Overview |
| S05 | dev | 0.000 | 0.000 | order confirmation emails are arriving half an hour late | PM-2025-06 / Overview; RB-005 / Customer impact; PM-2025-06 / Root causes; PM-2025-06 / Timeline (CEST); PM-2025-06 / Summary |
| S07 | dev | 0.000 | 0.000 | the browser shows a security warning when opening our homepage | PM-2025-02 / Overview; POL-SEVERITY / Escalation rules; PM-2025-02 / Action items; PM-2025-02 / Timeline (CET); RB-007 / Overview |
| S08 | test | 0.500 | 1.000 | search results show old prices but checkout charges the new price | PM-2026-03 / Overview; PM-2026-03 / Action items; SVC-SEARCH / Degradation modes; PM-2026-03 / Summary; PM-2026-03 / Mitigation |
| S09 | dev | 0.000 | 0.000 | product search returns partial results and some queries fail completely | SVC-SEARCH / Degradation modes; PM-2026-03 / Mitigation; PM-2026-03 / Summary; RB-006 / Mitigate; SVC-SEARCH / Overview |
| S10 | test | 0.500 | 0.500 | checkout pods keep restarting with exit code 137 | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-008 / Diagnose; SVC-CHECKOUT / Dependencies; SVC-CHECKOUT / Architecture; RB-008 / Verify |
| S11 | dev | 0.000 | 0.000 | the error rate jumped right after we shipped a new checkout version | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Escalation; RB-001 / Symptoms; RB-001 / Overview; SVC-CHECKOUT / Dependencies |
| I02 | dev | 0.500 | 1.000 | PgBouncerClientsWaiting | RB-003 / Overview; RB-003 / Verify; RB-003 / Mitigate; RB-003 / Escalation; RB-003 / Diagnose |
| I03 | test | 0.500 | 0.500 | pq: sorry, too many clients already | RB-003 / Overview; RB-003 / Verify; RB-003 / Mitigate; PM-2025-06 / Root causes; RB-003 / Diagnose |
| I04 | dev | 0.500 | 0.500 | kid not found | PM-2026-08 / Root causes; RB-007 / Overview; PM-2026-08 / Action items; PM-2026-08 / Summary; PM-2026-08 / Overview |
| I07 | test | 0.500 | 0.500 | checkout.degraded-mode | RB-001 / Mitigation; RB-001 / Escalation; RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Verification; PM-2025-04 / Summary |
| T01 | dev | 0.500 | 0.500 | pgbouncr pool maxd, chekout erroring | RB-003 / Diagnose; RB-003 / Verify; PM-2024-11 / Timeline (CET); SVC-DATASTORES / PgBouncer; RB-003 / Overview |
| T05 | dev | 0.500 | 1.000 | pods oom crashloopin | RB-008 / Overview; RB-008 / Diagnose; RB-008 / Verify; RB-008 / Mitigate; PM-2024-11 / Summary |
| T09 | dev | 0.500 | 1.000 | cert expird on the cdn again?? | RB-009 / Prevention; RB-009 / Certificate inventory; PM-2025-02 / Summary; RB-009 / Mitigate; PM-2025-02 / Action items |
| T10 | test | 0.500 | 1.000 | who do i page for a sev1 | POL-SEVERITY / Escalation rules; POL-SEVERITY / Severity levels; POL-POSTMORTEM / When a postmortem is required; POL-SEVERITY / Roles; POL-POSTMORTEM / Action items |
| T11 | dev | 0.000 | 0.000 | can i push to prod friday arvo | POL-PEAK-READINESS / Black Friday 2026 specifics; PM-2024-11 / Summary; POL-PEAK-READINESS / Overview; PM-2024-11 / Root cause; PM-2024-11 / What went wrong |
| T12 | test | 0.000 | 0.000 | pm deadline after a sev1? | POL-POSTMORTEM / Action items; POL-POSTMORTEM / When a postmortem is required; POL-SEVERITY / Escalation rules; PM-2025-04 / Overview; PM-2024-11 / Overview |
| T14 | test | 0.000 | 1.000 | chkout 5xx spike, triage? | RB-001 / Overview; RB-001 / Escalation; RB-001 / Verification; RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Symptoms |
| T15 | dev | 0.000 | 0.000 | bf pgb pool size this yr | SVC-DATASTORES / PgBouncer; PM-2024-11 / Timeline (CET); PM-2024-11 / Root cause; RB-003 / Diagnose; PM-2024-11 / Action items |
| M01 | test | 0.000 | 0.000 | What changed in the PSP failover procedure after the April 2025 Stripe incident, and why? | RB-002 / Failback; PM-2025-04 / Action items; RB-002 / When to fail over; PM-2025-04 / Summary; RB-002 / Partial failover |
| M03 | test | 0.500 | 0.500 | How many PgBouncer replicas can run at pool size 120 without exceeding the database connection limit? | RB-003 / Mitigate; SVC-DATASTORES / PgBouncer; RB-003 / Diagnose; RB-003 / Overview; PM-2024-11 / Timeline (CET) |
| M04 | dev | 0.000 | 0.500 | What prevents duplicate notification emails today, and which incident caused it to be added? | PM-2025-06 / Timeline (CEST); PM-2025-06 / Root causes; PM-2025-06 / Summary; SVC-IDENTITY-NOTIF / notification-service; RB-005 / Verify |
| M05 | test | 0.000 | 0.500 | How is the CDN certificate monitored now, and who owns its renewal? | PM-2025-02 / Summary; RB-009 / Mitigate; RB-009 / Certificate inventory; PM-2025-02 / Root cause; RB-009 / Prevention |
| M08 | dev | 0.500 | 1.000 | Which JWKS safeguards were added after the August 2026 outage, and how is the pre-publication window supposed to work? | PM-2026-08 / Summary; RB-007 / Related; PM-2026-08 / Action items; SVC-IDENTITY-NOTIF / auth-service; RB-007 / Mitigate |
| M09 | test | 0.000 | 0.500 | What must be verified for PgBouncer and orders-db before a big marketing campaign? | RB-003 / Verify; RB-003 / Mitigate; RB-003 / Overview; RB-003 / Diagnose; SVC-DATASTORES / PgBouncer |
| M10 | dev | 0.000 | 0.000 | A SEV1 checkout outage has lasted over an hour. Who do I inform, and what does a minute of downtime cost us? | PM-2024-11 / Overview; RB-001 / Escalation; POL-SEVERITY / Severity levels; SVC-CHECKOUT / Dependencies; PM-2024-11 / Timeline (CET) |
| F01 | test | 0.667 | 1.000 | and how do I undo it once Stripe is healthy? → *undo psp failover percentage 100 true  Adyen* | PM-2025-04 / Action items; RB-002 / Failback; PM-2025-04 / Root causes; RB-002 / Failover procedure; PM-2025-04 / Timeline (CEST) |
| F04 | dev | 0.000 | 0.000 | only checkout-api is failing, the others are fine → *checkout-api 401 errors* | RB-001 / Triage: find which dependency is failing (first 5 minutes); SVC-CHECKOUT / Dependencies; RB-007 / Verify; RB-001 / Escalation; PM-2026-08 / Overview |
| F07 | test | 0.000 | 0.000 | where are the credentials for the portal? → *where are the credentials for the portal www.shopwave.com* | PM-2025-02 / Overview; PM-2025-02 / Action items; PM-2025-02 / Timeline (CET); PM-2025-02 / Root cause; RB-009 / Certificate inventory |

**Paired bootstrap vs `baseline`** (recall@3, test split, n=32, 10,000 resamples)

| baseline | new | abs. diff | rel. diff | 95% CI of diff | questions better / worse |
|---|---|---|---|---|---|
| 0.625 | 0.646 | +0.021 | +3.3% | [-0.104, +0.146] | 3 / 3 |
