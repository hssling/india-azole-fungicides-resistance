from pathlib import Path

PLAN = (Path(__file__).resolve().parents[1] / "docs" / "ANALYSIS_PLAN.md").read_text(encoding="utf-8")


def test_plan_names_every_display_item_and_fixed_rule():
    for item in ("Table 1", "Fig. 1", "Table 2", "Fig. 2", "Table 3"):
        assert item in PLAN, item
    for rule in ("at least 10 isolates", "claude-sonnet-5-5", "FRAC", "2021-22 to 2024-25", "provisional",
                 "**A**", "**B**", "**C**", "**D**", "PRISMA 2020", "30 September 2026", "v1.0.2"):
        assert rule in PLAN, rule


def test_plan_discloses_what_had_been_seen():
    seen = PLAN.split("## What had been seen before registration")[1].split("\n## ")[0]
    for value in ("18", "133", "72", "704", "370", "390", "464", "502", "surveillance reports", "literature"):
        assert value in seen, value


def test_plan_states_the_rules_settled_before_registration():
    for rule in ("two doubling dilutions", "import table is not used", "No active-ingredient", "reported in both years",
                 "20261211", "preprints", "Conference abstracts", "counted once", "crop key", "human-pathogenic",
                 "not reported"):
        assert rule in PLAN, rule
    seen = PLAN.split("## What had been seen before registration")[1].split("\n## ")[0]
    assert "pesticide names" in seen
