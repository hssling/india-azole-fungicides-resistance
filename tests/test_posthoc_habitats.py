"""Post hoc checks added 29 Dec 2026 (DEV-11): habitats of resistant isolates against the register; benchmarked items."""
from pathlib import Path

import pandas as pd

from caz.posthoc import benchmarks, habitats

ROOT = Path(__file__).resolve().parents[1]


def _csv(p):
    return pd.read_csv(ROOT / p, dtype=str).fillna("")


def _habitats():
    return habitats(_csv("data/habitat_isolations.csv"), _csv("outputs/t_register_claims.csv"),
                    pd.read_csv(ROOT / "outputs/t_change.csv"), _csv("data/study24/census_pairs.csv")).set_index("crop")


def test_only_registered_crops_are_carried_through():
    """Habitats that are not a registered crop (hospital garden, ward air, bird droppings, silk-cotton tree) are excluded."""
    src = _csv("data/habitat_isolations.csv")
    assert set(src["used"]) == {"yes", "no"}
    assert list(_habitats().index) == ["rice", "tea", "chilli"]
    excluded = src[src["used"].eq("no")]
    assert len(excluded) == 4 and (excluded["crop_key"] == "").all()
    assert excluded["reason"].str.len().gt(0).all()          # every exclusion carries its reason
    # Bombax ceiba is the silk-cotton tree, not the cotton crop of the register
    assert "Bombax ceiba" in " ".join(excluded["habitat"])


def test_isolation_counts_match_the_source_table():
    """Chowdhary 2012 (PMID 23285210), Table 1: resistant isolates / isolates tested (samples positive / samples tested)."""
    h = _habitats()
    assert h.loc["rice", ["resistant_isolates", "isolates_tested", "samples_positive", "samples_tested"]].tolist() == [12, 78, 26, 33]
    assert h.loc["tea", ["resistant_isolates", "isolates_tested", "samples_positive", "samples_tested"]].tolist() == [9, 51, 16, 27]
    assert h.loc["chilli", ["resistant_isolates", "isolates_tested", "samples_positive", "samples_tested"]].tolist() == [0, 4, 2, 13]


def test_registrations_on_those_crops():
    h = _habitats()
    assert h.loc["rice", ["azoles", "products", "high_cross_azoles", "high_cross_products"]].tolist() == [10, 67, 4, 41]
    assert h.loc["tea", ["azoles", "products", "high_cross_azoles", "high_cross_products"]].tolist() == [4, 5, 2, 2]
    assert h.loc["chilli", ["azoles", "products", "high_cross_azoles", "high_cross_products"]].tolist() == [9, 35, 2, 19]
    assert h.loc[["rice", "tea", "chilli"], "food_pairs"].tolist() == [10, 4, 9]
    assert h.loc[["rice", "tea", "chilli"], "no_explicit_mrl"].tolist() == [4, 2, 4]
    assert h.loc[["rice", "tea", "chilli"], "azoles_with_comparable_rows"].tolist() == [6, 3, 5]
    # the register says what may be used, not what was applied: no row claims more azoles than the whole register holds
    assert h["azoles"].max() <= len(pd.read_csv(ROOT / "outputs/t1_register.csv"))


def test_benchmarked_items_are_all_unmet():
    b = benchmarks(_csv("data/governance_matrix.csv")).set_index("analysis")
    a = b.loc["all benchmarked items"]
    assert [int(a[k]) for k in ("items", "distinct_benchmarks", "present", "partial", "absent", "not_found")] == [14, 8, 0, 8, 4, 2]
    e = b.loc["excluding the expired plan (f1)"]
    assert [int(e[k]) for k in ("items", "present", "partial", "absent", "not_found")] == [13, 0, 8, 3, 2]
