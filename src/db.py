"""Task 3 — connection, schema, loader.

Fill in the three function bodies. Two rules, both non-negotiable:
  1. Placeholders, never f-strings, in SQL.
  2. `with` blocks own the transaction — no manual conn.commit().
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb

MIGRATION = Path(__file__).resolve().parents[1] / "migrations" / "001_init.sql"

# content_hash is the identity (S01); ON CONFLICT makes a re-run free.
INSERT_SQL = """
    INSERT INTO chunks
        (doc_id, source_path, chunk_id, text, tokens, content_hash, metadata)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (content_hash) DO NOTHING
"""


def get_conn() -> psycopg.Connection:
    """Open a connection using DATABASE_URL from .env."""
    # TODO: load_dotenv(), then return psycopg.connect(os.environ["DATABASE_URL"])
    load_dotenv()
    return psycopg.connect(os.environ["DATABASE_URL"])


def init_schema(conn: psycopg.Connection) -> None:
    """Run migrations/001_init.sql."""
    migration_sql = MIGRATION.read_text(encoding="utf-8")
    with conn.cursor() as cur:
        cur.execute(migration_sql)
    # TODO: read MIGRATION, execute it with a cursor.
    #raise NotImplementedError


def load_chunks(conn: psycopg.Connection, parquet_path: str | Path) -> int:
    """Read the Parquet ledger and UPSERT it. Return the number of rows inserted.

    Hints:
      - build a list of 7-tuples, one per row (cast numpy ints with int(...))
      - metadata is a JSON *string* in Parquet → json.loads(...) then Jsonb(...)
      - count rows before and after; return the difference
    """
    # TODO
    with conn.cursor() as cur:
        # read the Parquet into a DataFrame
        df = pd.read_parquet(parquet_path)
        # count rows before
        cur.execute("SELECT count(*) FROM chunks")
        before_count = cur.fetchone()[0]
        # build a list of 7-tuples for insertion
        rows_to_insert = [
            (
                d.doc_id,
                d.source_path,
                int(d.chunk_id),
                d.text,
                int(d.tokens),
                d.content_hash,
                json.dumps(d.metadata, default=str) 
            )
            for _, d in df.iterrows()
        ]
        # execute many inserts
        cur.executemany(INSERT_SQL, rows_to_insert)
        # count rows after
        cur.execute("SELECT count(*) FROM chunks")
        after_count = cur.fetchone()[0]
        return after_count - before_count
    #raise NotImplementedError

def prune_chunks(conn, parquet_path) -> int:
    """Add `prune_chunks(conn, parquet_path) -> int` to `src/db.py`: compare the `content_hash`
    set in the table against a fresh Parquet build, `DELETE` the difference, return rows
    removed. **Think first:** why is this safe *only because* ingestion is idempotent?"""
    
    with conn.cursor() as cur:
        # read the Parquet into a DataFrame
        df = pd.read_parquet(parquet_path)
        # extract content_hash values into a set
        content_hashes = set(df['content_hash'])
        # execute DELETE statement with NOT IN clause
        cur.execute(
            "DELETE FROM chunks WHERE content_hash NOT IN %s",
            (tuple(content_hashes),)
        )
        return cur.rowcount  
    #raise NotImplementedError