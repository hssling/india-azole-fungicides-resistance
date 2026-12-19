"""Q8 governance matrix: plan v0.2 rules (docs/ANALYSIS_PLAN.md, 'Q8 rules')."""
from pathlib import Path

import pandas as pd
import pytest

from caz.governance import CODES, HORIZONS, ITEMS, NO_BODY, STAGES, validate

ROOT = Path(__file__).resolve().parents[1]
REG = set(pd.read_csv(ROOT / "data/source_register.csv").source_id)


def row(**kw):
    base = dict(stage="a", item="a1", india_now="x", source_id="cibrc_guidelines", page="pdf 2", quote="q",
                benchmark="no benchmark", benchmark_source="", gap="absent", body="b",
                mandate_source="cibrc_guidelines", action="do", horizon="short")
    base.update(kw)
    return base


def full():
    return pd.DataFrame([row(stage=i[0], item=i) for i in ITEMS])


def test_constants_match_plan():
    assert STAGES == tuple("abcdefg")
    assert CODES == ("present", "partial", "absent", "not found in the documents examined")
    assert HORIZONS == ("short", "medium")
    assert ITEMS == ("a1", "a2", "b1", "b2", "b3", "c1", "d1", "d2", "d3", "e1", "e2",
                     "f1", "f2", "f3", "f4", "f5", "g1")


def test_valid_matrix_passes():
    assert validate(full(), REG) == []


def test_stages_complete():
    m = full()
    assert any("stage g" in p for p in validate(m[m.stage != "g"], REG))


def test_codes_fixed():
    m = full(); m.loc[0, "gap"] = "absent in practice"
    assert validate(m, REG)
    m = full(); m.loc[0, "horizon"] = "long"
    assert validate(m, REG)


def test_cells_sourced():
    for col, val in [("source_id", "nowhere"), ("page", ""), ("quote", ""), ("mandate_source", "nowhere")]:
        m = full(); m.loc[0, col] = val
        assert validate(m, REG), col


def test_benchmark_fixed_documents():
    m = full(); m.loc[0, ["benchmark", "benchmark_source"]] = ["x", "some_paper"]
    assert validate(m, REG)
    m = full(); m.loc[0, ["benchmark", "benchmark_source"]] = ["x", "efsa_2025"]
    assert validate(m, REG) == []


def test_no_body_rule():
    m = full(); m.loc[0, ["body", "mandate_source", "horizon"]] = [NO_BODY, "", "short"]
    assert validate(m, REG)
    m.loc[0, "horizon"] = "medium"
    assert validate(m, REG) == []


def test_actions_trace_to_gaps():
    m = full(); m.loc[0, "gap"] = "present"
    assert validate(m, REG)  # present row still carries an action
    m.loc[0, ["action", "body", "mandate_source", "horizon"]] = ["", "", "", ""]
    assert validate(m, REG) == []
    m = full(); m.loc[0, "action"] = ""
    assert validate(m, REG)


def test_reader2_agreement_recorded():
    from caz.governance import unsettled
    r1 = pd.DataFrame([dict(item="a1", gap="absent", quote="q")])
    r2 = pd.DataFrame([dict(item="a1", gap="partial", quote="q", settlement="")])
    assert unsettled(r1, r2) == ["a1"]
    r2.loc[0, "settlement"] = "narrower reading"
    assert unsettled(r1, r2) == []


@pytest.mark.skipif(not (ROOT / "data/governance_matrix.csv").exists(), reason="matrix not built yet")
def test_real_matrix_valid():
    m = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).fillna("")
    assert validate(m, REG) == []
    from caz.governance import unsettled
    r2 = pd.read_csv(ROOT / "data/governance_reader2.csv", dtype=str).fillna("")
    assert unsettled(m, r2) == []


def test_g1_matches_medicines_output():
    from caz.governance import eml_not_on_nlem
    t = pd.read_csv(ROOT / "outputs/t_medicines.csv", dtype=str).fillna("")
    missing = eml_not_on_nlem(t)
    assert missing == ["voriconazole"]
    m = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).fillna("").set_index("item")
    assert all(x in m.loc["g1", "india_now"] for x in missing)
    assert m.loc["g1", "gap"] == ("present" if not missing else "partial")
