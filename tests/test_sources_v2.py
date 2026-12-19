"""v2 (plan v0.2) sources: every policy, medicines and crop-area document is registered with a matching hash."""
from pathlib import Path

import pandas as pd

from caz.sources import sha256_file

ROOT = Path(__file__).resolve().parents[1]
LAYERS = {"medicines", "crop_area", "governance", "state_plan"}


def _v2():
    reg = pd.read_csv(ROOT / "data" / "source_register.csv", dtype=str).fillna("")
    assert "layer" in reg.columns
    return reg[reg["layer"].isin(LAYERS)]


def test_every_v2_source_exists_and_hash_matches():
    v2 = _v2()
    assert len(v2) > 0
    for row in v2.itertuples():
        path = ROOT / row.file
        assert path.exists(), row.source_id
        assert sha256_file(path) == row.sha256, row.source_id


def test_required_layers_present():
    v2 = _v2()
    ids = set(v2["source_id"])
    assert "nlem_2022" in ids and any(i.startswith("who_eml_") for i in ids)
    assert (v2["layer"] == "crop_area").any()
    assert {"cibrc_guidelines", "nap_amr_2017"} <= ids


def test_documents_not_obtained_are_listed():
    miss = pd.read_csv(ROOT / "data" / "sources_not_obtained.csv", dtype=str)
    assert list(miss.columns) == ["what", "where_searched", "date", "status"]
