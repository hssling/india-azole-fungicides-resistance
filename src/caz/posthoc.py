"""Post hoc, exploratory checks added after the pre-submission review of 20 Dec 2026 (DEV-8). Not in plan v0.2.

coverage: how far the register can be followed into the national consumption table, cross-tabulated with census food-use
pairs lacking a matching explicit MRL. Active-ingredient level only: no consumption row shows use on a particular crop, and the
register (30 Sep 2026) postdates the consumption endpoints (2021-22, 2024-25).
sensitivity: actionable governance counts with and without the items coded 'not found in the documents examined'.
"""
import pandas as pd

NO_BODY = "no body identified in the documents examined"
GROUPS = ["comparable rows at both endpoints", "listed, no comparable rows", "not listed", "all registered"]


def coverage(claims, change_all, change_single, pairs):
    azoles = set(claims["azole"])
    listed = set(change_all["azole"])
    matched = set(change_all.loc[change_all["rows_matched"] > 0, "azole"])
    single = set(change_single.loc[change_single["rows_matched"] > 0, "azole"])
    food = pairs[pairs["pesticide_key"].isin(azoles) & pairs["category"].isin(["registered_no_mrl", "registered_with_mrl"])
                 & pairs["stratum"].isin(["field_crop", "stored_product"])]
    sets = {GROUPS[0]: matched, GROUPS[1]: listed - matched, GROUPS[2]: azoles - listed, GROUPS[3]: azoles}
    rows = []
    for g, s in sets.items():
        f = food[food["pesticide_key"].isin(s)]
        rows.append({"group": g, "azoles": len(s), "food_pairs": len(f),
                     "no_explicit_mrl": int(f["category"].eq("registered_no_mrl").sum()),
                     "comparable_single_active": len(s & single), "members": ", ".join(sorted(s))})
    return pd.DataFrame(rows)


def sensitivity(matrix):
    act = matrix[(matrix["gap"] != "present") & (matrix["item"] != "f1")]
    out = []
    for name, sel in (("primary", act), ("excluding not found", act[act["gap"].isin(["partial", "absent"])])):
        out.append({"analysis": name, "items": len(sel), "no_body": int(sel["body"].eq(NO_BODY).sum()),
                    "short": ", ".join(sel.loc[sel["horizon"].eq("short"), "item"]),
                    "partial": int(sel["gap"].eq("partial").sum()), "absent": int(sel["gap"].eq("absent").sum()),
                    "not_found": int(sel["gap"].eq("not found in the documents examined").sum())})
    return pd.DataFrame(out)
