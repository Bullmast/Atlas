from pathlib import Path
import pandas as pd
from pypdf import PdfReader
import frontmatter

def read_pdf(p: Path) -> tuple[str, dict]:
    pages = [pg.extract_text() or "" for pg in PdfReader(p).pages]
    return "\n".join(pages), {"format": "pdf", "pages": len(pages)}

def read_md(p: Path) -> tuple[str, dict]:
    post = frontmatter.load(p)
    return post.content, {"format": "md", **dict(post.metadata)}

def read_txt(p: Path) -> tuple[str, dict]:
    return p.read_text(encoding="utf-8"), {"format": p.suffix.lstrip(".")}

READERS = {
".pdf": read_pdf, ".md": read_md,
".txt": read_txt, ".json": read_txt, ".jsonl": read_txt,
}

def load_folder(folder: str) -> pd.DataFrame:
    rows = []
    for p in Path(folder).rglob("*"):
        if p.suffix.lower() not in READERS: continue
        try:
            text, meta = READERS[p.suffix.lower()](p)
            rows.append({
            "doc_id": p.stem,
            "source_path": str(p),
            "text": text,
            "metadata": meta,
            })
        except Exception as e:
            print(f"skip {p.name}: {e}")
    return pd.DataFrame(rows)