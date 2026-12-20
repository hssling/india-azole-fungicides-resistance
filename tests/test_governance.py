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


def test_matrix_totals_after_author_check():
    m = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).fillna("")
    assert m.gap.value_counts().to_dict() == {"partial": 10, "absent": 4, "not found in the documents examined": 2,
                                              "present": 1}
    assert m.set_index("item").loc["e2", "gap"] == "not found in the documents examined"
    ac = pd.read_csv(ROOT / "data/governance_author_check.csv", dtype=str)
    assert list(ac.item) == list(ITEMS)


@pytest.mark.skipif(not (ROOT / "data_raw/dppqs_pesticidewise_consumption_2021-26.xlsx").exists(),
                    reason="raw DPPQS workbook not downloaded (data_raw/ is not redistributed)")
def test_b3_year_values_match_source():
    x = pd.read_excel(ROOT / "data_raw/dppqs_pesticidewise_consumption_2021-26.xlsx", header=None)
    row = x[x[1].astype(str).str.strip() == "Hexaconazole+Zineb"].iloc[0]
    vals = [None if pd.isna(v) else float(v) for v in row[3:8]]
    assert vals == [106.95, None, 11.34, 0.0, 0.0]
    m = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).set_index("item")
    assert "106.95 t, blank, 11.34 t, 0 t and 0 t" in m.loc["b3", "india_now"]


def test_no_legal_residue_limit_wording_gone():
    m = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).fillna("")
    assert not m.apply(lambda c: c.str.contains("no legal residue limit|have no MRL", case=False)).any().any()


def test_actionable_counts_exclude_f1():
    """Manuscript counts (DEV-7, DEV-10): f1 is historical; 15 items for follow-up, 7 without a body, short d3, e2, g1."""
    m = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).fillna("")
    act = m[(m["gap"] != "present") & (m["item"] != "f1")]
    assert len(act) == 15
    assert int(act["body"].eq(NO_BODY).sum()) == 7
    assert list(act.loc[act["horizon"].eq("short"), "item"]) == ["d3", "e2", "g1"]


def test_amrsn_fallback_path_documented():
    src = (ROOT / "src/08_governance.py").read_text(encoding="utf-8")
    assert 'ROOT / "data_raw" / f"{k}.pdf"' in src


def test_code_sequence_shows_e2_final_change():
    from caz.governance import code_sequence
    m = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).fillna("")
    r2 = pd.read_csv(ROOT / "data/governance_reader2.csv", dtype=str).fillna("")
    s = code_sequence(m, r2).set_index("item")
    assert s.loc["e2", ["reader1", "reader2", "settled", "final"]].tolist() == [
        "not found in the documents examined", "partial", "partial", "not found in the documents examined"]
    assert s.loc["d1", ["reader1", "reader2", "settled", "final"]].tolist() == ["present", "partial", "present", "present"]
    assert s.loc["d2", ["reader1", "reader2", "settled"]].tolist() == ["partial", "absent", "partial"]
    assert s.loc["a2", ["settled", "final"]].tolist() == ["not found in the documents examined", "partial"]  # DEV-10
    assert (s["settled"] == s["final"]).sum() == 15


def test_mandate_passages_for_every_named_body():
    mand = pd.read_csv(ROOT / "data/governance_mandates.csv", dtype=str).fillna("")
    m = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).fillna("")
    named = m[(m["body"] != NO_BODY) & (m["body"] != "")]
    assert sorted(mand["item"]) == sorted(named["item"]) == ["a1", "a2", "c1", "d2", "d3", "e2", "f4", "g1"]
    assert (mand["mandate_page"].str.match(r"pdf \d+") | mand["mandate_page"].str.startswith("OCR")).all()
    assert (mand["mandate_passage"].str.len() > 20).all()


def test_a2_coded_from_the_act():
    """DEV-10: a2 is read from the Insecticides Act (ss. 9(3C), 27); review powers exist, resistance is not named."""
    m = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).fillna("").set_index("item")
    assert m.loc["a2", "source_id"] == "insecticides_act_1968"
    assert m.loc["a2", "gap"] == "partial"
    assert "resistance does not appear in the Act" in m.loc["a2", "india_now"]
    assert "general powers" not in m.loc["a2", "india_now"]
    assert "d2 and d3" not in m.loc["d1", "india_now"]
