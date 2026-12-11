"""Read the DPPQS pesticide-wise use table.

The import table is not read: it lists azoles only as abbreviations grouped with other pesticides, so azole imports
cannot be separated. No use row prints a strength, so no active-ingredient tonnage is estimated.
"""
import re

import openpyxl
import pandas as pd

from caz.register import azoles_in

YEAR = re.compile(r"^(\d{4}-\d{2})\s*(\*?)$")
PROVISIONAL = "2025-26"  # the source marks it as taken from kharif-season inputs


def read_table(path):
    """One row per table row and year. A blank, "NR" or other text cell is not reported, which is not zero."""
    rows = list(openpyxl.load_workbook(path, data_only=True).active.iter_rows(values_only=True))
    head = next(i for i, r in enumerate(rows) if "Pesticides" in [str(c).strip() for c in r])
    years = {j: m for j, c in enumerate(rows[head]) if (m := YEAR.match(str(c).strip()))}
    name_at = [str(c).strip() for c in rows[head]].index("Pesticides")
    out = []
    for number, row in enumerate(rows[head + 1:], head + 2):
        if not str(row[0]).strip().rstrip(".").isdigit() or not row[name_at]:
            continue
        for j, match in years.items():
            try:
                value, reported = float(row[j]), True
            except (TypeError, ValueError):
                value, reported = float("nan"), False
            out.append({"row": number, "name": str(row[name_at]).strip(), "group": str(row[name_at + 1] or ""),
                        "year": match[1], "value": value, "reported": reported,
                        "provisional": bool(match[2]) or match[1] == PROVISIONAL})
    return pd.DataFrame(out)


def _by_azole(table, aliases, group, single_only=False):
    if single_only:  # rows naming one active: a mixture weight is mostly its partner (DEV-4)
        table = table[~table["name"].str.contains(r"\+|,", regex=True)]
    return pd.DataFrame([{**r, "azole": a} for r in table.to_dict("records")
                         for a in azoles_in(r["name"], aliases, group)],
                        columns=["row", "name", "group", "year", "value", "reported", "provisional", "azole"])


def azole_use(table, aliases, group="fungicide", single_only=False):
    """Product tonnage (every row naming the azole, mixtures at full weight) per azole and year."""
    total = lambda s: s.sum(min_count=1)  # noqa: E731  all-missing stays missing
    return _by_azole(table, aliases, group, single_only).groupby(["azole", "year"], as_index=False).agg(
        product_t=("value", total), rows_reported=("reported", "sum"),
        rows_not_reported=("reported", lambda s: int((~s.astype(bool)).sum())), provisional=("provisional", "max"))


def change(table, aliases, first="2021-22", last="2024-25", group="fungicide", single_only=False):
    """Change between two years on the table rows reported in both, so a gap cannot look like a rise or a fall."""
    out = []
    for azole, rows in _by_azole(table, aliases, group, single_only).groupby("azole"):
        wide = rows.pivot(index="row", columns="year", values="value").reindex(columns=[first, last])
        both = wide.dropna()
        a, b = (both[first].sum(), both[last].sum()) if len(both) else (float("nan"),) * 2
        out.append({"azole": azole, "first_t": a, "last_t": b, "difference": b - a,
                    "ratio": b / a if len(both) and a else float("nan"),
                    "rows_matched": len(both), "rows_unmatched": len(wide) - len(both)})
    return pd.DataFrame(out)
