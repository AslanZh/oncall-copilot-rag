# OnCall Copilot: Advanced RAG evaluation and improvement report

This report follows the improvement of the retrieval (RAG) subsystem of OnCall Copilot, from metric selection through baseline measurement to enhancement iterations. Sections are appended as the work progresses; earlier sections are not rewritten after the fact, so the report doubles as a log of the decisions made and when they were made.

| Part | Status |
|---|---|
| 1. Kick-off: metrics and research setup | done |
| 2. Automated measurement and baseline | done |
| 3. Enhancement iterations | 4 iterations: hybrid search, re-ranking, chunk enrichment, embeddings |
| 4. Conclusions | done |

**Summary.** Primary metric: chunk-level Context Recall@3 on a held-out test split of realistic on-call queries. Baseline 0.625; final 0.703 (**+12.5%**, not significant). **The +30% target was not reached.** Over all questions Recall@3 rose by 37% (0.523 → 0.715), and the dev split, used for selection, rose by 71%. The identifier failure class was practically eliminated (0.60 → 0.97). The analysis in Part 4 shows that the remaining gap comes from the general-domain re-ranker preferring postmortems over runbooks for symptom queries, and proposes a domain-adapted re-ranker as the next step.

---

## Part 1. Kick-off

### 1.1 System and user

OnCall Copilot answers on-call engineers' questions during production incidents, using ShopWave's runbooks, postmortems, service docs and policies (25 documents, 126 chunks). The pipeline is: query → (follow-up rewriting) → embedding → top-k vector search in PostgreSQL/pgvector → grounded prompt → LLM answer with `[DOC-ID]` citations. See the main `README.md` for the architecture.

Current configuration (offline mode, used for all measurements in this report):

| Component | Setting |
|---|---|
| Embeddings | FastEmbed `BAAI/bge-small-en-v1.5`, 384-d |
| Vector search | pgvector, cosine distance, HNSW index, top-k = 5, min score = 0.2 |
| Chunking | `##` sections, max 1200 chars, 150 overlap, contextual header |
| LLM | `gemma2:2b` via Ollama (OpenAI-compatible API), temperature 0.1 |

### 1.2 What matters for the business and the user

The user is an engineer under time pressure, often at night, with customers and revenue affected. ShopWave's own numbers (SVC-CHECKOUT) put full checkout downtime at about 18,000 EUR per minute on average and 95,000 EUR per minute at peak. So the value delivered by the assistant is **time to the correct mitigation step**. Two failure modes destroy that value:

1. **The right procedure is not found.** The engineer gets a generic or wrong answer, loses trust, and falls back to manual search. Worse, they act on a neighbouring procedure (for example failover steps when they needed failback steps).
2. **The answer contains invented commands, flags or thresholds.** In an incident this is actively dangerous.

Failure mode 2 is mostly handled by the grounding prompt (answer only from context, cite every claim, refuse otherwise). But the prompt can only work with what retrieval gives it: **if the right chunk is not in the context, no LLM can produce the right answer.** Retrieval quality is therefore the upper bound on answer quality, and it is the part of the system that the LLM cannot compensate for.

### 1.3 Candidate metrics

| Metric | Level | What it measures | Value for this system |
|---|---|---|---|
| **Context Recall@k (chunk level)** | retrieval | Share of the expected chunks (document + section) that appear in the top-k context passed to the LLM | **High.** Directly bounds answer correctness. Section-level matters: failover and failback live in the same document but are different answers |
| Hit@k (document level) | retrieval | Whether any chunk of an expected document is in the top-k | Medium. Used in the original project; too lenient, already saturated (Hit@3 = 1.0) |
| MRR (chunk level) | retrieval | How high the first relevant chunk is ranked | Medium. Matters because the LLM attends more to the top of the context, but recall comes first |
| Key-fact recall | answer | Share of critical facts (flag names, thresholds, channels) present in the answer | High, end-to-end. Noisy with a small local LLM; needs repeated runs |
| Citation rate | answer | Whether the answer cites an expected document | Medium. Trust and verifiability |
| Refusal rate on out-of-scope questions | answer | Whether the assistant says "the knowledge base doesn't cover this" instead of guessing | High as a **guardrail**: an improvement must not make the assistant hallucinate more |
| Latency (retrieval, p95) | system | Time from query to context | Guardrail: the assistant must stay usable mid-incident |

### 1.4 Selected metrics

- **Primary target metric: Context Recall@5 at chunk level**, on the new hard evaluation set (section 1.5), reported on the held-out **test** split.
  - Definition: for each in-scope question with expected chunks E, recall = |E ∩ chunks(top-5)| / |E|, where a chunk matches when both `doc_id` and section heading match. The metric is the mean over questions.
  - k = 5 because it is the production default (`TOP_K=5`): it is exactly what the LLM sees.
