"""Post hoc checks added after the 20 Dec 2026 pre-submission review (DEV-8): exploratory, not in plan v0.2."""
from pathlib import Path

import pandas as pd

from caz.posthoc import coverage, sensitivity

ROOT = Path(__file__).resolve().parents[1]


def _inputs():
    claims = pd.read_csv(ROOT / "outputs/t_register_claims.csv", dtype=str).fillna("")
    ch = pd.read_csv(ROOT / "outputs/t_change.csv")
    cs = pd.read_csv(ROOT / "outputs/t_change_single.csv")
    pairs = pd.read_csv(ROOT / "data/study24/census_pairs.csv", dtype=str).fillna("")
    return claims, ch, cs, pairs


def test_coverage_chain_and_mrl_overlap():
    c = coverage(*_inputs()).set_index("group")
    assert list(c.index) == ["comparable rows at both endpoints", "listed, no comparable rows", "not listed", "all registered"]
    assert c.loc["all registered", ["azoles", "food_pairs", "no_explicit_mrl"]].tolist() == [18, 133, 72]
    assert c.loc["comparable rows at both endpoints", ["azoles", "food_pairs", "no_explicit_mrl"]].tolist() == [8, 92, 38]
    assert c.loc["listed, no comparable rows", ["azoles", "food_pairs", "no_explicit_mrl"]].tolist() == [2, 11, 10]
    assert c.loc["not listed", ["azoles", "food_pairs", "no_explicit_mrl"]].tolist() == [8, 30, 24]
    assert int(c.loc["comparable rows at both endpoints", "comparable_single_active"]) == 7


def test_sensitivity_excluding_unresolved_items():
    m = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).fillna("")
    s = sensitivity(m).set_index("analysis")
    p, e = s.loc["primary"], s.loc["excluding not found"]
    assert (int(p["items"]), int(p["no_body"]), p["short"]) == (15, 8, "d3, e2, g1")
    assert (int(e["items"]), int(e["no_body"]), e["short"]) == (12, 6, "d3, g1")
