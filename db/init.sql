-- Runs once, when the Docker volume is first created.
-- Tables are created by scripts/ingest.py because the vector dimension depends on the embedding model.
CREATE EXTENSION IF NOT EXISTS vector;