- **Secondary metric: answer key-fact recall**, to check that retrieval gains reach the user. Measured with 3 repeated runs, reported as mean ± standard deviation.
- **Guardrails** (must not get noticeably worse): chunk-level MRR@5, out-of-scope refusal rate, retrieval latency p95.

### 1.5 Why the original evaluation set is not enough

The original set (`data/eval/questions.jsonl`, 27 in-scope questions) gives Hit@3 = 1.0 and MRR = 0.96. Its questions are clean, complete sentences that closely paraphrase document titles. A metric at its ceiling cannot show improvement, and more importantly it does not reflect how engineers actually type during an incident. A new set, `data/eval/hard_questions.jsonl`, was written and **frozen before any change to retrieval**. It represents the operational conditions the assistant faces:

| Category | n | Example | What it stresses |
|---|---|---|---|
| `symptom` | 15 | "people are getting logged out in the middle of checkout this morning" | Describing the effect, not the cause; little word overlap with the runbook |
| `identifier` | 15 | "PaymentsPSPErrorRate firing", "pq: sorry, too many clients already" | Exact alert names, error strings and flags pasted from tools; dense embeddings are known to be weak on these |
| `typo_slang` | 15 | "pgbouncr pool maxd, chekout erroring" | Typos, abbreviations and chat shorthand |
| `multi_doc` | 10 | "Why must we never restart PgBouncer at peak, and what happened when someone did?" | Answers that need two chunks from different documents (runbook + postmortem) |
| `follow_up` | 10 | history about failover, then "and how do I undo it once Stripe is healthy?" | Questions that only make sense with the chat history |
| `out_of_scope` | 10 | "How do I fail over PayPal payments to another provider?" | Near-domain questions the knowledge base does not answer (refusal guardrail) |

Each item is labelled with the expected chunks (`doc_id` + section), the key facts an answer must contain, a category and a split. The labels were validated automatically: every expected section exists in the corpus, and every key fact occurs verbatim in an expected section.

### 1.6 Measurement validity

- **Dev/test split.** Items alternate between `dev` (38) and `test` (37), balanced across categories. Any tuning of enhancement parameters (fusion weights, candidate pool size, etc.) is done on `dev` only; the success criterion is evaluated on `test`. This guards against fitting the enhancement to the questions.
- **Noise.** Retrieval with a fixed index is deterministic, so repeated runs give identical numbers. The real uncertainty is which questions happen to be in the set, so a **paired bootstrap** over questions (10,000 resamples) is used to compute a 95% confidence interval for the difference between two configurations. LLM-based steps (follow-up rewriting, answers) are not deterministic, so they are run 3 times and reported as mean ± std.
- **Operational conditions.** Every configuration is measured per category and for k ∈ {3, 5, 10}, so it is visible where a technique helps and where it hurts.
- **Follow-ups** use the production path: the LLM rewrites the question into a standalone query before retrieval (temperature 0), exactly as the UI does.

### 1.7 Success criterion

Fixed before measuring the baseline:

> Context Recall@5 on the test split increases by **at least 30% relative** to the baseline, **and** the 95% bootstrap confidence interval of the improvement excludes zero, **and** no guardrail metric degrades by more than 5% relative.

If the baseline turns out too high for a 30% relative gain to be possible (above about 0.75), this will be stated in Part 2 and the target moved to a metric with room to improve (Recall@3 or chunk-level MRR), before any enhancement is applied.

### 1.8 Planned enhancements and hypotheses

Ordered by expected value for this system. Each one becomes a configuration switch, so baseline and enhancements are measured by the same script.

1. **Hybrid search (dense + full-text) with Reciprocal Rank Fusion.** Hypothesis: the `identifier` category (alert names, error strings, flag names) and part of `typo_slang` fail because dense embeddings blur exact tokens. PostgreSQL full-text search already runs in the same database, so this adds no new infrastructure. Already listed as a known limitation in the README.
2. **Cross-encoder re-ranking** (`BAAI/bge-reranker-base` via FastEmbed, offline) over the top-20 candidates. Hypothesis: `symptom` and `multi_doc` questions retrieve the right documents but the wrong sections; a cross-encoder reads query and chunk together and should rank the right section higher.
3. **LLM query rewriting** (multi-query or HyDE), only if 1 and 2 are not enough. More expensive: one extra LLM call per question with a small local model.

---

## Part 2. Automated measurement and baseline

### 2.1 Measurement environment

`scripts/benchmark.py` runs the whole evaluation in one command and writes `reports/results/<label>.json` (per-question details) and `reports/results/<label>.md` (the tables quoted below).

```bash
python scripts/benchmark.py --label baseline                      # retrieval metrics, ~1 min
python scripts/benchmark.py --label baseline_llm --with-llm       # + answer metrics, ~1 h on CPU
python scripts/benchmark.py --label <new> --compare reports/results/baseline.json   # + paired bootstrap
```

