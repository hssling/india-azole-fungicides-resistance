"""Post hoc checks added 29 Dec 2026 (DEV-11), corrected 31 Dec 2026 (DEV-12): habitats of the resistant isolates
against the register, and the items carrying a benchmark."""
from pathlib import Path

import pandas as pd

from caz.posthoc import benchmarks, habitats

ROOT = Path(__file__).resolve().parents[1]
FIELD = "paddy, rice and red chilli field soil"


def _csv(p):
    return pd.read_csv(ROOT / p, dtype=str).fillna("")


def _habitats():
    return habitats(_csv("data/habitat_isolations.csv"), _csv("outputs/t_register_claims.csv"),
                    pd.read_csv(ROOT / "outputs/t_change.csv"), _csv("data/study24/census_pairs.csv"))


def test_the_source_table_is_transcribed_whole():
    """Chowdhary 2012 (PMID 23285210), Table 1 reports n = 44/630 isolates (201/486 samples). Every cell is here, so
    no site can be dropped silently: the four totals must come back exactly."""
    src = _csv("data/habitat_isolations.csv")
    nums = src[["resistant_isolates", "isolates_tested", "samples_positive", "samples_tested"]].astype(int)
    assert nums.sum().tolist() == [44, 630, 201, 486]
    assert len(src) == 20 and src["habitat"].nunique() == 10
    assert set(src["used"]) == {"yes", "no"}
    assert src.loc[src["used"].eq("no"), "crop_keys"].eq("").all()
    assert src["reason"].str.len().gt(0).all()               # every row says why it is in or out
    # Bombax ceiba is the silk-cotton tree, not the cotton crop of the register
    assert src.loc[src["habitat"].str.contains("cotton"), "reason"].str.contains("Bombax ceiba").all()


def test_every_site_of_a_crop_field_habitat_is_counted():
    """The six paddy/rice/chilli sites are kept together, the five with no resistant isolate included: 12 of 290, not
    12 of 78. Keeping only the one site with resistance would overstate the association."""
    h = _habitats()
    field = h[h["habitat"].eq(FIELD)]
    assert (field["sites"] == 6).all() and (field["states"] == 6).all()
    assert (field["sites_with_resistant"] == 1).all()
    assert field.iloc[0][["resistant_isolates", "isolates_tested", "samples_positive", "samples_tested"]].tolist() == [12, 290, 77, 110]
    assert "Munger (Bihar)" == field.iloc[0]["resistant_sites"]
    for site in ("Siliguri", "Kedar and Basora", "Jajjhar", "Shillong", "Thorapadi"):
        assert site in field.iloc[0]["site_list"]
    tea = h[h["habitat"].eq("tea garden soil")].iloc[0]
    assert tea[["resistant_isolates", "isolates_tested", "samples_positive", "samples_tested"]].tolist() == [9, 51, 16, 27]
    assert tea["sites"] == 1


def test_both_crops_of_the_shared_habitat_are_shown():
    """The source table names one habitat for paddy, rice and red chilli and does not say which crop was at which
    site, so neither crop may be attributed to a site."""
    h = _habitats()
    assert sorted(h.loc[h["habitat"].eq(FIELD), "crop"]) == ["chilli", "rice"]
    assert list(h["habitat"].unique()) == [FIELD, "tea garden soil"]


def test_registrations_on_those_crops():
    h = _habitats().set_index("crop")
    assert h.loc["rice", ["azoles", "products", "high_cross_azoles", "high_cross_products"]].tolist() == [10, 67, 4, 41]
    assert h.loc["tea", ["azoles", "products", "high_cross_azoles", "high_cross_products"]].tolist() == [4, 5, 2, 2]
    assert h.loc["chilli", ["azoles", "products", "high_cross_azoles", "high_cross_products"]].tolist() == [9, 35, 2, 19]
    assert h.loc[["rice", "chilli", "tea"], "food_pairs"].tolist() == [10, 9, 4]
    assert h.loc[["rice", "chilli", "tea"], "no_explicit_mrl"].tolist() == [4, 4, 2]
    assert h.loc[["rice", "chilli", "tea"], "azoles_with_comparable_rows"].tolist() == [6, 5, 3]
    # the register says what may be used, not what was applied: no row claims more azoles than the whole register holds
    assert h["azoles"].max() <= len(pd.read_csv(ROOT / "outputs/t1_register.csv"))


def test_benchmarked_items_are_all_unmet():
    b = benchmarks(_csv("data/governance_matrix.csv")).set_index("analysis")
    a = b.loc["all benchmarked items"]
    assert [int(a[k]) for k in ("items", "distinct_benchmarks", "present", "partial", "absent", "not_found")] == [14, 8, 0, 8, 4, 2]
    e = b.loc["excluding the expired plan (f1)"]
    assert [int(e[k]) for k in ("items", "present", "partial", "absent", "not_found")] == [13, 0, 8, 3, 2]
