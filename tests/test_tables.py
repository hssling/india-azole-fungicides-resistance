from pathlib import Path

import pandas as pd

from caz.register import load_aliases, load_crop_map, register_rows
from caz.tables import register_table

ROOT = Path(__file__).resolve().parents[1]
A = load_aliases(ROOT / "data" / "azole_aliases.csv")
CROPS = load_crop_map(ROOT / "data" / "study24" / "crop_map.csv")


def test_counts_distinct_products_and_crops_and_only_food_uses():
    claims = pd.DataFrame({"row_id": list("abc"), "actives": ["Hexaconazole"] * 3,
                           "product_raw": ["Hexaconazole 5% EC", "Hexaconazole 5 % EC", "Hexaconazole 2% FS"],
                           "crop_raw": ["Rice", "Paddy", "Rice"], "waiting_period_raw": [""] * 3})
    pairs = pd.DataFrame({"pesticide_key": ["hexaconazole"] * 3, "crop_key": ["rice", "wheat", "ornamental"],
                          "category": ["registered_with_mrl", "registered_no_mrl", ""],
                          "stratum": ["field_crop", "field_crop", "non_food"]})
    row = register_table(register_rows(claims, A, CROPS), pairs, A).iloc[0]
    assert (row["azole"], row["class"], row["products"], row["crops"]) == ("hexaconazole", "triazole", 2, 1)
    assert row["routes"] == "foliar; seed treatment"
    assert (row["food_uses"], row["food_uses_without_mrl"]) == (2, 1)


def test_real_register_matches_what_was_disclosed_before_registration():
    claims = pd.read_csv(ROOT / "data" / "study24" / "label_claims_raw.csv", dtype=str).fillna("")
    pairs = pd.read_csv(ROOT / "data" / "study24" / "census_pairs.csv", dtype=str).fillna("")
    table = register_table(register_rows(claims, A, CROPS), pairs, A)
    assert len(table) == 18
    assert (table["food_uses"].sum(), table["food_uses_without_mrl"].sum()) == (133, 72)
