"""Loading annotated Markdown documents and splitting them into retrieval chunks.

Every source file has YAML front matter (the annotation) followed by a Markdown body.
Chunks follow the document structure: one chunk per `##` section, long sections are
packed paragraph-by-paragraph with a small overlap. Each chunk gets a contextual header
(doc type, title, services, section) that is embedded together with the text, so that
a chunk like "Mitigation" still "knows" which service and incident it belongs to.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

DOC_TYPES = {"runbook", "postmortem", "service", "policy"}
SEVERITIES = {"SEV1", "SEV2", "SEV3", "SEV4", None}
REQUIRED_FIELDS = ("id", "title", "doc_type", "services", "tags", "owner_team", "last_updated")
FRONT_MATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL)


@dataclass
class SourceDocument:
    id: str
    title: str
    doc_type: str
    services: list[str]
    tags: list[str]
    owner_team: str
    last_updated: dt.date
    severity: str | None
    source_path: str
    body: str
    content_hash: str = ""


@dataclass
class Chunk:
    doc_id: str
    chunk_index: int
    heading: str
    content: str
    embed_text: str = field(repr=False, default="")
    annotations: str = field(repr=False, default="")  # generated "questions this section answers" (enrich.py)


def load_document(path: Path, root: Path | None = None) -> SourceDocument:
    raw = path.read_text(encoding="utf-8")
    match = FRONT_MATTER_RE.match(raw)
    if not match:
        raise ValueError(f"{path}: missing YAML front matter")
    meta = yaml.safe_load(match.group(1)) or {}
    missing = [f for f in REQUIRED_FIELDS if f not in meta]
    if missing:
        raise ValueError(f"{path}: missing front matter fields {missing}")
    if meta["doc_type"] not in DOC_TYPES:
        raise ValueError(f"{path}: doc_type must be one of {sorted(DOC_TYPES)}")
    severity = meta.get("severity")
    if severity not in SEVERITIES:
        raise ValueError(f"{path}: invalid severity {severity!r}")
    last_updated = meta["last_updated"]
    if isinstance(last_updated, str):
        last_updated = dt.date.fromisoformat(last_updated)
    rel = path.relative_to(root).as_posix() if root else path.as_posix()
    return SourceDocument(
        id=str(meta["id"]),
        title=str(meta["title"]),
        doc_type=meta["doc_type"],
        services=[str(s) for s in meta["services"]],
        tags=[str(t) for t in meta["tags"]],
        owner_team=str(meta["owner_team"]),
        last_updated=last_updated,
        severity=severity,
        source_path=rel,
        body=match.group(2).strip(),
        content_hash=hashlib.sha256(raw.encode("utf-8")).hexdigest(),
    )


def load_corpus(data_dir: Path) -> list[SourceDocument]:
    docs = [load_document(p, data_dir) for p in sorted(data_dir.rglob("*.md"))]
    seen: dict[str, str] = {}
    for doc in docs:
        if doc.id in seen:
            raise ValueError(f"Duplicate document id {doc.id}: {seen[doc.id]} and {doc.source_path}")
        seen[doc.id] = doc.source_path
    return docs


def split_sections(body: str) -> list[tuple[str, str]]:
    """Split a Markdown body on `## ` headings (ignoring headings inside code fences)."""
    sections: list[tuple[str, list[str]]] = [("Overview", [])]
    in_code = False
    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        if not in_code and line.startswith("# ") and not sections[0][1] and len(sections) == 1:
            continue  # drop the H1 title, it is already in the metadata
        if not in_code and line.startswith("## "):
            sections.append((line[3:].strip(), []))
        else:
            sections[-1][1].append(line)
    result = [(h, "\n".join(lines).strip()) for h, lines in sections]
    return [(h, text) for h, text in result if text]


def _tail(text: str, size: int) -> str:
    if size <= 0 or len(text) <= size:
        return text if size > 0 else ""
    tail = text[-size:]
    space = tail.find(" ")
    return tail[space + 1:] if space != -1 else tail


def split_long(text: str, max_chars: int, overlap: int) -> list[str]:
    """Pack paragraphs into pieces of at most ~max_chars, carrying `overlap` chars between pieces."""
    if len(text) <= max_chars:
        return [text]
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    units: list[str] = []
    for p in paragraphs:  # a single huge paragraph is split on sentence boundaries
        if len(p) <= max_chars:
            units.append(p)
        else:
            units.extend(s for s in re.split(r"(?<=[.!?])\s+", p) if s)
    pieces: list[str] = []
    current = ""
    for unit in units:
        candidate = f"{current}\n\n{unit}" if current else unit
        if len(candidate) <= max_chars or not current:
            current = candidate
            continue
        pieces.append(current)
        carry = _tail(current, overlap)
        current = f"{carry}\n\n{unit}" if carry else unit
    if current:
        pieces.append(current)
    return pieces


def chunk_document(doc: SourceDocument, max_chars: int = 1200, overlap: int = 150) -> list[Chunk]:
    chunks: list[Chunk] = []
    for heading, text in split_sections(doc.body):
        for piece in split_long(text, max_chars, overlap):
            header = (
                f"[{doc.doc_type}] {doc.id}: {doc.title}\n"
                f"Services: {', '.join(doc.services)} | Tags: {', '.join(doc.tags)}\n"
                f"Section: {heading}"
            )
            chunks.append(Chunk(
                doc_id=doc.id,
                chunk_index=len(chunks),
                heading=heading,
                content=piece,
                embed_text=f"{header}\n\n{piece}",
            ))
    return chunks
