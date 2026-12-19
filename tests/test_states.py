"""Q7 State ranking for sentinel sampling (plan v0.2): toy data."""
import math

import pandas as pd

from caz.states import crop_intensity, norm_state, rank_agreement, state_ranking, unmatched_crops


def _claims():
    return pd.DataFrame({"azole": ["a1", "a2", "a3", "a1", "a1"], "crop_key": ["A", "A", "A", "B", "B"]})


def test_crop_intensity_counts_distinct_azoles():
    got = crop_intensity(_claims()).set_index("crop_key")["n_azoles"].to_dict()
    assert got == {"A": 3, "B": 1}


def test_weighting():
    area = pd.DataFrame({"state": ["S1", "S1"], "crop_key": ["A", "B"], "kha": [10.0, 20.0]})
    r = state_ranking(area, crop_intensity(_claims()), set(), pd.DataFrame(columns=["state", "tonnes"]), set())
    assert r.loc[r.state == "S1", "weighted_area"].item() == 50


def test_unmatched_crops_are_listed():
    cross = pd.DataFrame({"crop_key": ["A", "B", "C"], "lus_column": ["Rice", "", None]})
    assert unmatched_crops(cross) == ["B", "C"]


def test_state_name_variants_join():
    assert norm_state("Orissa") == norm_state("ODISHA") == "Odisha"
    assert norm_state("Jammu & Kashmir") == norm_state("JAMMU AND KASHMIR")
    area = pd.DataFrame({"state": ["ORISSA", "Goa"], "crop_key": ["A", "A"], "kha": [5.0, 1.0]})
    cons = pd.DataFrame({"state": ["Odisha"], "tonnes": [12.0]})
    r = state_ranking(area, crop_intensity(_claims()), set(), cons, {"Goa"}).set_index("state")
    assert r.loc["Odisha", "pesticide_t"] == 12.0
    assert math.isnan(r.loc["Goa", "pesticide_t"]) and r.loc["Goa", "rank"] == 2
    assert bool(r.loc["Goa", "network_site"]) and not bool(r.loc["Odisha", "network_site"])


def test_context_columns_do_not_change_rank():
    area = pd.DataFrame({"state": ["S1", "S2"], "crop_key": ["A", "A"], "kha": [10.0, 5.0]})
    ci = crop_intensity(_claims())
    r1 = state_ranking(area, ci, set(), pd.DataFrame({"state": ["S2"], "tonnes": [999.0]}), {"S2"})
    r2 = state_ranking(area, ci, {"A"}, pd.DataFrame(columns=["state", "tonnes"]), set())
    assert list(r1.sort_values("rank").state) == list(r2.sort_values("rank").state) == ["S1", "S2"]


def test_share_no_mrl():
    area = pd.DataFrame({"state": ["S1", "S1"], "crop_key": ["A", "B"], "kha": [10.0, 20.0]})
    r = state_ranking(area, crop_intensity(_claims()), {"B"}, pd.DataFrame(columns=["state", "tonnes"]), set())
    assert r.share_no_mrl.item() == 20 / 50


def test_rank_agreement_detects_mirror():
    area = pd.DataFrame({"state": ["S1", "S2", "S3"], "crop_key": ["A"] * 3, "kha": [3.0, 2.0, 1.0]})
    r = state_ranking(area, crop_intensity(_claims()), set(), pd.DataFrame(columns=["state", "tonnes"]), set())
    totals = pd.DataFrame({"state": ["S1", "S2", "S3"], "kha": [300.0, 200.0, 100.0]})
    assert rank_agreement(r, totals) == 1.0
    flipped = totals.assign(kha=[100.0, 200.0, 300.0])
    assert rank_agreement(r, flipped) == -1.0


def test_andaman_short_name_normalised():
    from caz.states import norm_state
    assert norm_state("Andaman and Nicobar") == norm_state("Andaman and Nicobar Islands")
    assert norm_state("A & N Islands") == norm_state("Andaman and Nicobar Islands")


def test_site_files_are_local_copies_with_manifest():
    import hashlib
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    man = pd.read_csv(root / "data/study23/MANIFEST.csv")
    for f, h in zip(man.file, man.sha256):
        assert hashlib.sha256((root / "data/study23" / f).read_bytes()).hexdigest() == h
    src = (root / "src/07_states.py").read_text(encoding="utf-8")
    assert "india-human-amr-networks-harmonisation" not in src


def test_ranking_headline_values():
    import json
    from pathlib import Path
    out = Path(__file__).resolve().parents[1] / "outputs"
    rho = json.loads((out / "t_state_rho.json").read_text(encoding="utf-8"))
    assert round(rho["all"]["rho_total_area"], 2) == 0.99 and rho["all"]["n_states"] == 35
    assert round(rho["exact_only"]["rho_total_area"], 2) == 0.99
    s = pd.read_csv(out / "t_state_ranking.csv")
    assert int((s["share_no_mrl"] == 1).sum()) == 32
    assert int(s["network_site"].astype(str).eq("True").sum()) == 33 and len(s) == 36
