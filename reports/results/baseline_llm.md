### Run `baseline_llm` (2026-12-14T07:52:27+00:00)

Config: `retrieval_strategy=dense`, `embedding_model=BAAI/bge-small-en-v1.5`, `top_k=5`, `min_score=0.2`, `chunk_max_chars=1200`, `chunk_overlap_chars=150`, `llm_model=gemma2:2b`, `repeats=3`, `with_llm=True`

**By split**

| split | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 | fact_recall | refusal_rate | latency p50 / p95 ms |
|---|---|---|---|---|---|---|---|---|---|
| test | 32 | 0.625 | 0.734 | 0.844 | 0.566 | 0.938 | 0.740 | 1.000 | 54.162 / 87.895 |
| dev | 33 | 0.424 | 0.636 | 0.773 | 0.449 | 0.788 | 0.616 | 1.000 | 49.925 / 89.571 |
| all | 65 | 0.523 | 0.685 | 0.808 | 0.507 | 0.862 | 0.677 | 1.000 | 51.379 / 104.427 |

**By category (dev + test)**

| category | n_in_scope | recall@3 | recall@5 | recall@10 | mrr@5 | doc_hit@5 | fact_recall | refusal_rate |
|---|---|---|---|---|---|---|---|---|
| symptom | 15 | 0.400 | 0.500 | 0.667 | 0.411 | 0.733 | 0.533 | - |
| identifier | 15 | 0.600 | 0.667 | 0.767 | 0.656 | 0.933 | 0.511 | - |
| typo_slang | 15 | 0.533 | 0.867 | 0.933 | 0.413 | 0.867 | 0.867 | - |
| multi_doc | 10 | 0.500 | 0.600 | 0.800 | 0.562 | 0.900 | 0.733 | - |
| follow_up | 10 | 0.600 | 0.800 | 0.900 | 0.513 | 0.900 | 0.800 | - |
| out_of_scope | 0 | - | - | - | - | - | - | 1.000 |

**Questions with Recall@3 < 1** (39)

