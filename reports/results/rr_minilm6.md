### Run `rr_minilm6` (2026-12-14T07:26:14+00:00)

Config: `retrieval_strategy=hybrid`, `embedding_model=BAAI/bge-small-en-v1.5`, `top_k=5`, `min_score=0.2`, `chunk_max_chars=1200`, `chunk_overlap_chars=150`, `llm_model=gemma2:2b`, `repeats=3`, `with_llm=False`, `reuse_queries=baseline.json`, `rerank_model=Xenova/ms-marco-MiniLM-L-6-v2`, `rerank_candidates=20`, `hybrid_candidates=20`, `rrf_k=60`

**By split**

| split | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 | latency p50 / p95 ms |
|---|---|---|---|---|---|---|---|
| test | 32 | 0.688 | 0.797 | 0.859 | 0.593 | 0.938 | 1076.113 / 1217.934 |
| dev | 33 | 0.621 | 0.758 | 0.818 | 0.708 | 0.909 | 1102.047 / 1209.649 |
| all | 65 | 0.654 | 0.777 | 0.838 | 0.651 | 0.923 | 1076.113 / 1217.934 |

**By category (dev + test)**

| category | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 |
|---|---|---|---|---|---|---|
| symptom | 15 | 0.500 | 0.533 | 0.567 | 0.500 | 0.800 |
| identifier | 15 | 0.867 | 1.000 | 1.000 | 0.947 | 1.000 |
| typo_slang | 15 | 0.600 | 0.800 | 0.867 | 0.574 | 0.867 |
| multi_doc | 10 | 0.450 | 0.700 | 0.950 | 0.592 | 1.000 |
| follow_up | 10 | 0.850 | 0.850 | 0.850 | 0.611 | 1.000 |
| out_of_scope | 0 | - | - | - | - | - |

**Questions with Recall@3 < 1** (30)

