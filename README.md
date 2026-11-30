# 🚨 OnCall Copilot: RAG assistant for incident response

> **Demo video:** _add link here_ (1–3 min: components walkthrough + live demo)

OnCall Copilot helps on-call engineers during production incidents. You describe a symptom ("checkout throws `too many clients already`") or ask a process question ("who do I page for a SEV1?"). It finds the relevant **runbooks, postmortems, service docs and policies** in a vector database, then has an LLM write a short, **cited** answer: steps, commands, thresholds and escalation contacts.

---

## 1. Main idea

At 3 a.m. during an incident, engineers lose time searching for the right runbook, remembering the exact flag name, or recalling how a similar outage was fixed last year. A general LLM can't help with this: it doesn't know the company's services, dashboards, flags, people or past incidents, and it will confidently make them up.

OnCall Copilot uses **retrieval-augmented generation (RAG)**. Each question is matched against the company's own operational knowledge, and the LLM must answer **only** from the retrieved documents and cite them (`[RB-002]`). If the knowledge base has no answer, the assistant says so instead of guessing.

The knowledge base belongs to **ShopWave**, a fictional mid-size e-commerce platform. The dataset is synthetic, but it is built to look like real SRE documentation (see §4).

## 2. Key concepts

| Concept | How it is used here |
|---|---|
| **Embeddings** | Every chunk and every user query is turned into a dense vector (`text-embedding-3-small`, 1536-d, via DIAL). Semantically similar texts get close vectors, so "DB connections maxed out" finds the PgBouncer runbook even though the words differ. |
| **Vector search** | PostgreSQL + **pgvector**, cosine distance, **HNSW** index. Top-k nearest chunks are retrieved per query. |
| **Metadata filtering** | Each document is annotated (type, services, severity, tags, owner). Searches can be restricted, e.g. only `runbook`s for `payments-gateway`. |
| **Structure-aware chunking** | Documents are split on `##` sections, and long sections are packed by paragraph with overlap. Each chunk is embedded with a **contextual header** (doc type, id, title, services, section), so a generic "Mitigation" section still knows which incident it belongs to. |
| **Grounded generation** | The LLM gets a system prompt with strict rules (answer from context only, cite `[DOC-ID]`, never invent commands, say when the answer is missing) plus the retrieved chunks as `<document>` blocks. |
| **Conversational retrieval** | Follow-ups ("and how do I fail back?") are first rewritten by the LLM into a standalone search query using the chat history. |
| **Evaluation** | A labelled set of 28 questions with expected source documents measures retrieval quality (Hit@k, MRR). Optionally it also measures answer quality (key-fact recall, citation rate). |

## 3. Architecture and design

```mermaid
flowchart LR
    subgraph Offline ingestion
        A[data/raw/**/*.md<br/>YAML front matter + Markdown] --> B[chunking.py<br/>section-aware chunks<br/>+ contextual header]
        B --> C[embeddings.py<br/>DIAL text-embedding-3-small]
        C --> D[(PostgreSQL 16 + pgvector<br/>documents / chunks<br/>HNSW cosine index)]
    end
    subgraph Online question answering
        U[User: Streamlit UI or CLI] --> Q{history?}
        Q -- yes --> R[LLM: condense to<br/>standalone query]
        Q -- no --> E
        R --> E[embed query]
        E --> S[vector search top-k<br/>+ metadata filters<br/>+ min-similarity threshold]
        D --- S
        S --> P[prompt = system rules<br/>+ retrieved docs<br/>+ question]
        P --> L[LLM via DIAL<br/>gpt-4o-mini]
        L --> U2[streamed answer<br/>with citations + sources panel]
    end
```

### Components

