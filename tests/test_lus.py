"""Table 10 parse (Land Use Statistics 2023-24): published totals reproduce from the parsed parts."""
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "t_lus_area_2023-24.csv"


@pytest.mark.skipif(not OUT.exists(), reason="run src/07_states.py first")
def test_totals_reproduce():
    d = pd.read_csv(OUT)
    w = d.pivot_table(index="state", columns="col", values="kha", aggfunc="sum").fillna(0)
    assert len(w) >= 34
    for total, parts in ((15, [10, 14]), (83, [48, 82]), (60, list(range(49, 60))), (66, list(range(61, 66)))):
        diff = (w[total] - w[parts].sum(axis=1)).abs()
        assert (diff <= 2.5).mean() >= 0.95, (total, diff[diff > 2.5].to_dict())
