import csv
from pathlib import Path

import pytest

from caz.sources import sha256_file

ROOT = Path(__file__).resolve().parents[1]
ROWS = list(csv.DictReader(open(ROOT / "data" / "source_register.csv", encoding="utf-8")))


def test_study24_copies_match_manifest():
    rows = list(csv.DictReader(open(ROOT / "data" / "study24" / "MANIFEST.csv", encoding="utf-8")))
    assert {r["file"] for r in rows} == {"label_claims_raw.csv", "census_pairs.csv", "crop_map.csv"}
    assert all(sha256_file(ROOT / "data" / "study24" / r["file"]) == r["sha256"] for r in rows)


def test_every_register_row_has_address_hash_and_date():
    assert len(ROWS) >= 25
    assert len({r["source_id"] for r in ROWS}) == len(ROWS)
    for r in ROWS:
        assert r["url"].startswith("https://"), r["source_id"]
        assert len(r["sha256"]) == 64 and len(r["accessed"]) == 10, r["source_id"]


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["source_id"])
def test_files_present_match_their_hash(row):
    path = ROOT / row["file"]
    if not path.exists():
        pytest.skip("raw source not on this machine")
    assert sha256_file(path) == row["sha256"]
