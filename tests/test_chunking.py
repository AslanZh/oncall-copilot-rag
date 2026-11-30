import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from oncall_rag.chunking import (  # noqa: E402
    DOC_TYPES, chunk_document, load_corpus, load_document, split_long, split_sections,
)

DATA = ROOT / "data" / "raw"


@pytest.fixture(scope="module")
def corpus():
    return load_corpus(DATA)


def test_corpus_is_annotated_and_representative(corpus):
    assert len(corpus) >= 20
    assert {d.doc_type for d in corpus} == DOC_TYPES
    for d in corpus:
        assert d.services and d.tags and d.owner_team, d.id
        assert d.id.split("-")[0] in {"RB", "PM", "SVC", "POL"}


def test_every_document_produces_bounded_chunks(corpus):
    for d in corpus:
        chunks = chunk_document(d, max_chars=1200, overlap=150)
        assert chunks, d.id
        assert [c.chunk_index for c in chunks] == list(range(len(chunks)))
        for c in chunks:
            assert len(c.content) <= 1200 + 150 + 2, (d.id, c.heading)
            assert d.title in c.embed_text and c.heading in c.embed_text


def test_split_sections_ignores_headings_in_code():
    body = "# Title\nintro\n\n## A\ntext a\n```\n## not a heading\n```\n## B\ntext b"
    assert [h for h, _ in split_sections(body)] == ["Overview", "A", "B"]


def test_split_long_packs_with_overlap():
    text = "\n\n".join(f"Paragraph {i} " + "word " * 40 for i in range(10))
    pieces = split_long(text, max_chars=500, overlap=60)
    assert len(pieces) > 1
    assert all(len(p) <= 500 + 60 + 2 for p in pieces)


def test_front_matter_validation(tmp_path):
    bad = tmp_path / "bad.md"
    bad.write_text("---\nid: X-1\ntitle: t\n---\nbody", encoding="utf-8")
    with pytest.raises(ValueError, match="missing front matter fields"):
        load_document(bad)


def test_eval_set_points_to_existing_documents(corpus):
    ids = {d.id for d in corpus}
    lines = (ROOT / "data" / "eval" / "questions.jsonl").read_text(encoding="utf-8").splitlines()
    items = [json.loads(line) for line in lines if line.strip()]
    assert len(items) >= 20
    for item in items:
        assert set(item["expected_doc_ids"]) <= ids, item