Operational conditions covered by every run:

| Dimension | Values |
|---|---|
| Query type | symptom, identifier, typo/slang, multi-document, follow-up (with chat history), out-of-scope |
| Context size | k = 3, 5, 10 |
| Split | dev (for tuning), test (for the success criterion), all |
| LLM non-determinism | follow-up rewriting and answer generation repeated 3 times |

Environment: Windows 10, CPU only, PostgreSQL 16 + pgvector in Docker, Ollama `gemma2:2b`.

**Noise check.** The retrieval benchmark was run twice on the unchanged system and produced identical numbers in every cell, including the follow-up category (the rewriting step runs at temperature 0). Retrieval noise is therefore zero, and the uncertainty that matters is the sampling of questions, handled by the paired bootstrap.

### 2.2 Baseline results (dense vector search only)

Run `baseline`, configuration: `bge-small-en-v1.5`, cosine top-k, `min_score=0.2`, chunks ≤ 1200 chars.

| split | n | Recall@3 | Recall@5 | Recall@10 | MRR@5 | Doc Hit@5 | latency p50 / p95 |
|---|---|---|---|---|---|---|---|
| **test** | 32 | **0.625** | 0.734 | 0.844 | 0.566 | 0.938 | 37 / 40 ms |
| dev | 33 | 0.424 | 0.636 | 0.773 | 0.449 | 0.788 | 37 / 43 ms |
| all | 65 | 0.523 | 0.685 | 0.808 | 0.507 | 0.862 | 37 / 43 ms |

| category | n | Recall@3 | Recall@5 | Recall@10 | MRR@5 |
|---|---|---|---|---|---|
| symptom | 15 | 0.400 | 0.500 | 0.667 | 0.411 |
| identifier | 15 | 0.600 | 0.667 | 0.767 | 0.656 |
| typo_slang | 15 | 0.533 | 0.867 | 0.933 | 0.413 |
| multi_doc | 10 | 0.500 | 0.600 | 0.800 | 0.562 |
| follow_up | 10 | 0.600 | 0.800 | 0.900 | 0.513 |

Answer-level baseline (key-fact recall, refusal rate): see section 2.5.

**Observations**

1. **The old metric hid the problem.** Document-level Hit@5 on the test split is 0.938, but the right *section* is in the top 5 only 73% of the time, and in the top 3 only 63%. The engineer gets "a chunk of the right runbook", often not the part with the steps they need.
2. **Exact identifiers are missed** (identifier Recall@5 = 0.67). `OUT_OF_STOCK_UNKNOWN`, `kid not found`, `notifications.email.dlq` and `max.poll.interval.ms exceeded` all score 0, even though each string occurs verbatim in the expected runbook section. A small embedding model maps such tokens to vague vectors; lexical matching would find them immediately.
3. **Symptom queries retrieve the story instead of the procedure** (symptom Recall@3 = 0.40). "Order confirmation emails are arriving half an hour late" returns five chunks of the postmortem PM-2025-06 and none of runbook RB-005. "The error rate jumped right after we shipped a new checkout version" returns five chunks of RB-001 and not the rollback runbook RB-010. The right document is usually among the candidates, but ranked too low.
4. **Multi-document questions find one half.** Most `multi_doc` misses score 0.5: the postmortem is found, the runbook or service doc that complements it is not (or the reverse).
5. **Shorthand is a ranking problem, not a vocabulary problem.** `typo_slang` reaches 0.87 at k = 5 but only 0.53 at k = 3: the right chunk is usually nearby, just not at the top. Two items fail entirely because they rely on team shorthand ("friday arvo", "bf pgb").
6. **Follow-up rewriting sometimes damages the query**, e.g. "where are the credentials for the portal?" is rewritten to "...portal www.shopwave.com", losing the DigiCert context. This is an LLM-quality issue and is out of scope for the retrieval enhancements.
7. The dev split happens to be harder than the test split (Recall@3 0.42 vs 0.63). Both are reported in every run.

### 2.3 Decision: primary metric moved to Recall@3

Taken after the baseline and **before any enhancement was implemented**.

The kick-off rule (section 1.7) was to switch metrics if the baseline exceeded about 0.75. Test Recall@5 came out at 0.734, formally below that line, but a 30% relative gain would require **0.954**. That is above even the baseline Recall@10 (0.844), so it would demand near-perfect retrieval on every test question. A target that can only be met by a perfect system does not measure improvement well.

The primary metric is therefore **Context Recall@3 on the test split**: baseline **0.625**, success threshold **≥ 0.8125** (+30%), plus the bootstrap and guardrail conditions of section 1.7.

Recall@3 is a valid business target in its own right. With a CPU-only local LLM, every extra chunk in the prompt costs answer latency (an answer already takes about 18 s), and a 2-billion-parameter model is easily distracted by irrelevant context. Getting the right section into the **top 3** is what allows the production context to stay small. Recall@5 stays in every table as a secondary metric and becomes a guardrail: it must not decrease.