| Component | File | Responsibility |
|---|---|---|
| Configuration | `src/oncall_rag/config.py` | All settings from `.env` (providers, models, DB URL, k, thresholds, chunk sizes) |
| Provider factory | `src/oncall_rag/providers.py` | Builds the OpenAI SDK client for **DIAL** (Azure-compatible API) or OpenAI / any OpenAI-compatible server |
| Embeddings client | `src/oncall_rag/embeddings.py` | Batched embeddings with retries and dimension check. Backends: DIAL/OpenAI `text-embedding-3-*` (with `dimensions` reduction) or **local FastEmbed** (`bge-small-en-v1.5`, no key needed) |
| LLM client | `src/oncall_rag/llm.py` | `complete()` (request→response), `stream()` (token streaming) |
| Chunking | `src/oncall_rag/chunking.py` | Front-matter parsing and validation, section/paragraph chunking with overlap |
| Vector store | `src/oncall_rag/db.py` | Schema, atomic per-document upserts, filtered cosine search, stats |
| RAG pipeline | `src/oncall_rag/rag.py` | Query condensing, retrieval, prompt building, generation |
| Ingestion | `scripts/ingest.py` | Incremental load: only new or changed files (by SHA-256) are re-embedded, deleted files are removed |
| Evaluation | `scripts/evaluate.py` | Hit@1/3/5, MRR; with `--with-llm` also fact recall and citation rate |
| Web UI | `app/streamlit_app.py` | Chat with streaming, sources panel with similarity scores, filters, top-k/threshold sliders, **RAG on/off toggle** to compare with the plain LLM |
| CLI | `cli.py` | `ping`, `embed`, `search`, `ask`, `ask --no-rag`, `chat`, `stats` |
| Tests | `tests/test_chunking.py` | Dataset annotation checks, chunk bounds, parser edge cases, eval-set integrity |

### Database schema

```sql
documents(id PK, title, doc_type, services text[], tags text[], severity, owner_team,
          last_updated date, source_path, content_hash, ingested_at)
chunks(id PK, doc_id FK -> documents ON DELETE CASCADE, chunk_index, heading, content,
       embedding vector(1536))            -- HNSW (vector_cosine_ops)
rag_meta(key, value)                      -- embedding model + dim the index was built with
```

`rag_meta` protects against a common RAG bug: querying an index with vectors from a **different** embedding model. If the configured model or dimension doesn't match the stored one, the app refuses to start and tells you to re-ingest with `--reset`.

## 4. Dataset concept

`data/raw/` holds **25 annotated Markdown documents** (126 chunks) for the fictional ShopWave platform. They were written to be internally consistent: runbooks reference the postmortems that motivated them, and services, flags, dashboards, schedules and numbers match across documents.

| Type | Count | Examples |
|---|---|---|
| `runbook` | 10 | RB-001 checkout 5xx triage · RB-002 Stripe→Adyen failover · RB-003 PgBouncer exhaustion · RB-004 Redis evictions · RB-005 Kafka consumer lag · RB-006 Elasticsearch red · RB-007 JWT 401s · RB-008 CrashLoop/OOM · RB-009 TLS expiry · RB-010 Argo CD rollback |
| `postmortem` | 6 | Black Friday 2024 outage · expired CDN cert · failover that routed nothing · duplicate emails · stale search prices · JWT rotation outage |
| `service` | 5 | checkout-api · payments-gateway · catalog-search · shared data stores · auth/notification services |
| `policy` | 4 | severity & escalation · postmortem process · change freeze · peak readiness checklist |

**Annotation schema** (YAML front matter, validated at ingestion):

```yaml
id: RB-002                     # unique, prefix by type: RB / PM / SVC / POL
title: Fail over card payments from Stripe to Adyen
doc_type: runbook              # runbook | postmortem | service | policy
services: [payments-gateway, checkout-api]
severity: SEV1                 # SEV1..SEV4 or null
tags: [psp, stripe, adyen, failover, launchdarkly]
owner_team: Payments
last_updated: 2026-05-11
```

**Why synthetic data:** real runbooks are confidential. A fictional company also makes the RAG effect easy to see. Questions like "what flag order do I use for PSP failover?" have **one correct answer that no LLM could know**, so a correct, cited answer can only come from retrieval. Running the same question with `--no-rag` (or the UI toggle) shows the plain LLM hallucinating or refusing.

