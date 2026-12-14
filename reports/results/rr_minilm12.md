### Run `rr_minilm12` (2026-12-14T07:30:20+00:00)

Config: `retrieval_strategy=hybrid`, `embedding_model=BAAI/bge-small-en-v1.5`, `top_k=5`, `min_score=0.2`, `chunk_max_chars=1200`, `chunk_overlap_chars=150`, `llm_model=gemma2:2b`, `repeats=3`, `with_llm=False`, `reuse_queries=baseline.json`, `rerank_model=Xenova/ms-marco-MiniLM-L-12-v2`, `rerank_candidates=20`, `hybrid_candidates=20`, `rrf_k=60`

**By split**

| split | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 | latency p50 / p95 ms |
|---|---|---|---|---|---|---|---|
| test | 32 | 0.703 | 0.812 | 0.891 | 0.584 | 0.938 | 1977.288 / 2330.183 |
| dev | 33 | 0.652 | 0.727 | 0.833 | 0.689 | 0.879 | 2146.699 / 2437.893 |
| all | 65 | 0.677 | 0.769 | 0.862 | 0.638 | 0.908 | 2083.133 / 2437.893 |

**By category (dev + test)**

| category | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 |
|---|---|---|---|---|---|---|
| symptom | 15 | 0.500 | 0.533 | 0.633 | 0.533 | 0.800 |
| identifier | 15 | 0.933 | 0.967 | 1.000 | 0.889 | 1.000 |
| typo_slang | 15 | 0.600 | 0.767 | 0.867 | 0.539 | 0.800 |
| multi_doc | 10 | 0.600 | 0.750 | 0.950 | 0.600 | 1.000 |
| follow_up | 10 | 0.750 | 0.850 | 0.900 | 0.603 | 1.000 |
| out_of_scope | 0 | - | - | - | - | - |

**Questions with Recall@3 < 1** (28)

