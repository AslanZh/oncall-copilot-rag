"""Chunk enrichment (doc2query): annotate every chunk with the questions and symptoms it answers.

Runbook sections are written in the vocabulary of causes and procedures ("signing key rotation", "scale
PgBouncer horizontally"), while engineers report problems in the vocabulary of symptoms and shorthand
("customers logged out mid-checkout", "pgb pool maxed"). At ingest time an LLM writes, for each chunk, short
messages an engineer might type when that chunk is what they need. They are appended to the text that is
embedded and full-text indexed, so a symptom-style query can match the procedure directly.

The questions are generated from the chunk text only (never from evaluation questions) and cached in
`data/enrichment/questions.json`, keyed by a hash of the chunk text and the model, so re-ingesting is free and
the exact annotations can be reviewed.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import replace
from pathlib import Path
from typing import Sequence

from .chunking import Chunk, SourceDocument
from .llm import LLMClient

PROMPT = """Below is one section of ShopWave's internal {doc_type} "{title}", section "{heading}".

Write {n} different short messages that an on-call engineer might type into a search box when THIS section is exactly what they need. Mix three kinds:
1. symptoms as seen by customers, dashboards or alerts, without naming the underlying cause;
2. direct questions about what this section explains;
3. terse chat-style phrasing with common abbreviations.

Do not copy sentences from the text. Output one message per line, with no numbering and nothing else.

Section text:
{content}"""


def _key(model: str, chunk: Chunk) -> str:
    return hashlib.sha256(f"{model}\n{chunk.embed_text}".encode("utf-8")).hexdigest()[:24]


def parse_questions(text: str, n: int) -> list[str]:
    out = []
    for line in text.splitlines():
        line = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*", "", line).strip().strip('"')
        if len(line) > 3 and not line.lower().startswith(("here are", "sure", "section text")):
            out.append(line)
    return out[:n]


class QuestionCache:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.data: dict[str, dict] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")


def enrich_chunks(doc: SourceDocument, chunks: Sequence[Chunk], llm: LLMClient, cache: QuestionCache,
                  n: int = 5) -> tuple[list[Chunk], int]:
    """Return chunks whose embed_text ends with generated questions, plus the number of new LLM calls."""
    enriched, generated = [], 0
    for chunk in chunks:
        key = _key(llm.model, chunk)
        if key not in cache.data:
            reply = llm.complete([{"role": "user", "content": PROMPT.format(
                doc_type=doc.doc_type, title=doc.title, heading=chunk.heading, n=n, content=chunk.content)}],
                temperature=0, max_tokens=250)
            cache.data[key] = {"doc_id": doc.id, "section": chunk.heading, "questions": parse_questions(reply, n)}
            generated += 1
        questions = cache.data[key]["questions"]
        block = "\n".join(f"- {q}" for q in questions)
        enriched.append(replace(chunk, annotations=block,
                                embed_text=f"{chunk.embed_text}\n\nQuestions this section answers:\n{block}"))
    return enriched, generated
