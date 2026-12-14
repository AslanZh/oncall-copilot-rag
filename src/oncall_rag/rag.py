"""The RAG pipeline: query -> embedding -> vector search -> grounded prompt -> LLM answer."""
from __future__ import annotations

from dataclasses import dataclass, field
from html import escape
from typing import Iterator, Sequence

from . import db
from .config import Settings, get_settings
from .db import SearchHit
from .embeddings import EmbeddingClient, get_embedding_client
from .llm import LLMClient, Message
from .rerank import rerank, rrf_merge

SYSTEM_PROMPT = """You are OnCall Copilot, an incident-response assistant for the on-call engineers of ShopWave, an e-commerce platform.

Rules:
- Answer ONLY from the <document> blocks in the context. They are ShopWave's internal runbooks, postmortems, service docs and policies.
- Cite the documents you used inline as [DOC-ID], e.g. [RB-003]. Every factual claim needs a citation.
- Prefer concrete, actionable output: numbered steps, exact commands, thresholds, dashboards, owners and escalation paths, exactly as written in the context.
- Never invent commands, flags, dashboards, people, channels or numbers that are not in the context.
- If the context does not contain the answer, say so plainly ("The knowledge base doesn't cover this"), and point to the closest relevant document or owning team if one is present.
- If documents disagree, prefer the most recently updated one and mention the conflict.
- Be concise. On-call engineers read this during an incident."""

CONDENSE_PROMPT = """Rewrite the user's latest message as a single standalone search query for an incident knowledge base, using the conversation for missing context (service names, symptoms, error messages). Return only the query text, nothing else."""


@dataclass
class RagResult:
    question: str
    search_query: str
    hits: list[SearchHit]
    answer: str = ""
    messages: list[Message] = field(default_factory=list, repr=False)


def format_context(hits: Sequence[SearchHit]) -> str:
    if not hits:
        return "(no relevant documents were found)"
    blocks = []
    for h in hits:
        blocks.append(
            f'<document id="{escape(h.doc_id)}" type="{h.doc_type}" title="{escape(h.title)}" '
            f'section="{escape(h.heading)}" services="{", ".join(h.services)}" score="{h.score:.3f}">\n'
            f"{h.content}\n</document>"
        )
    return "\n\n".join(blocks)


class RagPipeline:
    def __init__(self, settings: Settings | None = None, embedder: EmbeddingClient | None = None,
                 llm: LLMClient | None = None) -> None:
        self.settings = settings or get_settings()
        self._embedder = embedder
        self._llm = llm

    # Lazy so that e.g. `search` works without LLM credentials and vice versa.
    @property
    def embedder(self) -> EmbeddingClient:
        if self._embedder is None:
            self._embedder = get_embedding_client(self.settings)
        return self._embedder

    @property
    def llm(self) -> LLMClient:
        if self._llm is None:
            self._llm = LLMClient(self.settings)
        return self._llm

    # ---------------------------------------------------------------- retrieval
    def retrieve(self, query: str, k: int | None = None, min_score: float | None = None,
                 doc_types: Sequence[str] | None = None, services: Sequence[str] | None = None) -> list[SearchHit]:
        k = k or self.settings.top_k
        min_score = self.settings.min_score if min_score is None else min_score
        vector = self.embedder.embed_query(query)
        strategy = self.settings.retrieval_strategy
        rerank_model = self.settings.rerank_model
        # With re-ranking, the first stage returns a larger candidate pool and the cross-encoder picks the top k.
        first_k = max(k, self.settings.rerank_candidates) if rerank_model else k
        with db.connect(self.settings.database_url) as conn:
            if strategy == "dense":
                hits = db.search(conn, vector, k=first_k, doc_types=doc_types, services=services)
            elif strategy == "hybrid":
                hits = db.search_hybrid(conn, query, vector, k=first_k,
                                        candidates=max(first_k, self.settings.hybrid_candidates),
                                        rrf_k=self.settings.rrf_k, doc_types=doc_types, services=services)
            else:
                raise ValueError(f"Unknown RETRIEVAL_STRATEGY '{strategy}'. Use 'dense' or 'hybrid'.")
        if rerank_model:
            s = self.settings
            reranked = rerank(query, hits, rerank_model, len(hits), with_annotations=s.rerank_annotations)
            # Fusion keeps the first-stage signal (which includes the enriched index) instead of trusting
            # the general-domain cross-encoder alone.
            hits = rrf_merge([reranked, hits], k, s.rrf_k) if s.rerank_fusion else reranked[:k]
        return [h for h in hits if h.score >= min_score]

    def condense_query(self, question: str, history: Sequence[Message]) -> str:
        """Turn a follow-up ("and how do I roll it back?") into a standalone search query."""
        if not history:
            return question
        transcript = "\n".join(f"{m['role']}: {m['content'][:600]}" for m in history[-6:])
        try:
            rewritten = self.llm.complete(
                [{"role": "system", "content": CONDENSE_PROMPT},
                 {"role": "user", "content": f"Conversation:\n{transcript}\n\nLatest message: {question}"}],
                temperature=0, max_tokens=80,
            ).strip()
        except Exception:
            return question
        return rewritten or question

    # ---------------------------------------------------------------- generation
    def build_messages(self, question: str, hits: Sequence[SearchHit],
                       history: Sequence[Message] = ()) -> list[Message]:
        messages: list[Message] = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend({"role": m["role"], "content": m["content"]} for m in history[-6:])
        messages.append({
            "role": "user",
            "content": f"Context:\n{format_context(hits)}\n\nQuestion: {question}",
        })
        return messages

    def prepare(self, question: str, history: Sequence[Message] = (), **retrieval_kwargs) -> RagResult:
        search_query = self.condense_query(question, history)
        hits = self.retrieve(search_query, **retrieval_kwargs)
        return RagResult(question, search_query, hits, messages=self.build_messages(question, hits, history))

    def stream_answer(self, result: RagResult) -> Iterator[str]:
        parts: list[str] = []
        for delta in self.llm.stream(result.messages):
            parts.append(delta)
            yield delta
        result.answer = "".join(parts)

    def answer(self, question: str, history: Sequence[Message] = (), **retrieval_kwargs) -> RagResult:
        result = self.prepare(question, history, **retrieval_kwargs)
        result.answer = self.llm.complete(result.messages)
        return result

    def stats(self) -> dict:
        with db.connect(self.settings.database_url) as conn:
            return db.stats(conn)