### 2.4 Enhancement plan after the baseline

The baseline confirms both hypotheses from section 1.8, and the order stays the same:

1. **Hybrid search** targets observation 2 (identifiers) and adds candidates that dense search never sees.
2. **Cross-encoder re-ranking** targets observations 3–5: the right chunk is often in the candidate pool (Recall@10 = 0.84) but not in the top 3.

### 2.5 Answer-level baseline

Run `baseline_llm` (`gemma2:2b`, 3 answers per question, top-5 context, about 2.5 hours on CPU, 0 failed LLM calls).

| split | Key-fact recall | Out-of-scope refusal rate |
|---|---|---|
| test | 0.740 | 1.00 |
| dev | 0.616 | 1.00 |
| all | 0.677 | 1.00 (10 questions × 3 answers) |

| category | symptom | identifier | typo_slang | multi_doc | follow_up |
|---|---|---|---|---|---|
| Key-fact recall | 0.53 | 0.51 | 0.87 | 0.73 | 0.80 |

**Answer noise.** Key-fact recall over all in-scope questions, computed separately for each of the 3 repeats: 0.677, 0.646, 0.708. The run-to-run spread is about ±0.03, and the mean per-question standard deviation is 0.036. An answer-level difference smaller than about 0.05 between two configurations should therefore not be read as a change.

The categories with the weakest retrieval (symptom, identifier) also have the weakest answers. This is consistent with section 1.2: when the right section is not in the context, the LLM cannot produce the right facts. The refusal guardrail is at its maximum; the system prompt makes the model say "the provided context does not contain information on ..." for every out-of-scope question, including the near-domain traps (PayPal, MongoDB, Twilio).

## Part 3. Enhancement iterations

### 3.1 Iteration 1: hybrid search (dense + full-text, Reciprocal Rank Fusion)

**Rationale.** Observation 2 of the baseline: exact identifiers (alert names, error strings, flag and topic names) are present verbatim in the right section but are not retrieved by the small embedding model. Lexical search is the standard remedy, and PostgreSQL's full-text search runs in the database we already have, with no new service, model or infrastructure.

**Implementation** (`src/oncall_rag/db.py`, switch `RETRIEVAL_STRATEGY=hybrid`):

- A `tsvector` column with a GIN index, built from the same text that is embedded: the contextual header (doc id, title, services, **tags**, section) plus the chunk body. Tags carry alert names such as `PaymentsPSPErrorRate`, so they become searchable even where the body does not repeat them.
- Lexical query: the question's lexemes OR-ed together (`plainto_tsquery` ANDs every word, which matches almost nothing for natural-language questions), ranked with `ts_rank_cd` (cover density, length-normalised). The PostgreSQL parser keeps dotted identifiers whole, e.g. `notifications.email.dlq` is a single token.
- Fusion: top 20 candidates from each retriever, merged with **Reciprocal Rank Fusion**, score = Σ 1 / (60 + rank). RRF only uses ranks, so the cosine and full-text scores, which are on different scales, need no calibration.
- Parameters are the standard published defaults (k = 60, 20 candidates) and were **not tuned** on any questions.
- Upgrades in place: the column and index are added with `IF NOT EXISTS`; `ingest.py --force` fills them.

**Results** (run `hybrid`, full tables in `reports/results/hybrid.md`):

| split | Recall@3 | Recall@5 | Recall@10 | MRR@5 | Doc Hit@5 |
|---|---|---|---|---|---|
| test | 0.625 → **0.646** | 0.734 → 0.750 | 0.844 → 0.875 | 0.566 → 0.606 | 0.938 → 0.969 |
| dev | 0.424 → **0.606** | 0.636 → 0.682 | 0.773 → 0.803 | 0.449 → 0.538 | 0.788 → 0.879 |

| category (all) | Recall@3 baseline → hybrid |
|---|---|
| identifier | 0.600 → **0.867** |
| follow_up | 0.600 → 0.767 |
| typo_slang | 0.533 → 0.600 |
| symptom | 0.400 → 0.467 |
| multi_doc | 0.500 → **0.400** |

Paired bootstrap, Recall@3, test split: **+0.021 (+3.3%), 95% CI [−0.104, +0.146]**, 3 questions better, 3 worse. **Not significant; target not reached.**

**Analysis.**

