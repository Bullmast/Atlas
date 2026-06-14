import hashlib
from pydoc import text
from numpy import size
import pandas as pd
import tiktoken
ENC = tiktoken.get_encoding("cl100k_base")
def chunk_text(text: str, size: int=500, overlap: int=50) -> list[str]:
    assert overlap < size, "overlap must be < size"
    tokens = ENC.encode(text)
    step = size - overlap
    return [
        ENC.decode(tokens[i : i + size])
        for i in range(0, len(tokens), step)
    ]

def explode_to_chunks(docs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, d in docs.iterrows():
        for i, c in enumerate(chunk_text(d.text)):
            t_count = len(ENC.encode(c))
            if t_count < 100: continue # drop short tail chunks
            rows.append({
                "doc_id": d.doc_id, "source_path": d.source_path,
                "chunk_id": i, "text": c, "tokens": t_count,
                "content_hash": hashlib.sha256(c.encode()).hexdigest(),
                "metadata": d.metadata,
            })
    return pd.DataFrame(rows)