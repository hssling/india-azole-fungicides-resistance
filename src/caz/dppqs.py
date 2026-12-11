"""Read the DPPQS pesticide-wise use and import tables."""
import re

import openpyxl
import pandas as pd

from caz.register import azoles_in

YEAR = re.compile(r"^(\d{4}-\d{2})\s*(\*?)$")
PROVISIONAL = "2025-26"  # the source marks it as taken from kharif-season inputs


def read_table(path):
    """One row per pesticide and year. A blank, "NR" or other text cell is not reported, which is not zero."""
    rows = list(openpyxl.load_workbook(path, data_only=True).active.iter_rows(values_only=True))
    head = next(i for i, r in enumerate(rows) if "Pesticides" in [str(c).strip() for c in r])
    years = {j: m for j, c in enumerate(rows[head]) if (m := YEAR.match(str(c).strip()))}
    name_at = [str(c).strip() for c in rows[head]].index("Pesticides")
    out = []
    for row in rows[head + 1:]:
        if not str(row[0]).strip().rstrip(".").isdigit() or not row[name_at]:
            continue
        for j, match in years.items():
            try:
                value, reported = float(row[j]), True
            except (TypeError, ValueError):
                value, reported = float("nan"), False
            out.append({"name": str(row[name_at]).strip(), "group": str(row[name_at + 1] or ""), "year": match[1],
                        "value": value, "reported": reported,
                        "provisional": bool(match[2]) or match[1] == PROVISIONAL})
    return pd.DataFrame(out)


def strength_of(product_name, azole):
    """Active-ingredient fraction, only where the name prints it."""
    found = re.search(re.escape(azole) + r"\s*(\d+(?:\.\d+)?)\s*%", str(product_name), re.I)
    return float(found[1]) / 100 if found else None


def azole_use(table, aliases):
    """Product tonnage (mixtures at full weight) and, where strength is printed, active ingredient, per azole-year."""
    rows = []
    for r in table.itertuples():
        for azole in azoles_in(r.name, aliases):
            share = strength_of(r.name, azole)
            rows.append({"azole": azole, "year": r.year, "product_t": r.value,
                         "ai_t": r.value * share if share is not None else float("nan"),
                         "rows_not_reported": int(not r.reported), "provisional": r.provisional})
    keys = ["azole", "year"]
    frame = pd.DataFrame(rows, columns=keys + ["product_t", "ai_t", "rows_not_reported", "provisional"])
    total = lambda s: s.sum(min_count=1)  # noqa: E731  all-missing stays missing
    return frame.groupby(keys, as_index=False).agg(product_t=("product_t", total), ai_t=("ai_t", total),
                                                   rows_not_reported=("rows_not_reported", "sum"),
                                                   provisional=("provisional", "max"))