- **The hypothesis was confirmed for its category.** Identifier Recall@3 rose from 0.60 to 0.87 and Recall@10 to 1.00: every identifier query now has its section among the candidates. `max.poll.interval.ms exceeded`, `notifications.email.dlq` and `OUT_OF_STOCK_UNKNOWN` went from 0 to 1.
- **On dev the gain is large (+43%), on test it is not (+3%).** The test split contains fewer pure-identifier misses, and three test questions got worse. `chkout 5xx spike, triage?` dropped because full-text search, unaware of the typo, matched generic words like "spike" in other RB-001 sections, which pushed the triage section from rank 3 to rank 4. Two multi-document questions (M05, M09) lost their second document for the same reason: full-text rank rewards chunks that repeat the question's common words.
- **Hybrid search widens the candidate pool more than it fixes the order.** Recall@10 and Document Hit@5 improved on both splits, but RRF has no notion of *which* candidate actually answers the question. It merges two noisy rankings, and for natural-language questions the lexical ranking is often the noisier one.
- **Follow-up rewriting is not fully deterministic** under load: F01 was rewritten differently across the 3 repeats ("...percentage 100 true Adyen"), giving 0.67. This contradicts the earlier noise check, where both baseline runs matched exactly; the LLM was then idle, while here it was serving the parallel answer-level run. Follow-ups therefore carry some LLM noise; with 10 items split across dev and test their effect on the test mean is at most about ±0.03.

**Decision.** Keep hybrid retrieval as the **candidate generator** (it has the highest Recall@10 so far: 0.875 on test, the ceiling for anything re-ordering the top 10) and fix the **ordering** with iteration 2, a cross-encoder re-ranker. A cross-encoder reads the question and each candidate together, so it can tell "the rollback runbook section" from "a chunk that shares the word spike". This targets exactly what is left: symptom, multi-document and typo questions whose right chunk is in the pool but not in the top 3.

### 3.2 Iteration 2: cross-encoder re-ranking over hybrid candidates

**Rationale.** After iteration 1 the right chunk is usually in the candidate pool but not in the top 3. A cross-encoder scores each (question, chunk) pair jointly instead of comparing two independently computed vectors, which is the standard second stage for fixing ordering.

**Implementation** (`src/oncall_rag/rerank.py`, settings `RERANK_MODEL`, `RERANK_CANDIDATES=20`): hybrid retrieval returns 20 fused candidates; a FastEmbed `TextCrossEncoder` (local ONNX, CPU) scores each candidate as `"<doc id>: <title> / Section: <heading> / <body>"` and keeps the best k. The title and section are included so that a generic section such as "Mitigate" carries its context.

**Methodology change: fixed follow-up rewrites.** Iteration 1 showed that follow-up rewriting by the LLM is not reproducible under load. From here on, retrieval strategies are compared with `--reuse-queries reports/results/baseline.json`: each follow-up question uses the exact rewrites produced in the baseline run, so differences between runs come from retrieval alone. The baseline itself is unaffected (it used those same rewrites), and hybrid was re-measured this way (`hybrid_fixedq`); its numbers did not change.

**Model selection on the dev split.** The rule was fixed before the runs: highest dev Recall@3; on a tie, the faster model. Test numbers are shown for transparency but played no part in the choice.

| model | size | dev Recall@3 | dev MRR@5 | test Recall@3 | retrieval p50 |
|---|---|---|---|---|---|
| (none: hybrid only) | | 0.606 | 0.538 | 0.646 | 57 ms |
| `Xenova/ms-marco-MiniLM-L-6-v2` | 80 MB | 0.621 | 0.708 | 0.688 | 1.1 s |
| `Xenova/ms-marco-MiniLM-L-12-v2` | 120 MB | 0.652 | 0.689 | 0.703 | 2.0 s |
| **`jinaai/jina-reranker-v1-turbo-en`** | 150 MB | **0.697** | 0.637 | **0.703** | 1.2 s |
| `BAAI/bge-reranker-base` | 1 GB | 0.697 | 0.730 | 0.703 | 6.1 s |

Selected: **jina-reranker-v1-turbo-en** (ties bge-reranker-base on dev Recall@3 at a fifth of the latency). Latencies were measured while the answer-level LLM run occupied the CPU and are re-measured in Part 4.

**Result on test** (paired bootstrap vs baseline, Recall@3): 0.625 → **0.703**, **+12.5%**, 95% CI [−0.062, +0.234]. Recall@5 0.734 → 0.828. **Better than iteration 1, but still neither +30% nor significant.**

**Analysis: why re-ranking did not close the gap.**

