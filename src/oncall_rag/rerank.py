"""Cross-encoder re-ranking of retrieved chunks (FastEmbed, runs locally on CPU, no API key).

A bi-encoder (the embedding model) encodes the question and every chunk separately, so it can only compare
two summaries. A cross-encoder reads the question and one candidate chunk together and scores how well that
chunk answers the question. It is too slow to run over the whole corpus, so it re-orders a small candidate
pool produced by the first-stage retriever (dense or hybrid).
"""
from __future__ import annotations

from functools import lru_cache
from typing import Sequence

from .db import SearchHit
from .providers import ConfigurationError


@lru_cache(maxsize=4)
def _load(model_name: str):
    try:
        from fastembed.rerank.cross_encoder import TextCrossEncoder
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise ConfigurationError("Install re-ranking support: pip install -r requirements-local.txt") from exc
    return TextCrossEncoder(model_name=model_name)


def candidate_text(hit: SearchHit, with_annotations: bool = False) -> str:
    """What the cross-encoder reads: document title and section give context to a generic section body.

    With annotations, the generated questions the chunk answers come first, so they survive the model's
    input length limit and bridge symptom-style queries to procedure-style sections.
    """
    head = f"{hit.doc_id}: {hit.title}\nSection: {hit.heading}"
    if with_annotations and hit.annotations:
        head += f"\nAnswers questions like:\n{hit.annotations}"
    return f"{head}\n\n{hit.content}"


def rerank(query: str, hits: Sequence[SearchHit], model_name: str, k: int,
           with_annotations: bool = False) -> list[SearchHit]:
    """Return the k best hits by cross-encoder score. `SearchHit.score` keeps the cosine similarity."""
    if not hits:
        return []
    texts = [candidate_text(h, with_annotations) for h in hits]
    scores = list(_load(model_name).rerank(query, texts))
    order = sorted(range(len(hits)), key=lambda i: scores[i], reverse=True)
    return [hits[i] for i in order[:k]]


def rrf_merge(rankings: Sequence[Sequence[SearchHit]], k: int, rrf_k: int = 60) -> list[SearchHit]:
    """Reciprocal Rank Fusion of several rankings of the same candidates."""
    fused: dict[int, list] = {}
    for ranked in rankings:
        for rank, hit in enumerate(ranked, 1):
            entry = fused.setdefault(hit.chunk_id, [hit, 0.0])
            entry[1] += 1.0 / (rrf_k + rank)
    return [hit for hit, _ in sorted(fused.values(), key=lambda e: e[1], reverse=True)][:k]
