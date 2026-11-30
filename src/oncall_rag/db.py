"""PostgreSQL + pgvector storage: schema management, upserts and vector similarity search."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np
import psycopg
from pgvector.psycopg import register_vector

from .chunking import Chunk, SourceDocument


@dataclass
class SearchHit:
    chunk_id: int
    doc_id: str
    title: str
    doc_type: str
    services: list[str]
    severity: str | None
    source_path: str
    heading: str
    content: str
    score: float  # cosine similarity in [-1, 1]


def connect(database_url: str) -> psycopg.Connection:
    conn = psycopg.connect(database_url, autocommit=True)
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
    return conn


def get_meta(conn: psycopg.Connection) -> dict[str, str]:
    exists = conn.execute("SELECT to_regclass('rag_meta') IS NOT NULL").fetchone()[0]
    if not exists:
        return {}
    return dict(conn.execute("SELECT key, value FROM rag_meta").fetchall())


def reset_schema(conn: psycopg.Connection) -> None:
    conn.execute("DROP TABLE IF EXISTS chunks, documents, rag_meta CASCADE")


def init_schema(conn: psycopg.Connection, embedding_model: str, dim: int) -> None:
    meta = get_meta(conn)
    if meta and (meta.get("embedding_model") != embedding_model or meta.get("embedding_dim") != str(dim)):
        raise RuntimeError(
            f"Database was built with {meta.get('embedding_model')} ({meta.get('embedding_dim')}-d), "
            f"but current config is {embedding_model} ({dim}-d). Re-run ingestion with --reset."
        )
    with conn.transaction():
        conn.execute("CREATE TABLE IF NOT EXISTS rag_meta (key text PRIMARY KEY, value text NOT NULL)")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id            text PRIMARY KEY,
                title         text NOT NULL,
                doc_type      text NOT NULL,
                services      text[] NOT NULL DEFAULT '{}',
                tags          text[] NOT NULL DEFAULT '{}',
                severity      text,
                owner_team    text NOT NULL,
                last_updated  date NOT NULL,
                source_path   text NOT NULL,
                content_hash  text NOT NULL,
                ingested_at   timestamptz NOT NULL DEFAULT now()
            )""")
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS chunks (
                id           bigserial PRIMARY KEY,
                doc_id       text NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                chunk_index  int  NOT NULL,
                heading      text NOT NULL,
                content      text NOT NULL,
                embedding    vector({int(dim)}) NOT NULL,
                UNIQUE (doc_id, chunk_index)
            )""")
        conn.execute("CREATE INDEX IF NOT EXISTS chunks_embedding_hnsw ON chunks "
                     "USING hnsw (embedding vector_cosine_ops)")
        conn.execute("CREATE INDEX IF NOT EXISTS documents_services_gin ON documents USING gin (services)")
        conn.execute("CREATE INDEX IF NOT EXISTS documents_doc_type ON documents (doc_type)")
        for key, value in (("embedding_model", embedding_model), ("embedding_dim", str(dim))):
            conn.execute("INSERT INTO rag_meta (key, value) VALUES (%s, %s) "
                         "ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value", (key, value))


def existing_hashes(conn: psycopg.Connection) -> dict[str, str]:
    return dict(conn.execute("SELECT id, content_hash FROM documents").fetchall())


def replace_document(conn: psycopg.Connection, doc: SourceDocument, chunks: Sequence[Chunk],
                     vectors: Sequence[Sequence[float]]) -> None:
    """Atomically (re)write a document and all of its chunks."""
    with conn.transaction():
        conn.execute("DELETE FROM documents WHERE id = %s", (doc.id,))
        conn.execute(
            """INSERT INTO documents (id, title, doc_type, services, tags, severity, owner_team,
                                      last_updated, source_path, content_hash)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (doc.id, doc.title, doc.doc_type, doc.services, doc.tags, doc.severity, doc.owner_team,
             doc.last_updated, doc.source_path, doc.content_hash),
        )
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO chunks (doc_id, chunk_index, heading, content, embedding) VALUES (%s, %s, %s, %s, %s)",
                [(c.doc_id, c.chunk_index, c.heading, c.content, np.asarray(v, dtype=np.float32))
                 for c, v in zip(chunks, vectors)],
            )


def delete_documents(conn: psycopg.Connection, ids: Iterable[str]) -> None:
    ids = list(ids)
    if ids:
        conn.execute("DELETE FROM documents WHERE id = ANY(%s::text[])", (ids,))


def search(conn: psycopg.Connection, query_vector: Sequence[float], k: int = 5,
           doc_types: Sequence[str] | None = None, services: Sequence[str] | None = None) -> list[SearchHit]:
    """Top-k chunks by cosine similarity, optionally filtered by document metadata."""
    where, params = [], {"vec": np.asarray(query_vector, dtype=np.float32), "k": k}
    if doc_types:
        where.append("d.doc_type = ANY(%(doc_types)s::text[])")
        params["doc_types"] = list(doc_types)
    if services:
        where.append("d.services && %(services)s::text[]")
        params["services"] = list(services)
    where_sql = f"WHERE {' AND '.join(where)}" if where else ""
    sql = f"""
        SELECT c.id, d.id, d.title, d.doc_type, d.services, d.severity, d.source_path,
               c.heading, c.content, 1 - (c.embedding <=> %(vec)s) AS score
        FROM chunks c JOIN documents d ON d.id = c.doc_id
        {where_sql}
        ORDER BY c.embedding <=> %(vec)s
        LIMIT %(k)s"""
    with conn.transaction():
        conn.execute("SET LOCAL hnsw.ef_search = 100")
        rows = conn.execute(sql, params).fetchall()
    return [SearchHit(*row[:-1], score=float(row[-1])) for row in rows]


def stats(conn: psycopg.Connection) -> dict:
    meta = get_meta(conn)
    if not meta:
        return {"documents": 0, "chunks": 0, "by_type": {}, "services": [], **meta}
    docs = conn.execute("SELECT count(*) FROM documents").fetchone()[0]
    chunks = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
    by_type = dict(conn.execute("SELECT doc_type, count(*) FROM documents GROUP BY 1 ORDER BY 1").fetchall())
    services = [r[0] for r in conn.execute(
        "SELECT DISTINCT unnest(services) AS s FROM documents ORDER BY s").fetchall()]
    return {"documents": docs, "chunks": chunks, "by_type": by_type, "services": services, **meta}
