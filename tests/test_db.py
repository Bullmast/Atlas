"""Task 6 — the 5 acceptance criteria as pytest.

The connection fixture is given: it connects (skipping cleanly if the DB is down),
creates the schema, and loads the ledger — so each test just asserts. Fill in the
five test bodies. Run the suite against a fresh container:

    docker compose down -v && docker compose up -d && python -m src.load && pytest tests/test_db.py -v
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import psycopg
import pytest

from src.db import get_conn, init_schema, load_chunks

PARQUET = Path(__file__).resolve().parents[1] / "data" / "chunks.parquet"


@pytest.fixture(scope="session")
def conn():
    try:
        c = get_conn()
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"no database — is atlas-db up and DATABASE_URL set? ({e})")
    init_schema(c)
    load_chunks(c, PARQUET)
    c.commit()
    yield c
    c.rollback()
    c.close()


def test_01_vector_extension_ready(conn):
    """01 — the pgvector extension is installed."""
    # TODO: SELECT extversion FROM pg_extension WHERE extname='vector'; assert a row.
    cursor = conn.execute("SELECT extversion FROM pg_extension WHERE extname='vector'")
    assert cursor.fetchone() is not None, "pgvector extension isn't installed"
    #raise NotImplementedError


def test_02_schema_has_teeth(conn):
    """02 — the 8 columns + types exist, and CHECK rejects tokens=50."""
    # TODO: inspect information_schema.columns; assert metadata is jsonb, etc.
    cursor = conn.execute("SELECT column_name, data_type, udt_name FROM information_schema.columns WHERE table_name='chunks'")
    rows = cursor.fetchall()

    assert len(rows) == 8, "Expected 8 columns"

    for row in rows:
        column_name, data_type, udt_name = row
        if column_name == "metadata":
            assert data_type == "jsonb", "metadata column should be of type jsonb"
        elif column_name == "tokens":
            assert data_type == "integer", "tokens column should be of type integer"
        elif column_name == "text":
            assert data_type == "text", "text column should be of type text"
        elif column_name == "doc_id":
            assert data_type == "text", "doc_id column should be of type text"
        elif column_name == "source_path":
            assert data_type == "text", "source_path column should be of type text"
        elif column_name == "chunk_id":
            assert data_type == "integer", "chunk_id column should be of type integer"
        elif column_name == "content_hash":
            assert data_type == "text", "content_hash column should be of type text"
        elif column_name == "embedding":
            assert data_type == "USER-DEFINED" and udt_name == "vector", "embedding column should be of type vector"
        else:
            raise AssertionError(f"Unexpected column: {column_name}")
    
    # TODO: with pytest.raises(psycopg.errors.CheckViolation): insert a tokens=50 row
    #       inside  `with conn.transaction():`  so it rolls back cleanly.
    with pytest.raises(psycopg.errors.CheckViolation):
        with conn.transaction():
            conn.execute(
                "INSERT INTO chunks (doc_id, source_path, chunk_id, text, tokens, content_hash, metadata) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                ("test_doc", "test_path", 1, "test_text", 50, "test_hash", "{}")
            )
    #raise NotImplementedError


def test_03_loader_is_idempotent(conn):
    """03 — a second load inserts 0 rows; the count is unchanged."""
    # TODO: count, load_chunks again, count; assert inserted == 0 and counts equal.
    inserted_before = load_chunks(conn, PARQUET)
    test_count_before = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
    inserted_after = load_chunks(conn, PARQUET)
    test_count_after = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
    assert inserted_before == 0
    assert test_count_before == test_count_after
    #raise NotImplementedError


def test_04_counts_reconcile(conn):
    """04 — table row count and token sum equal the Parquet's."""
    # TODO: compare SELECT count(*), sum(tokens) against the Parquet.
    parquet_df = pd.read_parquet(PARQUET)
    parquet_count = len(parquet_df)
    parquet_token_sum = parquet_df['tokens'].sum()
    with conn.cursor() as cur:
        cur.execute("SELECT count(*), sum(tokens) FROM chunks")
        table_count, table_token_sum = cur.fetchone()
    assert parquet_count == table_count, f"Row count mismatch: Parquet={parquet_count}, Table={table_count}"
    assert parquet_token_sum == table_token_sum, f"Token sum mismatch: Parquet={parquet_token_sum}, Table={table_token_sum}"
    #raise NotImplementedError


def test_05_indexes_exist_and_query_runs(conn):
    """05 — B-tree on doc_id + HNSW on embedding; metadata filter query is valid."""
    # TODO: read pg_indexes for the two indexes; run the metadata->>'format' query.
    with conn.cursor() as cur:
        # Check for B-tree index on doc_id
        cur.execute("SELECT indexname FROM pg_indexes WHERE tablename='chunks' AND indexdef LIKE '%USING btree (doc_id)%'")
        btree_index = cur.fetchone()
        assert btree_index is not None, "B-tree index on doc_id does not exist"

        # Check for HNSW index on embedding
        cur.execute("SELECT indexname FROM pg_indexes WHERE tablename='chunks' AND indexdef LIKE '%USING hnsw (embedding)%'")
        hnsw_index = cur.fetchone()
        assert hnsw_index is not None, "HNSW index on embedding does not exist"

        # Run a query filtering by metadata->>'format'
        cur.execute("SELECT * FROM chunks WHERE metadata->>'format' = 'pdf' LIMIT 1")
        result = cur.fetchone()
        assert result is not None, "Query filtering by metadata->>'format' did not return any results"
    #raise NotImplementedError