| id | split | recall@3 | recall@5 | question | top-5 retrieved |
|---|---|---|---|---|---|
| S01 | dev | 0.500 | 1.000 | card payments failing for almost half the customers, PSP timeouts on the dashboard, what should I do | RB-002 / When to fail over; RB-002 / Known limitations; RB-002 / Failback; SVC-PAYMENTS / SLOs and alerts; RB-002 / Failover procedure |
| S02 | test | 0.000 | 0.000 | customers say the payment page shows 'Something went wrong, your card was not charged' | RB-001 / Symptoms; RB-002 / Known limitations; PM-2024-11 / What went well; RB-002 / When to fail over; PM-2025-04 / Overview |
| S03 | dev | 0.000 | 0.000 | orders are timing out at checkout and the database seems to refuse new connections | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-003 / Overview; SVC-CHECKOUT / Architecture; SVC-CHECKOUT / Dependencies; RB-003 / Verify |
| S04 | test | 0.000 | 0.000 | people are getting logged out in the middle of checkout this morning | PM-2026-08 / Overview; PM-2024-11 / Overview; PM-2024-11 / Summary; PM-2024-11 / Timeline (CET); PM-2026-08 / Timeline (UTC) |
| S05 | dev | 0.000 | 0.000 | order confirmation emails are arriving half an hour late | RB-005 / Customer impact; SVC-IDENTITY-NOTIF / notification-service; PM-2025-06 / Overview; PM-2025-06 / Summary; PM-2025-06 / Root causes |
| S07 | dev | 0.000 | 0.000 | the browser shows a security warning when opening our homepage | PM-2025-02 / Timeline (CET); PM-2025-02 / Overview; POL-SEVERITY / Escalation rules; POL-CHANGE / Emergency changes; SVC-PAYMENTS / Architecture |
| S09 | dev | 0.500 | 0.500 | product search returns partial results and some queries fail completely | RB-006 / Overview; PM-2026-03 / Mitigation; RB-002 / Partial failover; SVC-SEARCH / Degradation modes; PM-2026-08 / Overview |
| S10 | test | 0.500 | 0.500 | checkout pods keep restarting with exit code 137 | RB-008 / Diagnose; PM-2024-11 / Timeline (CET); PM-2026-08 / Timeline (UTC); RB-008 / Verify; RB-007 / Mitigate |
| S11 | dev | 0.000 | 0.000 | the error rate jumped right after we shipped a new checkout version | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Verification; RB-001 / Overview; RB-001 / Escalation; PM-2026-08 / Timeline (UTC) |
| I02 | dev | 0.500 | 1.000 | PgBouncerClientsWaiting | RB-003 / Overview; PM-2024-11 / Action items; PM-2024-11 / Timeline (CET); RB-003 / Mitigate; RB-003 / Diagnose |
| I04 | dev | 0.500 | 0.500 | kid not found | RB-007 / Overview; PM-2026-08 / Root causes; RB-007 / Mitigate; PM-2026-08 / Summary; PM-2026-08 / Action items |
| T01 | dev | 0.000 | 0.500 | pgbouncr pool maxd, chekout erroring | PM-2024-11 / Timeline (CET); PM-2024-11 / Summary; RB-003 / Overview; RB-003 / Mitigate; RB-003 / Verify |
| T04 | test | 0.500 | 1.000 | 401s everywhere after key rotaton | PM-2026-08 / Overview; RB-007 / Most likely cause: signing key rotation; PM-2026-08 / Timeline (UTC); RB-007 / Mitigate; RB-007 / Diagnose |
| T05 | dev | 0.500 | 1.000 | pods oom crashloopin | RB-008 / Overview; RB-008 / Diagnose; RB-008 / Verify; RB-008 / Mitigate; PM-2024-11 / Timeline (CET) |
| T09 | dev | 0.500 | 1.000 | cert expird on the cdn again?? | RB-009 / Certificate inventory; PM-2025-02 / Summary; RB-009 / Prevention; RB-009 / Mitigate; PM-2025-02 / Timeline (CET) |
| T10 | test | 0.500 | 1.000 | who do i page for a sev1 | POL-SEVERITY / Escalation rules; POL-SEVERITY / How to declare an incident; POL-SEVERITY / Roles; RB-001 / Escalation; POL-SEVERITY / Severity levels |
| T11 | dev | 0.000 | 0.000 | can i push to prod friday arvo | RB-010 / Fast rollback (during an incident); RB-008 / Overview; RB-006 / Mitigate; PM-2024-11 / Summary; PM-2024-11 / Timeline (CET) |
| T12 | test | 0.000 | 0.000 | pm deadline after a sev1? | PM-2026-08 / Timeline (UTC); PM-2026-08 / Overview; PM-2025-04 / Overview; PM-2024-11 / Timeline (CET); PM-2024-11 / Overview |
| T15 | dev | 0.000 | 0.000 | bf pgb pool size this yr | PM-2024-11 / Timeline (CET); PM-2024-11 / Action items; SVC-DATASTORES / PgBouncer; RB-003 / Diagnose; PM-2024-11 / Summary |
| M03 | test | 0.000 | 0.500 | How many PgBouncer replicas can run at pool size 120 without exceeding the database connection limit? | PM-2024-11 / Action items; SVC-DATASTORES / PgBouncer; PM-2024-11 / Summary; RB-003 / Mitigate; PM-2024-11 / Timeline (CET) |
| M04 | dev | 0.500 | 0.500 | What prevents duplicate notification emails today, and which incident caused it to be added? | PM-2025-06 / Summary; PM-2025-06 / Root causes; SVC-IDENTITY-NOTIF / notification-service; PM-2025-06 / Timeline (CEST); RB-005 / Verify |
| M05 | test | 0.000 | 0.500 | How is the CDN certificate monitored now, and who owns its renewal? | PM-2025-02 / Summary; RB-009 / Certificate inventory; PM-2025-02 / Root cause; RB-009 / Prevention; RB-009 / Mitigate |
| M07 | test | 0.500 | 1.000 | During the holiday change freeze, who must approve rolling back a feature flag during an incident? | POL-CHANGE / Emergency changes; POL-SEVERITY / Roles; RB-010 / Feature flags instead of rollback; RB-001 / Mitigation; POL-CHANGE / Change freezes |
| M08 | dev | 0.500 | 0.500 | Which JWKS safeguards were added after the August 2026 outage, and how is the pre-publication window supposed to work? | PM-2026-08 / Summary; RB-007 / Related; PM-2026-08 / Action items; PM-2026-08 / Root causes; PM-2026-08 / Timeline (UTC) |
| M09 | test | 0.500 | 0.500 | What must be verified for PgBouncer and orders-db before a big marketing campaign? | RB-003 / Verify; RB-003 / Diagnose; SVC-DATASTORES / PgBouncer; RB-003 / Escalation; RB-003 / Overview |
| F01 | test | 0.000 | 1.000 | and how do I undo it once Stripe is healthy? → *undo psp failover percentage 100 true  Adyen* | PM-2025-04 / Timeline (CEST); RB-002 / Failover procedure; RB-002 / When to fail over; RB-002 / Failback; RB-002 / Partial failover |
| F04 | dev | 0.500 | 0.500 | only checkout-api is failing, the others are fine → *checkout-api 401 errors* | RB-007 / Mitigate; SVC-CHECKOUT / Dependencies; RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Symptoms; RB-007 / Overview |
| F07 | test | 0.000 | 0.000 | where are the credentials for the portal? → *where are the credentials for the portal www.shopwave.com* | PM-2025-02 / Action items; PM-2025-02 / Overview; RB-009 / Diagnose; PM-2025-02 / Timeline (CET); RB-009 / Certificate inventory |

**Paired bootstrap vs `baseline`** (recall@3, test split, n=32, 10,000 resamples)

| baseline | new | abs. diff | rel. diff | 95% CI of diff | questions better / worse |
|---|---|---|---|---|---|
| 0.625 | 0.703 | +0.078 | +12.5% | [-0.047, +0.219] | 6 / 4 |