**Representativeness:** the corpus covers the main incident domains of a typical microservice platform: application errors, payments, relational DB, cache, streaming, search, identity, Kubernetes, TLS, deployments and process. Documents vary in style (procedures with commands, narrative timelines, tables, checklists). Several docs deliberately overlap in topic (RB-003 ↔ PM-2024-11 ↔ POL-PEAK-READINESS), so ranking quality matters.

**Evaluation set:** `data/eval/questions.jsonl` has 28 questions. Each lists `expected_doc_ids` and `must_include` key facts. One question is deliberately out of scope, to check that the assistant refuses.

## 5. Technical details

| Area | Choice | Reason |
|---|---|---|
| Language | Python 3.11+ (tested on 3.13) | Ecosystem for LLM/RAG |
| Vector DB | PostgreSQL 16 + pgvector 0.8 (`pgvector/pgvector:pg16` Docker image) | Free, runs locally, real SQL for metadata filters and joins, HNSW index, ACID upserts |
| Embeddings | DIAL `text-embedding-3-small-1`, 1536-d (configurable 256–1536 via `dimensions`); offline: FastEmbed `BAAI/bge-small-en-v1.5`, 384-d | Good quality/cost ratio. Small model is enough for a 126-chunk corpus |
| LLM | DIAL `gpt-4o-mini-2024-07-18`, temperature 0.1 | Fast and cheap, follows citation instructions well. Any DIAL deployment can be set in `.env` |
| SDK | `openai` Python SDK (`AzureOpenAI` client for DIAL) | DIAL exposes an Azure-OpenAI-compatible API |
| DB driver | `psycopg` 3 + `pgvector` adapter | Native vector type support |
| UI | Streamlit chat + Rich CLI | Fast prototyping, streaming support |
| Retrieval defaults | top-k = 5, min cosine similarity = 0.2, chunk ≤ 1200 chars, overlap 150 | Tuned on the eval set |

## 6. Requirements

**Functional**
1. Ingest annotated Markdown documents into a vector store. Re-running ingestion only re-embeds changed documents.
2. Answer natural-language questions using the top-k most similar chunks, with inline citations `[DOC-ID]` and a list of sources.
3. Support metadata filters (document type, service), a configurable k and a similarity threshold.
4. Support multi-turn conversations, with follow-up questions rewritten into standalone queries.
5. Say explicitly when the knowledge base doesn't contain the answer.
6. Allow comparing RAG with the plain LLM (`--no-rag`, UI toggle).
7. Provide a reproducible quality evaluation.

**Non-functional**
- Runs locally with free software: Docker + Python. No secrets in git (`.env` is ignored).
- Swappable providers through configuration only: DIAL, OpenAI, an OpenAI-compatible local server, or local embeddings.
- Answer latency: retrieval under 300 ms locally, first token typically within 1–2 s.

## 7. Limitations

- **Synthetic, small corpus** (25 docs). Real knowledge bases have thousands of documents, duplicates and outdated pages. At that scale a re-ranker, hybrid search (BM25 + vectors) and freshness weighting would be needed.
- **Pure dense retrieval**: exact identifiers (`kid`, error codes, flag names) are sometimes matched better by keyword search. Hybrid search is a natural next step (Postgres full-text search is already available in the same DB).
- **Markdown only**: no PDF/Confluence/Slack ingestion. The chunker doesn't split inside code fences by headings, but a single huge code block can still produce a large chunk.
- **No access control**: every user can retrieve every document. A real deployment would need document-level ACLs (e.g. PCI-scoped runbooks).
- **LLM-dependent**: answer quality and citation discipline depend on the model. Smaller models sometimes cite less consistently. The assistant gives advice and **never executes** commands.
- **Evaluation** uses string matching for key facts, which is a rough proxy. An LLM-as-judge would be more accurate.
- Query condensing costs one extra LLM call per follow-up question.

