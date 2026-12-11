from pathlib import Path

import openpyxl
import pandas as pd

from caz.dppqs import azole_use, read_table
from caz.register import load_aliases

A = load_aliases(Path(__file__).resolve().parents[1] / "data" / "azole_aliases.csv")


def book(tmp_path, header, rows, subheader=None):
    wb = openpyxl.Workbook()
    ws = wb.active
    for row in [["TITLE"], ["Unit : M.T."], header] + ([subheader] if subheader else []) + rows:
        ws.append(row)
    wb.save(tmp_path / "t.xlsx")
    return tmp_path / "t.xlsx"


def test_blank_and_nr_are_not_reported_and_not_zero(tmp_path):
    path = book(tmp_path, ["S. No.", "Pesticides", "Group", "2021-22", "2022-23*"],
                [["", "CHEMICAL PESTICIDES"], ["1", "Tebuconazole", "f", "", "NR"], ["2", "Hexaconazole", "f", 5, 0],
                 ["Grand Total", None, None, 5, 0], ["Source: reports"]])
    t = read_table(path)
    assert set(t["name"]) == {"Tebuconazole", "Hexaconazole"}
    teb = t[t["name"].eq("Tebuconazole")]
    assert not teb["reported"].any() and teb["value"].isna().all()
    use = azole_use(t, A).set_index(["azole", "year"])
    assert pd.isna(use.loc[("tebuconazole", "2021-22"), "product_t"])
    assert use.loc[("tebuconazole", "2021-22"), "rows_not_reported"] == 1
    assert use.loc[("hexaconazole", "2022-23"), "product_t"] == 0


def test_starred_year_and_2025_26_are_provisional(tmp_path):
    path = book(tmp_path, ["S. No.", "Pesticides", "Group", "2024-25", "2025-26*"], [["1", "Hexaconazole", "f", 1, 2]])
    use = azole_use(read_table(path), A).set_index("year")
    assert not use.loc["2024-25", "provisional"] and use.loc["2025-26", "provisional"]


def test_mixture_adds_full_product_weight_to_each_azole(tmp_path):
    path = book(tmp_path, ["S. No.", "Pesticides", "Group", "2024-25"],
                [["1", "Propiconazole + Difenconazole", "f", 10], ["2", "Tebuconazole 25.9% EC", "f", 100]])
    use = azole_use(read_table(path), A).set_index("azole")
    assert use.loc["propiconazole", "product_t"] == use.loc["difenoconazole", "product_t"] == 10
    assert use.loc["tebuconazole", "product_t"] == 100


def test_single_azole_view_leaves_out_mixtures(tmp_path):
    path = book(tmp_path, ["S. No.", "Pesticides", "Group", "2021-22", "2024-25"],
                [["1", "Hexaconazole", "f", 10, 15], ["2", "Hexaconazole+Zineb", "f", 100, 1]])
    from caz.dppqs import change
    t = read_table(path)
    both = change(t, A).set_index("azole").loc["hexaconazole"]
    one = change(t, A, single_only=True).set_index("azole").loc["hexaconazole"]
    assert (both.first_t, both.last_t) == (110, 16) and (one.first_t, one.last_t) == (10, 15)
    assert azole_use(t, A, single_only=True)["product_t"].tolist() == [10, 15]