| id | split | recall@3 | recall@5 | question | top-5 retrieved |
|---|---|---|---|---|---|
| S01 | dev | 0.500 | 1.000 | card payments failing for almost half the customers, PSP timeouts on the dashboard, what should I do | RB-002 / When to fail over; RB-002 / Failback; SVC-PAYMENTS / SLOs and alerts; RB-002 / Failover procedure; RB-002 / Overview |
| S02 | test | 0.000 | 0.000 | customers say the payment page shows 'Something went wrong, your card was not charged' | RB-001 / Symptoms; RB-002 / When to fail over; RB-002 / Known limitations; PM-2025-04 / Timeline (CEST); PM-2025-04 / Overview |
| S03 | dev | 0.000 | 0.000 | orders are timing out at checkout and the database seems to refuse new connections | RB-003 / Verify; RB-003 / Overview; SVC-CHECKOUT / Dependencies; RB-003 / Escalation; RB-001 / Triage: find which dependency is failing (first 5 minutes) |
| S04 | test | 0.000 | 0.000 | people are getting logged out in the middle of checkout this morning | PM-2026-08 / Overview; PM-2024-11 / Summary; PM-2024-11 / Overview; PM-2024-11 / Timeline (CET); PM-2024-11 / What went well |
| S05 | dev | 0.000 | 0.000 | order confirmation emails are arriving half an hour late | PM-2025-06 / Root causes; PM-2025-06 / Overview; PM-2025-06 / Timeline (CEST); PM-2025-06 / Action items; PM-2025-06 / Summary |
| S07 | dev | 0.000 | 0.000 | the browser shows a security warning when opening our homepage | RB-007 / Overview; RB-007 / Related; PM-2026-08 / Overview; PM-2026-08 / Root causes; RB-007 / Most likely cause: signing key rotation |
| S08 | test | 0.500 | 1.000 | search results show old prices but checkout charges the new price | PM-2026-03 / Overview; PM-2026-03 / Action items; PM-2026-03 / Summary; PM-2026-03 / Mitigation; SVC-SEARCH / Degradation modes |
| S09 | dev | 0.000 | 0.000 | product search returns partial results and some queries fail completely | SVC-SEARCH / Degradation modes; RB-006 / Mitigate; PM-2026-03 / Summary; PM-2026-03 / Mitigation; SVC-SEARCH / Overview |
| S10 | test | 0.500 | 0.500 | checkout pods keep restarting with exit code 137 | RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-008 / Diagnose; RB-001 / Mitigation; RB-001 / Escalation; SVC-CHECKOUT / Dependencies |
| S11 | dev | 0.000 | 0.000 | the error rate jumped right after we shipped a new checkout version | RB-001 / Mitigation; RB-001 / Escalation; RB-001 / Symptoms; RB-001 / Triage: find which dependency is failing (first 5 minutes); RB-001 / Verification |
| S13 | dev | 0.500 | 1.000 | we see a wave of do_not_honor card declines, should we switch to the backup PSP? | SVC-PAYMENTS / SLOs and alerts; PM-2025-04 / Action items; PM-2025-04 / Summary; RB-002 / When to fail over; PM-2025-04 / Timeline (CEST) |
| I02 | dev | 0.500 | 1.000 | PgBouncerClientsWaiting | RB-003 / Overview; RB-003 / Mitigate; RB-003 / Verify; RB-003 / Diagnose; RB-003 / Escalation |
| I03 | test | 0.500 | 0.500 | pq: sorry, too many clients already | RB-003 / Overview; RB-003 / Verify; PM-2024-11 / Timeline (CET); RB-003 / Mitigate; PM-2025-06 / Action items |
| I04 | dev | 0.000 | 0.000 | kid not found | PM-2026-08 / Root causes; PM-2026-08 / Action items; PM-2026-08 / Overview; PM-2025-02 / Overview; PM-2026-08 / Summary |
| I06 | dev | 0.000 | 0.000 | OUT_OF_STOCK_UNKNOWN | RB-001 / Mitigation; PM-2024-11 / What went well; PM-2024-11 / Overview; PM-2026-03 / Action items; PM-2024-11 / Timeline (CET) |
| I07 | test | 0.500 | 0.500 | checkout.degraded-mode | RB-001 / Mitigation; PM-2025-04 / Summary; SVC-CHECKOUT / Dependencies; PM-2025-04 / Overview; PM-2025-04 / Timeline (CEST) |
| I12 | dev | 0.500 | 1.000 | CatalogIndexLagHigh | SVC-SEARCH / Architecture; SVC-SEARCH / Overview; PM-2026-03 / Detection gap; SVC-SEARCH / SLOs; RB-006 / Verify |
| I13 | test | 0.000 | 0.000 | max.poll.interval.ms exceeded | RB-003 / Overview; PM-2025-06 / Root causes; POL-PEAK-READINESS / Capacity; SVC-DATASTORES / PgBouncer; POL-PEAK-READINESS / Operations |
| I15 | test | 0.000 | 0.000 | notifications.email.dlq | PM-2025-06 / Timeline (CEST); RB-005 / Overview; PM-2025-06 / Action items; PM-2025-06 / Root causes; PM-2025-06 / Summary |
| T01 | dev | 0.500 | 1.000 | pgbouncr pool maxd, chekout erroring | RB-003 / Verify; RB-003 / Overview; RB-003 / Diagnose; RB-003 / Mitigate; RB-003 / Escalation |
| T03 | dev | 0.000 | 1.000 | es clstr red wat do | RB-006 / Overview; RB-006 / Verify; RB-006 / Mitigate; RB-006 / Diagnose; RB-004 / Overview |
| T05 | dev | 0.500 | 1.000 | pods oom crashloopin | RB-008 / Overview; RB-008 / Mitigate; RB-008 / Verify; RB-008 / Diagnose; PM-2024-11 / Timeline (CET) |
| T07 | dev | 0.000 | 1.000 | redis evictons thru the roof, big keys? | RB-004 / Why it matters; RB-004 / Overview; RB-004 / Mitigate; RB-004 / Diagnose; RB-004 / Verify |
| T09 | dev | 0.500 | 1.000 | cert expird on the cdn again?? | PM-2025-02 / Summary; RB-009 / Prevention; RB-009 / Mitigate; RB-009 / Certificate inventory; RB-009 / Overview |
| T10 | test | 0.500 | 1.000 | who do i page for a sev1 | POL-SEVERITY / Escalation rules; POL-SEVERITY / Severity levels; POL-POSTMORTEM / When a postmortem is required; POL-SEVERITY / Roles; POL-POSTMORTEM / Action items |
| T11 | dev | 0.000 | 0.000 | can i push to prod friday arvo | POL-PEAK-READINESS / Black Friday 2026 specifics; POL-PEAK-READINESS / Operations; POL-PEAK-READINESS / Overview; POL-PEAK-READINESS / Load testing; PM-2024-11 / Root cause |
| T12 | test | 0.000 | 1.000 | pm deadline after a sev1? | POL-POSTMORTEM / Action items; POL-SEVERITY / Escalation rules; POL-POSTMORTEM / When a postmortem is required; POL-SEVERITY / Severity levels; POL-POSTMORTEM / Timeline |
| T15 | dev | 0.000 | 0.000 | bf pgb pool size this yr | PM-2024-11 / Root cause; PM-2024-11 / Timeline (CET); PM-2024-11 / Action items; SVC-DATASTORES / PgBouncer; RB-003 / Diagnose |
| M01 | test | 0.000 | 0.500 | What changed in the PSP failover procedure after the April 2025 Stripe incident, and why? | PM-2025-04 / Summary; PM-2025-04 / Timeline (CEST); RB-002 / Failback; PM-2025-04 / Action items; PM-2025-04 / Root causes |
| M03 | test | 0.500 | 0.500 | How many PgBouncer replicas can run at pool size 120 without exceeding the database connection limit? | RB-003 / Mitigate; SVC-DATASTORES / PgBouncer; RB-003 / Diagnose; RB-003 / Overview; POL-PEAK-READINESS / Capacity |
| M04 | dev | 0.000 | 0.500 | What prevents duplicate notification emails today, and which incident caused it to be added? | PM-2025-06 / Root causes; PM-2025-06 / Timeline (CEST); PM-2025-06 / Summary; PM-2025-06 / Action items; PM-2025-06 / Overview |
| M05 | test | 0.500 | 0.500 | How is the CDN certificate monitored now, and who owns its renewal? | PM-2025-02 / Summary; RB-009 / Prevention; RB-009 / Mitigate; PM-2025-02 / Root cause; RB-009 / Certificate inventory |
| M08 | dev | 0.500 | 0.500 | Which JWKS safeguards were added after the August 2026 outage, and how is the pre-publication window supposed to work? | PM-2026-08 / Summary; RB-007 / Related; PM-2026-08 / Action items; PM-2026-08 / Timeline (UTC); PM-2026-08 / Overview |
| M09 | test | 0.500 | 0.500 | What must be verified for PgBouncer and orders-db before a big marketing campaign? | RB-003 / Mitigate; RB-003 / Verify; POL-PEAK-READINESS / Capacity; POL-PEAK-READINESS / Black Friday 2026 specifics; POL-PEAK-READINESS / Overview |
| M10 | dev | 0.000 | 0.000 | A SEV1 checkout outage has lasted over an hour. Who do I inform, and what does a minute of downtime cost us? | RB-001 / Escalation; PM-2024-11 / Overview; PM-2025-04 / Overview; PM-2024-11 / Timeline (CET); PM-2024-11 / Summary |
| F01 | test | 0.000 | 1.000 | and how do I undo it once Stripe is healthy? → *undo psp failover percentage 100 true  Adyen* | PM-2025-04 / Summary; PM-2025-04 / Root causes; PM-2025-04 / Action items; PM-2025-04 / Timeline (CEST); RB-002 / Failback |
| F04 | dev | 0.000 | 0.000 | only checkout-api is failing, the others are fine → *checkout-api 401 errors* | RB-007 / Related; RB-007 / Verify; RB-007 / Overview; SVC-CHECKOUT / Dependencies; PM-2026-08 / Overview |
| F07 | test | 0.000 | 0.000 | where are the credentials for the portal? → *where are the credentials for the portal www.shopwave.com* | PM-2025-02 / Action items; PM-2025-02 / Overview; SVC-CHECKOUT / Overview; PM-2025-02 / Timeline (CET); SVC-PAYMENTS / Overview |
| F08 | dev | 0.000 | 1.000 | what were the action items? → *PgBouncer pool capacity issues during Black Friday 2024 outage action items* | PM-2024-11 / Root cause; PM-2024-11 / What went wrong; PM-2024-11 / Timeline (CET); PM-2024-11 / Action items; PM-2024-11 / Summary |
