"""Register and national use tables (analysis plan v1.0). Run: PYTHONPATH=src python src/02_register_tables.py"""
from pathlib import Path

import pandas as pd

from caz.dppqs import azole_use, change, read_table
from caz.register import load_aliases, load_crop_map, register_rows
from caz.tables import register_table

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def main():
    aliases = load_aliases(ROOT / "data" / "azole_aliases.csv")
    crops = load_crop_map(ROOT / "data" / "study24" / "crop_map.csv")
    claims = pd.read_csv(ROOT / "data" / "study24" / "label_claims_raw.csv", dtype=str).fillna("")
    pairs = pd.read_csv(ROOT / "data" / "study24" / "census_pairs.csv", dtype=str).fillna("")
    use = read_table(ROOT / "data_raw" / "dppqs_pesticidewise_consumption_2021-26.xlsx")
    OUT.mkdir(exist_ok=True)
    rows = register_rows(claims, aliases, crops)
    rows.to_csv(OUT / "t_register_claims.csv", index=False)
    table = register_table(rows, pairs, aliases)
    table.to_csv(OUT / "t1_register.csv", index=False)
    azole_use(use, aliases).to_csv(OUT / "t_use.csv", index=False)
    change(use, aliases).to_csv(OUT / "t_change.csv", index=False)
    azole_use(use, aliases, single_only=True).to_csv(OUT / "t_use_single.csv", index=False)
    change(use, aliases, single_only=True).to_csv(OUT / "t_change_single.csv", index=False)
    growth = register_rows(claims, aliases, crops, group="growth regulator")
    growth.to_csv(OUT / "t_paclobutrazol.csv", index=False)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
