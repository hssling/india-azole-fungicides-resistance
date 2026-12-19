"""Task 6: paper tables (plan v0.2 'Display items')."""
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def test_table1_totals_equal_v1():
    t1 = pd.read_csv(OUT / "table1_register_use.csv")
    v1 = pd.read_csv(OUT / "t1_register.csv")
    body = t1[t1.azole != "Total"]
    assert len(body) == 18 == len(v1)
    assert (body.products.values == v1.products.values).all()
    assert body.food_uses_without_mrl.sum() == v1.food_uses_without_mrl.sum() == 72
    tot = t1[t1.azole == "Total"].iloc[0]
    assert tot.products == 102 and tot.crops == 31 and tot.food_uses_without_mrl == 72 and tot.food_uses == 133
    ch = pd.read_csv(OUT / "t_change.csv").set_index("azole")
    for a, r in body.set_index("azole").iterrows():
        if a in ch.index:
            if pd.notna(ch.loc[a, "last_t"]):
                assert float(r.use_2024_25_all) == pytest.approx(ch.loc[a, "last_t"], abs=0.05)


def test_table3_is_non_present_rows():
    m = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str)
    t3 = pd.read_csv(OUT / "table3_governance.csv", dtype=str)
    assert list(t3["item"]) == list(m[m.gap != "present"]["item"])


def test_table2_has_networks_and_plans():
    t2 = pd.read_csv(OUT / "table2_surveillance_plans.csv", dtype=str)
    assert set(t2.panel) == {"A", "B", "C"}
    assert (t2.panel == "B").sum() == 5 and (t2.panel == "C").sum() == 2
    assert t2.document.str.contains("INFAAR").any()
    delhi = t2[t2.document.str.startswith("Delhi")].iloc[0]
    assert delhi.aspergillus_or_fungicides == "term only"


def test_no_nan_text():
    for f in ("table1_register_use.csv", "table2_surveillance_plans.csv", "table3_governance.csv"):
        assert "nan" not in (OUT / f).read_text(encoding="utf-8").lower().replace("nanoparticle", ""), f


def test_table1_total_has_no_summed_consumption_and_rows_counted():
    t1 = pd.read_csv(OUT / "table1_register_use.csv", dtype=str).fillna("")
    tot = t1[t1.azole == "Total"].iloc[0]
    for c in ("use_2021_22_all", "use_2024_25_all", "use_2021_22_single", "use_2024_25_single"):
        assert tot[c] == "–", c  # sums across azoles double count two-azole mixtures
    ch = pd.read_csv(OUT / "t_change.csv").set_index("azole")
    body = t1[t1.azole != "Total"].set_index("azole")
    for a in ch.index:
        assert int(body.loc[a, "rows_matched_all"]) == ch.loc[a, "rows_matched"]
        assert int(body.loc[a, "rows_unmatched_all"]) == ch.loc[a, "rows_unmatched"]
