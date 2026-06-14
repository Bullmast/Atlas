import pandas as pd
from pathlib import Path
PARQUET = Path("data/chunks.parquet")
EXPECTED_COLS = {
"doc_id", "source_path", "chunk_id", "text",
"tokens", "content_hash", "metadata",
}
def test_chunks_parquet():
    assert PARQUET.exists(), "chunks.parquet missing"
    df = pd.read_parquet(PARQUET)
    # 1. file reads back cleanly (the line above)
    # 2. schema
    assert EXPECTED_COLS <= set(df.columns), "schema mismatch"
    # 3. no empties · no dup hashes
    assert (df.text.str.strip() != "").all(), "empty chunks"
    assert df.content_hash.is_unique, "duplicate hashes"
    # 4. token range
    assert ((df.tokens >= 100) & (df.tokens <= 600)).all(), "tokens out of range"
    # 5. natural text — eyeball a random chunk
    print(df.sample(1).iloc[0].text[:200]) # human eye check