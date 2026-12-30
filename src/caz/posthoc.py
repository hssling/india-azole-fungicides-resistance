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


# DEV-11 (29 Dec 2026), post hoc: crops on which resistant A. fumigatus was isolated in India (Chowdhary 2012), read against
# the register; and gap codes of the items that carry an international benchmark.
HIGH_CROSS = ("difenoconazole", "epoxiconazole", "propiconazole", "tebuconazole")  # Snelders 2012; bromuconazole is not registered


def habitats(isolations, claims, change_all, pairs):
    """One row per crop-field habitat in the isolation study and crop that habitat names.

    The source table reports the habitat "paddy, rice and red chilli field soil" at six sites and does not say which
    crop was at which site, so the sites are kept together and both crops are shown against the whole habitat. Every
    site of a habitat is counted, including those with no resistant isolate. Registration only: the study recorded no
    applications, so this does not show what was used at any site.
    """
    matched = set(change_all.loc[change_all["rows_matched"] > 0, "azole"])
    num = ["resistant_isolates", "isolates_tested", "samples_positive", "samples_tested"]
    iso = isolations.copy()
    for c in num:
        iso[c] = iso[c].astype(int)
    rows = []
    for habitat, g in iso[iso["used"].eq("yes")].groupby("habitat", sort=False):
        with_res = g[g["resistant_isolates"] > 0]
        for crop in g["crop_keys"].iloc[0].split(";"):
            c = claims[claims["crop_key"].eq(crop)]
            az = set(c["azole"])
            f = pairs[pairs["crop_key"].eq(crop) & pairs["pesticide_key"].isin(az)
                      & pairs["category"].isin(["registered_no_mrl", "registered_with_mrl"])]
            rows.append({"habitat": habitat, "sites": len(g), "states": g["state"].nunique(),
                         "sites_with_resistant": len(with_res),
                         "site_list": "; ".join(f"{r.site} ({r.state})" for r in g.itertuples()),
                         "resistant_sites": "; ".join(f"{r.site} ({r.state})" for r in with_res.itertuples()),
                         **{k: int(g[k].sum()) for k in num},
                         "crop": crop, "azoles": len(az), "products": c["product_key"].nunique(),
                         "high_cross_azoles": len(az & set(HIGH_CROSS)),
                         "high_cross_products": c.loc[c["azole"].isin(HIGH_CROSS), "product_key"].nunique(),
                         "food_pairs": len(f), "no_explicit_mrl": int(f["category"].eq("registered_no_mrl").sum()),
                         "azoles_with_comparable_rows": len(az & matched), "members": ", ".join(sorted(az))})
    return pd.DataFrame(rows)


def benchmarks(matrix):
    """Gap codes of the items with a quoted benchmark; the same recommendation can benchmark several items."""
    out = []
    has = matrix[matrix["benchmark"].ne("no benchmark")]
    for name, sel in (("all benchmarked items", has), ("excluding the expired plan (f1)", has[has["item"].ne("f1")])):
        n = sel["gap"].value_counts()
        out.append({"analysis": name, "items": len(sel), "distinct_benchmarks": sel["benchmark"].nunique(),
                    "present": int(n.get("present", 0)), "partial": int(n.get("partial", 0)), "absent": int(n.get("absent", 0)),
                    "not_found": int(n.get("not found in the documents examined", 0))})
    return pd.DataFrame(out)
