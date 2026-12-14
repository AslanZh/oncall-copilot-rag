"""Load the annotated dataset, chunk it, embed the chunks and upsert them into pgvector.

Usage:
    python scripts/ingest.py            # incremental: only new/changed documents are re-embedded
    python scripts/ingest.py --reset    # drop and rebuild everything (needed after changing embedding model)
    python scripts/ingest.py --dry-run  # parse + chunk only, no DB / API calls
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from rich.console import Console  # noqa: E402
from rich.table import Table  # noqa: E402

from oncall_rag import db  # noqa: E402
from oncall_rag.chunking import chunk_document, load_corpus  # noqa: E402
from oncall_rag.config import get_settings  # noqa: E402
from oncall_rag.embeddings import get_embedding_client  # noqa: E402
from oncall_rag.enrich import QuestionCache, enrich_chunks  # noqa: E402
from oncall_rag.llm import LLMClient  # noqa: E402

console = Console()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reset", action="store_true", help="drop all tables before ingesting")
    parser.add_argument("--force", action="store_true", help="re-embed documents even if unchanged")
    parser.add_argument("--dry-run", action="store_true", help="only parse and chunk, print statistics")
    args = parser.parse_args()

    settings = get_settings()
    docs = load_corpus(settings.data_dir)
    chunked = {d.id: chunk_document(d, settings.chunk_max_chars, settings.chunk_overlap_chars) for d in docs}

    table = Table(title=f"Dataset: {settings.data_dir}")
    for col in ("id", "type", "services", "chunks", "chars"):
        table.add_column(col)
    for d in docs:
        table.add_row(d.id, d.doc_type, ", ".join(d.services), str(len(chunked[d.id])),
                      str(sum(len(c.content) for c in chunked[d.id])))
    console.print(table)
    total_chunks = sum(len(c) for c in chunked.values())
    console.print(f"[bold]{len(docs)} documents -> {total_chunks} chunks[/bold]")
    if args.dry_run:
        return 0

    embedder = get_embedding_client(settings)
    console.print(f"Embedding model: [cyan]{embedder.model}[/cyan] ({embedder.dim}-d), "
                  f"DB: [cyan]{settings.database_url.rsplit('@', 1)[-1]}[/cyan]")

    with db.connect(settings.database_url) as conn:
        if args.reset:
            db.reset_schema(conn)
            console.print("[yellow]Schema dropped.[/yellow]")
        db.init_schema(conn, embedder.model, embedder.dim)

        stored = db.existing_hashes(conn)
        stale = set(stored) - {d.id for d in docs}
        db.delete_documents(conn, stale)
        todo = [d for d in docs if args.force or stored.get(d.id) != d.content_hash]
        console.print(f"Unchanged: {len(docs) - len(todo)}, to embed: {len(todo)}, removed: {len(stale)}")

        started = time.perf_counter()
        llm = cache = None
        if settings.enrich_chunks and todo:
            llm, cache = LLMClient(settings), QuestionCache(settings.enrich_cache)
            console.print(f"Enriching chunks with {settings.enrich_questions} generated questions each "
                          f"(LLM [cyan]{llm.model}[/cyan], cache {settings.enrich_cache.name})")
        for doc in todo:
            chunks = chunked[doc.id]
            if llm:
                chunks, generated = enrich_chunks(doc, chunks, llm, cache, settings.enrich_questions)
                if generated:
                    cache.save()
            vectors = embedder.embed([c.embed_text for c in chunks], kind="document")
            db.replace_document(conn, doc, chunks, vectors)
            console.print(f"  [green]✓[/green] {doc.id:<14} {len(chunks):>2} chunks  {doc.title}")
        console.print(f"Done in {time.perf_counter() - started:.1f}s")
        s = db.stats(conn)
        console.print(f"[bold]DB now holds {s['documents']} documents / {s['chunks']} chunks[/bold] {s['by_type']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
