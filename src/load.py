"""Task 3 — entry point:  python -m src.load

Init schema → load → print the reconciliation. One `with get_conn() as conn:` block
owns the transaction (commits on success, rolls back on exception).
"""

from __future__ import annotations

from pathlib import Path

from src.db import get_conn, init_schema, load_chunks

PARQUET = Path("data/chunks.parquet")


def main() -> None:
    # TODO:
    with get_conn() as conn:
        init_schema(conn)
        inserted = load_chunks(conn, PARQUET)
        cursor = conn.execute("SELECT count(*), sum(tokens) FROM chunks")
        count, token_sum = cursor.fetchone()
    #   print how many were inserted and what the table now holds
    print(f"Inserted {inserted} rows.")
    print(f"Table holds {count} rows with {token_sum} tokens.")
    #raise NotImplementedError


if __name__ == "__main__":
    main()