| id | split | recall@3 | recall@5 | question | top-5 retrieved |
|---|---|---|---|---|---|
| S01 | dev | 0.500 | 1.000 | card payments failing for almost half the customers, PSP timeouts on the dashboard, what should I do | RB-002 / When to fail over; SVC-PAYMENTS / SLOs and alerts; RB-002 / Known limitations; RB-002 / Failback; RB-002 / Failover procedure |
| S02 | test | 0.000 | 0.000 | customers say the payment page shows 'Something went wrong, your card was not charged' | RB-001 / Symptoms; PM-2024-11 / What went well; RB-002 / Known limitations; RB-002 / When to fail over; SVC-PAYMENTS / SLOs and alerts |
| S03 | dev | 0.000 | 0.000 | orders are timing out at checkout and the database seems to refuse new connections | RB-003 / Overview; SVC-CHECKOUT / Architecture; RB-001 / Triage: find which dependency is failing (first 5 minutes); SVC-CHECKOUT / Dependencies; RB-003 / Verify |
| S04 | test | 0.000 | 0.000 | people are getting logged out in the middle of checkout this morning | PM-2026-08 / Overview; PM-2024-11 / Summary; PM-2024-11 / Overview; PM-2024-11 / Timeline (CET); PM-2024-11 / What went wrong |
| S05 | dev | 0.000 | 0.000 | order confirmation emails are arriving half an hour late | RB-005 / Customer impact; SVC-IDENTITY-NOTIF / notification-service; PM-2025-06 / Overview; PM-2025-06 / Summary; PM-2025-06 / Timeline (CEST) |
| S07 | dev | 0.000 | 0.000 | the browser shows a security warning when opening our homepage | PM-2025-02 / Timeline (CET); PM-2025-02 / Overview; POL-SEVERITY / Escalation rules; POL-CHANGE / Emergency changes; SVC-PAYMENTS / Architecture |
| S09 | dev | 0.500 | 0.500 | product search returns partial results and some queries fail completely | RB-006 / Overview; RB-002 / Partial failover; PM-2026-03 / Mitigation; SVC-SEARCH / Degradation modes; RB-006 / Mitigate |
| S10 | test | 0.500 | 0.500 | checkout pods keep restarting with exit code 137 | RB-008 / Diagnose; RB-007 / Mitigate; PM-2024-11 / Timeline (CET); PM-2026-08 / Timeline (UTC); RB-001 / Triage: find which dependency is failing (first 5 minutes) |
| S11 | dev | 0.000 | 0.000 | the error rate jumped right after we shipped a new checkout version | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Verification; RB-001 / Overview; SVC-CHECKOUT / SLOs; RB-001 / Escalation |
| I02 | dev | 0.500 | 1.000 | PgBouncerClientsWaiting | RB-003 / Overview; PM-2024-11 / Action items; PM-2024-11 / Timeline (CET); RB-003 / Mitigate; RB-003 / Diagnose |
| I04 | dev | 0.500 | 1.000 | kid not found | RB-007 / Overview; PM-2026-08 / Root causes; RB-007 / Mitigate; PM-2026-08 / Summary; RB-007 / Most likely cause: signing key rotation |
| I15 | test | 0.000 | 1.000 | notifications.email.dlq | SVC-IDENTITY-NOTIF / notification-service; RB-005 / Overview; PM-2025-06 / Summary; PM-2025-06 / Timeline (CEST); RB-005 / Mitigate |
| T01 | dev | 0.000 | 0.500 | pgbouncr pool maxd, chekout erroring | PM-2024-11 / Timeline (CET); PM-2024-11 / Summary; RB-003 / Overview; RB-003 / Mitigate; SVC-DATASTORES / PgBouncer |
| T04 | test | 0.500 | 1.000 | 401s everywhere after key rotaton | RB-007 / Most likely cause: signing key rotation; PM-2026-08 / Timeline (UTC); PM-2026-08 / Overview; RB-007 / Mitigate; RB-007 / Diagnose |
| T05 | dev | 0.500 | 1.000 | pods oom crashloopin | RB-008 / Diagnose; RB-008 / Overview; RB-008 / Verify; RB-008 / Mitigate; PM-2024-11 / Summary |
| T09 | dev | 0.500 | 1.000 | cert expird on the cdn again?? | RB-009 / Prevention; RB-009 / Certificate inventory; PM-2025-02 / Summary; RB-009 / Mitigate; PM-2025-02 / Action items |
| T10 | test | 0.500 | 0.500 | who do i page for a sev1 | POL-SEVERITY / Escalation rules; POL-SEVERITY / Roles; POL-SEVERITY / How to declare an incident; RB-001 / Escalation; POL-POSTMORTEM / Action items |
| T11 | dev | 0.000 | 0.000 | can i push to prod friday arvo | RB-010 / Fast rollback (during an incident); RB-008 / Overview; RB-006 / Mitigate; PM-2024-11 / Action items; PM-2024-11 / Timeline (CET) |
| T12 | test | 0.000 | 0.000 | pm deadline after a sev1? | PM-2026-08 / Timeline (UTC); PM-2026-08 / Overview; PM-2025-04 / Overview; PM-2024-11 / Timeline (CET); PM-2024-11 / Overview |
| T15 | dev | 0.000 | 1.000 | bf pgb pool size this yr | PM-2024-11 / Timeline (CET); SVC-DATASTORES / PgBouncer; PM-2024-11 / Summary; PM-2024-11 / Action items; POL-PEAK-READINESS / Black Friday 2026 specifics |
| M01 | test | 0.500 | 1.000 | What changed in the PSP failover procedure after the April 2025 Stripe incident, and why? | PM-2025-04 / Summary; PM-2025-04 / Root causes; PM-2025-04 / Timeline (CEST); RB-002 / Failover procedure; PM-2025-04 / Overview |
| M03 | test | 0.000 | 0.500 | How many PgBouncer replicas can run at pool size 120 without exceeding the database connection limit? | SVC-DATASTORES / PgBouncer; PM-2024-11 / Action items; PM-2024-11 / Summary; RB-003 / Mitigate; RB-003 / Diagnose |
| M04 | dev | 0.000 | 0.500 | What prevents duplicate notification emails today, and which incident caused it to be added? | PM-2025-06 / Summary; PM-2025-06 / Root causes; PM-2025-06 / Timeline (CEST); SVC-IDENTITY-NOTIF / notification-service; RB-005 / Verify |
| M05 | test | 0.000 | 0.500 | How is the CDN certificate monitored now, and who owns its renewal? | PM-2025-02 / Summary; RB-009 / Certificate inventory; PM-2025-02 / Root cause; RB-009 / Prevention; RB-009 / Mitigate |
| M07 | test | 0.500 | 1.000 | During the holiday change freeze, who must approve rolling back a feature flag during an incident? | POL-CHANGE / Emergency changes; POL-SEVERITY / Roles; RB-010 / Feature flags instead of rollback; POL-CHANGE / Change freezes; RB-001 / Mitigation |
| M08 | dev | 0.500 | 0.500 | Which JWKS safeguards were added after the August 2026 outage, and how is the pre-publication window supposed to work? | PM-2026-08 / Summary; RB-007 / Related; PM-2026-08 / Action items; PM-2026-08 / Timeline (UTC); PM-2026-08 / Root causes |
| M09 | test | 0.500 | 0.500 | What must be verified for PgBouncer and orders-db before a big marketing campaign? | RB-003 / Verify; SVC-DATASTORES / orders-db (PostgreSQL); SVC-DATASTORES / PgBouncer; RB-003 / Diagnose; RB-003 / Overview |
| M10 | dev | 0.500 | 0.500 | A SEV1 checkout outage has lasted over an hour. Who do I inform, and what does a minute of downtime cost us? | SVC-CHECKOUT / Overview; PM-2024-11 / Overview; POL-SEVERITY / Severity levels; SVC-CHECKOUT / SLOs; PM-2024-11 / Timeline (CET) |
| F04 | dev | 0.500 | 0.500 | only checkout-api is failing, the others are fine → *checkout-api 401 errors* | RB-007 / Mitigate; SVC-CHECKOUT / Dependencies; RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Symptoms; RB-001 / Overview |
| F07 | test | 0.000 | 0.000 | where are the credentials for the portal? → *where are the credentials for the portal www.shopwave.com* | RB-009 / Diagnose; PM-2025-02 / Action items; PM-2025-02 / Timeline (CET); PM-2025-02 / Overview; RB-009 / Certificate inventory |

**Paired bootstrap vs `baseline`** (recall@3, test split, n=32, 10,000 resamples)

| baseline | new | abs. diff | rel. diff | 95% CI of diff | questions better / worse |
|---|---|---|---|---|---|
| 0.625 | 0.688 | +0.062 | +10.0% | [-0.047, +0.188] | 6 / 4 |
