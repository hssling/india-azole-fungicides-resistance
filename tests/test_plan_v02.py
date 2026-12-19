"""Plan v0.2 (One Health policy extension) states every rule fixed before the new extraction."""
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
PLAN = (DOCS / "ANALYSIS_PLAN.md").read_text(encoding="utf-8")
EXT = PLAN.split("## Extension: plan v0.2")[1] if "## Extension: plan v0.2" in PLAN else ""
DEV = (DOCS / "DEVIATIONS.md").read_text(encoding="utf-8")

STAGES = ("(a) registration data requirements", "(b) use reporting", "(c) residue limits", "(d) human surveillance",
          "(e) environmental and agricultural AMR surveillance", "(f) national and State action plans on AMR",
          "(g) protection of medically important antifungals")
GAPS = ("`present`", "`partial`", "`absent`", "`not found in the documents examined`")


def test_extension_exists_with_new_questions():
    assert "v0.2" in EXT
    for q in ("Q6", "Q7", "Q8"):
        assert q in EXT, q


def test_stages_gap_codes_and_horizons_are_fixed():
    for s in STAGES + GAPS:
        assert s in EXT, s
    assert "`short`" in EXT and "`medium`" in EXT


def test_ranking_and_checking_rules():
    for rule in ("number of azole actives registered on that crop", "rho >= 0.9", "mandate source", "second reader",
                 "verbatim", "Land Use Statistics", "2023-24", "average rank", "total\n  area under crops",
                 "no benchmark", "no body identified in the documents examined", "narrower reading", "PDF page index"):
        assert rule in EXT, rule


def test_items_fixed_and_codes_defined():
    for i in ("a1 ", "a2 ", "b1 ", "b2 ", "b3 ", "c1 ", "d1 ", "d2 ", "d3 ", "e1 ", "e2 ", "f1 ", "f2 ", "f3 ", "f4 ", "f5 ", "g1 "):
        assert i in EXT, i
    assert "`partial` = " in EXT and "`absent` = " in EXT


def test_display_items_v02():
    for item in ("Table 1", "Table 2", "Table 3", "Figure 1", "Figure 2", "supplement"):
        assert item in EXT, item


def test_what_had_been_seen_v02():
    seen = EXT.split("### What had been seen before registration (v0.2)")[1]
    for v in ("clotrimazole", "fluconazole", "ketoconazole", "voriconazole", "itraconazole", "24th", "data requirement",
              "KARSAP", "Delhi", "Madhya Pradesh", "2025-2029", "desk", "Expected findings", "site lists"):
        assert v in seen, v


def test_dev6_logged():
    row = next(l for l in DEV.splitlines() if l.startswith("| DEV-6 "))
    assert "| yes" in row and "19 Dec 2026" in row and "Medical Mycology" in row and "author" in row