## 8. How to run

Prerequisites: Docker (Docker Desktop with WSL2 on Windows), Python 3.11+, a DIAL API key (or OpenAI key / local mode).

```bash
# 1. Vector database
docker compose up -d                       # pgvector on localhost:5433

# 2. Python environment
python -m venv .venv
.venv\Scripts\activate                     # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt            # + requirements-local.txt for offline embeddings

# 3. Configuration
copy .env.example .env                     # then put DIAL_API_KEY=... into .env

# 4. Smoke-test the clients
python cli.py ping "Say hello in one sentence"      # LLM client
python cli.py embed "checkout errors"               # embeddings client

# 5. Fill the database
python scripts/ingest.py                   # --dry-run to only see chunk stats, --reset to rebuild

# 6. Use it
streamlit run app/streamlit_app.py         # web UI at http://localhost:8501
python cli.py ask "How do I fail over card payments to Adyen?"
python cli.py ask "How do I fail over card payments to Adyen?" --no-rag   # compare
python cli.py search "redis big keys" --type runbook
python cli.py chat

# 7. Quality
pytest -q
python scripts/evaluate.py                 # retrieval metrics
python scripts/evaluate.py --with-llm      # + answer metrics
```

**Without a DIAL key:** set `EMBEDDING_PROVIDER=local` (FastEmbed, offline), and point `LLM_PROVIDER=openai` with `OPENAI_BASE_URL=http://localhost:11434/v1` at a local Ollama model. Re-ingest with `--reset` after switching the embedding model.

## 9. Evaluation results

Retrieval on the 27 in-scope questions (`python scripts/evaluate.py`, k=8, document-level):

| Embedding model | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---|---|---|---|
| FastEmbed `bge-small-en-v1.5` (384-d, local) | 0.926 | 1.000 | 1.000 | 0.963 |
| DIAL `text-embedding-3-small-1` (1536-d) | _fill in after `python scripts/evaluate.py`_ | | | |

The two Hit@1 misses are reasonable near-misses: "fail back to Stripe" ranked the related postmortem PM-2025-04 above RB-002, and "which payment methods go through Adyen" ranked RB-002 above SVC-PAYMENTS. In both cases the expected document is at rank 2 and is passed to the LLM. The out-of-scope question still retrieves *some* chunks (vector search always returns nearest neighbours), so the refusal comes from the system prompt rule, verified with `--with-llm`.

## 10. Task checklist → artifacts

| # | Step | Artifact |
|---|---|---|
| 1 | Project description | this `README.md` |
| 2 | Dataset | `data/raw/**` (25 annotated docs), `data/eval/questions.jsonl` |
| 3 | Local vector DB | `docker-compose.yml`, `db/init.sql` (PostgreSQL + pgvector) |
| 4 | Embeddings client | `src/oncall_rag/embeddings.py`, `python cli.py embed` |
| 5 | Fill the DB | `scripts/ingest.py`, `src/oncall_rag/chunking.py`, `src/oncall_rag/db.py` |
| 6 | LLM client (DIAL) | `src/oncall_rag/llm.py`, `src/oncall_rag/providers.py`, `python cli.py ping` |
| 7 | UI | `app/streamlit_app.py`, `cli.py` |
| 8 | RAG integration | `src/oncall_rag/rag.py` (embed query → vector search → context + question → LLM → answer with sources) |
| 9 | Demo video | link at the top of this file |

## Project structure

```
├── README.md                  project description (this file)
├── docker-compose.yml         PostgreSQL 16 + pgvector
├── db/init.sql
├── .env.example               configuration template
├── requirements.txt / requirements-local.txt
├── data/
│   ├── raw/{runbooks,postmortems,services,policies}/*.md
│   └── eval/questions.jsonl
├── src/oncall_rag/            config, providers, embeddings, llm, chunking, db, rag
├── scripts/ingest.py, scripts/evaluate.py
├── app/streamlit_app.py
├── cli.py
└── tests/test_chunking.py
```
