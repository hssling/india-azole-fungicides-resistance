from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_audit_covers_both_networks_every_year_and_cites_a_page_for_each_finding():
    a = pd.read_csv(ROOT / "data" / "surveillance_audit.csv", dtype=str).fillna("")
    assert sorted(set(zip(a["network"], a["year"].astype(int)))) == sorted(
        (n, y) for n in ("AMRSN", "NARS-Net") for y in range(2017, 2026))
    assert a.loc[a["fungi_reported"].eq("yes"), "pages"].ne("").all()
    assert not a.loc[a["fungi_reported"].eq("no"), "candida_azoles"].eq("yes").any()


def test_figures_exist_as_vector_and_high_resolution_files():
    for name in ("Fig1_use", "Fig2_register"):
        for suffix in ("png", "tif", "eps"):
            assert (ROOT / "outputs" / "figures" / f"{name}.{suffix}").stat().st_size > 10_000