- **It is not a candidate problem.** Recall of the 20-candidate hybrid pool is 0.94 over all questions (dense top-40 alone reaches 1.00). The right chunk is almost always among the 20 the re-ranker sees; the re-ranker puts something else above it.
- **Symptom questions are matched to the story, not the procedure.** All four tested re-rankers are general-domain models (MS MARCO web search, Jina's general training). For "people are getting logged out in the middle of checkout" they prefer the postmortem PM-2026-08, which *describes exactly that symptom*, over the runbook RB-007, which describes the cause ("signing key rotation") and the fix. In open-domain search that preference is reasonable. For an on-call engineer it is wrong: they need the procedure, and the procedure is written in the vocabulary of causes and commands, not of customer-visible symptoms. 9 of the 26 remaining misses have this shape (S02–S11, T04, T12).
- **Team shorthand is unknowable to any of the models** ("friday arvo", "bf pgb", "pm deadline"), and no ranking can fix it without extra knowledge.
- **Multi-document questions** usually get one of their two chunks into the top 3; the second one competes with sibling sections of the first document.

**Conclusion for the next attempt.** Ranking quality is now limited by a **vocabulary gap** between how problems are reported (symptoms, shorthand) and how runbook sections are written (causes, procedures). No re-ordering model fixes a gap in the text itself, so the next iteration has to put the missing vocabulary into the index: enrich each chunk with the questions and symptoms it answers.

### 3.3 Iteration 3: chunk enrichment with generated questions (doc2query)

**Rationale.** Section 3.2 traced the remaining misses to the vocabulary gap between symptom-style questions and procedure-style sections. This is the "better annotation of input data" route: annotate every chunk with the questions it answers, in the user's vocabulary.

**Implementation** (`src/oncall_rag/enrich.py`, `ENRICH_CHUNKS=true`, then `ingest.py --force`):

- At ingest time the local LLM writes 5 short messages per chunk that an engineer might type when that chunk is what they need: customer- or dashboard-visible symptoms, direct questions, and chat-style shorthand. The prompt is generic and contains no example from the evaluation set. Questions are generated from the chunk text only, at temperature 0, and were not edited by hand.
- All 126 chunks were annotated (4.9 questions per chunk on average, 6.6 minutes on CPU, once). The annotations are cached in `data/enrichment/questions.json` and can be reviewed. Example for RB-010 "Fast rollback": *"how to rollback bad deployment"*, *"what to do if deployment is failing"*, *"what command to disable auto-sync"*.
- The questions are appended to the text that is embedded and full-text indexed, and stored in a separate `annotations` column so the re-ranker can read them too.

The first run showed that enrichment only influences the **candidate pool**, because the final order is set by the re-ranker, which reads the original chunk text. Two variants that pass the enrichment signal to the final ranking were therefore added and measured alongside:

- **A** (`RERANK_ANNOTATIONS=true`): the cross-encoder reads the generated questions together with the chunk;
- **B** (`RERANK_FUSION=true`): final order = RRF(cross-encoder order, enriched hybrid order).

**Results** (all on the enriched index, fixed follow-up rewrites):

| configuration | dev Recall@3 | dev MRR@5 | test Recall@3 | test vs baseline |
|---|---|---|---|---|
| enriched dense | 0.515 | 0.540 | 0.625 | +0.0% |
| enriched hybrid | 0.621 | 0.566 | 0.656 | +5.0% |
| **enriched hybrid + re-ranker** | **0.727** | 0.675 | **0.703** | **+12.5%**, CI [−0.06, +0.23] |
| … + A (re-ranker reads annotations) | 0.697 | 0.688 | 0.672 | +7.5% |
| … + B (rank fusion) | 0.652 | 0.649 | 0.766 | +22.5%, CI [+0.03, +0.27] |
| … + A + B | 0.621 | 0.619 | 0.688 | +10.0% |

**Selection by the pre-declared dev rule: enriched hybrid + re-ranker.** It is the best of all configurations measured so far on dev (0.727, up from 0.697 in iteration 2), but on test it equals iteration 2: **0.703, +12.5%**.

Variant B looks best on test (+22.5%, the first confidence interval to exclude zero), but it is the **second-worst on dev**. Selecting it would mean choosing a configuration because of its test score, which is exactly what the dev/test protocol exists to prevent. It is reported here but not selected, and it would not reach +30% either.

**Analysis.**

- **Enrichment helps the categories it was designed for, but weakly.** Over all questions, symptom Recall@3 went from 0.40 (baseline) to 0.47, and typo/slang from 0.53 to 0.70. Identifier Recall@3 reached 0.97. The generated questions are mostly paraphrases of the section ("how to rollback bad deployment") rather than true symptoms ("errors spiked after deploy"): a 2B-parameter model, without seeing the incidents, rarely infers the customer-visible effect of a cause.
- **Dev and test disagree on which variant is best**, and the differences between variants (3–6 points) are of the size of 1–2 questions. With 32 test questions, one question moves Recall@3 by about 0.03. At this level, configuration choices are within question-sampling noise.
- **Overall trajectory on dev, where tuning is allowed:** 0.424 → 0.606 (hybrid) → 0.697 (+ re-ranker) → 0.727 (+ enrichment), **+71% in total**. On test the same pipeline gives 0.625 → 0.703 (+12.5%). The gains do generalise in direction, but the test split started from a much higher baseline (0.625 vs 0.424), so it has less headroom and fewer of the failure types the techniques fix.

### 3.4 Iteration 4: better embeddings (and a query-instruction bug fix)

**Rationale.** `bge-small-en-v1.5` (384-d) is the smallest available retrieval model, and its quality feeds every stage: the dense candidates, the hybrid pool and the enriched index.

**Bug found while preparing this iteration.** The original code assumed that FastEmbed's `query_embed` adds the query instruction that bge models were trained with. It does not: `query_embed(q)` returns exactly `embed(q)` (verified numerically). All earlier runs therefore embedded queries without the recommended instruction. `LocalEmbeddings` now adds the prefix each model's authors recommend: `Represent this sentence for searching relevant passages: ` for bge, Snowflake Arctic and mxbai, and `search_query: ` / `search_document: ` for nomic. `EMBEDDING_QUERY_PREFIX` overrides it.

**Sweep.** Every model was re-indexed with the same enriched chunks (annotations reused from the cache) and measured with and without the selected re-ranker:

| embedding model | dim | dev R@3 hybrid | dev R@3 + re-ranker | test R@3 + re-ranker |
|---|---|---|---|---|
| bge-small-en-v1.5 (no instruction, iteration 3) | 384 | 0.621 | 0.727 | 0.703 |
| bge-small-en-v1.5 + instruction | 384 | 0.576 | 0.727 | 0.703 |
| bge-base-en-v1.5 | 768 | **0.652** | 0.727 | 0.703 |
| snowflake-arctic-embed-m | 768 | 0.621 | 0.697 | 0.688 |
| mxbai-embed-large-v1 | 1024 | 0.545 | 0.727 | 0.703 |
| nomic-embed-text-v1.5 | 768 | 0.500 | 0.727 | 0.703 |

**Result: no improvement.** Bigger embedding models change the first stage somewhat (bge-base is the best hybrid on dev), but **once the re-ranker is applied, five of six models give exactly the same scores**: dev 0.727, test 0.703. The query-instruction fix did not help either; for this short-query, jargon-heavy corpus it made hybrid slightly worse on dev.

**Analysis: the bottleneck is now the final-stage model.** The candidate pool already holds the right chunk for about 94% of questions with any embedding model. The re-ranker sees nearly the same 20 candidates whichever model produced them, and makes nearly the same choices. Improving the first stage further cannot move Recall@3. Only two things changed the final order in four iterations: a different re-ranker (iteration 2) and fusing the re-ranker with the first-stage ranking (variant B in 3.3). The one remaining well-founded lever is therefore a **stronger re-ranker**.

## Part 4. Conclusions

### 4.1 Milestones

All runs on the hard evaluation set, chunk level. Iterations 2-4 use fixed follow-up rewrites (section 3.2). Each configuration was selected on dev before its test score was considered.

| milestone | dev Recall@3 | **test Recall@3** | test Recall@5 | test MRR@5 | retrieval p50 / p95 |
|---|---|---|---|---|---|
| Baseline (dense, bge-small) | 0.424 | **0.625** | 0.734 | 0.566 | 37 / 40 ms |
| It. 1: hybrid (dense + full-text, RRF) | 0.606 | 0.646 | 0.750 | 0.606 | 57 / 122 ms |
| It. 2: + cross-encoder re-ranker (jina-turbo) | 0.697 | 0.703 | 0.828 | 0.646 | 1.2 / 1.4 s |
| It. 3: + chunk enrichment (doc2query) | **0.727** | 0.703 | 0.828 | 0.646 | 1.3 / 1.8 s |
| It. 4: + query instruction fix (final) | 0.727 | **0.703** | 0.844 | 0.646 | 1.0 / 1.3 s |

**Final configuration:** `RETRIEVAL_STRATEGY=hybrid`, `RERANK_MODEL=jinaai/jina-reranker-v1-turbo-en`, `ENRICH_CHUNKS=true`, embeddings `BAAI/bge-small-en-v1.5` with the corrected query instruction.

### 4.2 Outcome against the success criterion

| criterion (section 1.7, target per 2.3) | result | met? |
|---|---|---|
| Test Recall@3 ≥ 0.8125 (+30%) | 0.703 (**+12.5%**) | no |
| 95% bootstrap CI of the gain excludes 0 | [−0.062, +0.234] | no |
| Guardrail: Recall@5 must not decrease | 0.734 → 0.844 (+15%) | yes |
| Guardrail: MRR@5 within −5% | 0.566 → 0.646 (+14%) | yes |
| Guardrail: out-of-scope refusal | 1.00 at baseline; not re-measured for the final configuration (a full answer-level run takes about 2.5 h on CPU) | not verified |
| Guardrail: retrieval latency p95 within +5% | 40 ms → 1.3 s | **no** (see below) |

**The target was not reached.** The final pipeline improves test Recall@3 by 12.5%, and the improvement is not statistically distinguishable from zero on 32 test questions.

**On the latency guardrail.** As specified (retrieval latency, relative), it is violated by every configuration with a re-ranker. In hindsight the guardrail was badly specified: a relative limit on a 40 ms step is meaningless when the user waits about 18 s for the LLM answer. Measured against what the engineer actually waits for, the final pipeline adds about 1 s to about 18 s (≈ +5–6% end-to-end). This is stated here rather than redefined after the fact.

### 4.3 What was achieved

- **A valid measurement setup.** The original metric (document-level Hit@3 = 1.0) showed a perfect system; chunk-level recall on realistic queries shows that the right *section* reached the LLM's top-3 context for only 52% of questions (all splits). The evaluation set, the benchmark script, the dev/test protocol, the paired bootstrap and the fixed follow-up rewrites are reusable for any future change.
- **Large, explainable gains where the techniques apply.** Over all 65 in-scope questions, Recall@3 went from 0.523 to 0.715 (**+37%**) and Recall@5 from 0.685 to 0.815. The dev split, where configurations were tuned, improved by **+71%**. By category (all splits, Recall@3):

  | category | baseline | final | change |
  |---|---|---|---|
  | identifier | 0.60 | **0.97** | the "exact error string not found" failure class is practically gone |
  | follow_up | 0.60 | 0.85 | |
  | typo_slang | 0.53 | 0.70 | |
  | multi_doc | 0.50 | 0.60 | |
  | symptom | 0.40 | 0.47 | almost unchanged: the open problem |

  The all-split and category figures include the dev questions used for selection, so they are reported as descriptive, **not** as the success metric.
- **A real defect fixed** in the original system: queries were embedded without the instruction the embedding model expects (section 3.4).
- **Reusable capabilities** in the codebase, each behind a setting and off by default: hybrid search, cross-encoder re-ranking (with optional rank fusion), chunk enrichment with cached, reviewable annotations, and a configurable LLM timeout.

### 4.4 Why the 30% threshold was not reached

1. **The final-stage model is the bottleneck, not retrieval coverage.** After iteration 1 the right chunk is among the 20 candidates for about 94% of questions, with any embedding model. Five different embedding models produced *identical* final scores because the same re-ranker made the same choices (section 3.4).
2. **General-domain re-rankers prefer the story to the procedure.** For a symptom ("customers logged out mid-checkout") they rank the postmortem that narrates that symptom above the runbook that fixes it. This is correct for web search and wrong for incident response, and it is where most remaining misses are (symptom Recall@3 0.47).
3. **The small local LLM limits enrichment.** `gemma2:2b` wrote paraphrases of each section rather than the customer-visible symptoms it causes, so the vocabulary gap was only partly bridged.
4. **The test split had less headroom.** Its baseline (0.625) was much higher than dev's (0.424), and it contains fewer of the failure types the techniques fix. With n = 32, the standard error of the mean per-question difference is 0.075: a 30% gain (+0.19) would have been detectable, but the 3–6 point differences between later variants are not. Dev and test also disagreed on the best variant (fusion B: +22.5% on test, but among the worst on dev), and it was not selected.

### 4.5 Arguments for the next attempt

In order of expected value:

1. **A domain-adapted re-ranker.** The corpus already contains the training signal the general models lack: every postmortem links a customer-visible symptom to the runbook that mitigates it (PM-2025-06 → RB-005, PM-2026-08 → RB-007, PM-2024-11 → RB-003). Fine-tuning a small cross-encoder on (symptom, runbook section) pairs mined from postmortems, or prompting a strong LLM as a listwise re-ranker, targets reason 2 directly.
2. **Validate rank fusion on a larger set.** Fusing the re-ranker with the first-stage ranking was the only variant with a significant test gain (+22.5%), but it lost on dev. Whether that is noise or a real effect needs more questions, not another look at the same 32.
3. **Enrichment with a stronger LLM** (e.g. `gpt-4o-mini` via DIAL, as the original project was designed for) and a prompt that asks explicitly for observable symptoms, optionally seeded from the symptom lines of postmortems.
4. **A larger, stratified test set** (≥ 100 questions, weighted towards symptom queries, the category with the highest business value and the lowest recall), so that a 10-point improvement is distinguishable from sampling noise.
5. **The stronger re-ranker `bge-reranker-v2-m3`**, deliberately not tried here because of its CPU latency (estimated 3–8 s per question).

### 4.6 Lessons on method

- Measure the metric the user experiences, at the granularity they experience it (section, not document), on the queries they actually type. The original evaluation hid every problem found here.
- Fix the target, the split and the selection rule before looking at results, and keep them even when the test split happens to favour a different variant. It cost a headline number here (+22.5% was available by picking on test), and it is what makes the reported +12.5% trustworthy.
- Isolate noise sources explicitly: retrieval was deterministic, but the LLM rewriting step was not under load, which was only discovered because the same question gave different results across repeats.
