"""Every quote in the governance matrix is found verbatim in its source (case, spacing and punctuation ignored).

Source files are public downloads kept out of the archive (data_raw/), so the test skips any item whose source file is not
present; OCR text (data/ocr/<source_id>/) is used for image-only pages. Quotes joined by '...' are checked part by part.
"""
import re
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
REG = pd.read_csv(ROOT / "data/source_register.csv", dtype=str).fillna("")
FILES = dict(zip(REG.source_id, REG.file))
MATRIX = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).fillna("")


def norm(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", t.lower())


def source_text(sid: str) -> str | None:
    parts = [p.read_text(encoding="utf-8") for p in sorted((ROOT / "data/ocr" / sid).glob("*.txt"))]
    f = ROOT / FILES.get(sid, "") if FILES.get(sid) else None
    if f is not None and f.is_file():
        if f.suffix == ".pdf":
            fitz = pytest.importorskip("fitz")
            parts += [p.get_text() for p in fitz.open(f)]
        elif f.suffix in (".xlsx", ".xls"):
            parts += [" ".join(map(str, d.values.ravel())) for d in pd.read_excel(f, sheet_name=None, header=None).values()]
        else:
            parts.append(f.read_text(encoding="utf-8", errors="ignore"))
    elif not parts:
        return None
    return norm(" ".join(parts))


@pytest.mark.parametrize("item", MATRIX["item"].tolist())
def test_quote_is_verbatim_in_source(item):
    r = MATRIX[MATRIX["item"] == item].iloc[0]
    text = source_text(r["source_id"])
    if text is None:
        pytest.skip(f"source file for {r['source_id']} not present")
    quote = r["quote"].strip('"')
    assert quote, f"{item}: no quote"
    pieces = [q for q in re.split(r"\s*(?:\.\.\.|…)\s*", quote) if len(q) > 15] or [quote]
    missing = [q[:70] for q in pieces if norm(q) not in text]
    assert not missing, f"{item}: not found in {r['source_id']}: {missing}"
