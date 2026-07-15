-- Task 2 — the document ledger as a table with teeth.
--
-- Fill in the TODOs. Goal: the seven Session 01 ledger columns + a nullable vector
-- slot, with the S01 acceptance criteria expressed as constraints. Keep every
-- statement IF NOT EXISTS so the migration is safe to re-run.

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS chunks (
    doc_id        TEXT    NOT NULL,
    source_path   TEXT    NOT NULL,
    chunk_id      INTEGER NOT NULL,
    text          TEXT    NOT NULL CHECK (text <> ''),
    tokens        INTEGER NOT NULL CHECK (tokens BETWEEN 100 AND 600),
    content_hash  TEXT    NOT NULL UNIQUE,
    metadata      JSONB   NOT NULL,
    embedding     VECTOR(1536),  -- TODO: nullable on purpose — Session 08 fills it
    PRIMARY KEY (doc_id, chunk_id)-- TODO: PRIMARY KEY (doc_id, chunk_id)
);

-- TODO: B-tree index on doc_id  (free, exact lookups — citation joins in S09)
CREATE INDEX IF NOT EXISTS chunks_doc_id_idx ON chunks (doc_id);
-- TODO: HNSW index on embedding using vector_cosine_ops  (ANN; buildable on empty table)
CREATE INDEX IF NOT EXISTS chunks_embedding_idx ON chunks USING hnsw (embedding vector_cosine_ops);