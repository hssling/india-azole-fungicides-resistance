"""Q6 (plan v0.2): settle the two readers' medicine-list extractions -> outputs/t_medicines.csv. Run: PYTHONPATH=src python src/06_medicines.py"""
from pathlib import Path

import pandas as pd

from caz.medicines import apply_corrections, settle

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    r1 = pd.read_csv(ROOT / "data/medicines_extract.csv", dtype=str).fillna("")
    r2 = pd.read_csv(ROOT / "data/medicines_reader2.csv", dtype=str).fillna("")
    out = settle(r1.drop(columns=["note"], errors="ignore"), r2)
    out = apply_corrections(out, pd.read_csv(ROOT / "data/medicines_corrections.csv", dtype=str).fillna(""))
    out.to_csv(ROOT / "outputs/t_medicines.csv", index=False, lineterminator="\n")
    print(out.settled_by.value_counts().to_dict())
    print(out.pivot(index="medicine", columns="list_id", values="listed").to_string())
