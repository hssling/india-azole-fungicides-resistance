"""Q7 (plan v0.2): a State ranking for sentinel environmental sampling - where to start looking, not exposure or risk.

Weighted area = sum over matched crops of (crop area x distinct azole actives registered on that crop). Context columns
(share in crops with an azole food use lacking an MRL, total pesticide use, network site) are shown, never combined.
"""
import re

import pandas as pd

ALIASES = {"orissa": "Odisha", "odisha": "Odisha", "jammu and kashmir": "Jammu and Kashmir",
           "jammu & kashmir": "Jammu and Kashmir", "j&k": "Jammu and Kashmir", "pondicherry": "Puducherry",
           "uttaranchal": "Uttarakhand", "nct of delhi": "Delhi", "a & n islands": "Andaman and Nicobar Islands",
           "andaman & nicobar islands": "Andaman and Nicobar Islands", "a&n islands": "Andaman and Nicobar Islands",
           "dadra & nagar haveli and daman & diu": "Dadra and Nagar Haveli and Daman and Diu",
           "dadra and nagar haveli and daman and diu": "Dadra and Nagar Haveli and Daman and Diu",
           "dadar and nagar haveli": "Dadra and Nagar Haveli and Daman and Diu", "dadra & nagar haveli": "Dadra and Nagar Haveli and Daman and Diu",
           "dadra and nagar haveli": "Dadra and Nagar Haveli and Daman and Diu", "meghalya": "Meghalaya", "uttrakhand": "Uttarakhand",
           "andaman and nicobar islands": "Andaman and Nicobar Islands",
           "andaman and nicobar": "Andaman and Nicobar Islands", "andaman & nicobar": "Andaman and Nicobar Islands",
           "delhi": "Delhi"}


def norm_state(name):
    """Canonical State/UT name: case, '&', spacing and known old spellings."""
    key = re.sub(r"\s+", " ", str(name).replace("\n", " ")).strip().lower()
    key = re.sub(r"\s*\(.*?\)\s*$", "", key)
    if key in ALIASES:
        return ALIASES[key]
    key = key.replace(" & ", " and ")
    return ALIASES.get(key, " ".join(w if w in ("and", "of") else w.capitalize() for w in key.split()))


def crop_intensity(claims):
    """Distinct azole actives per crop key (alone or in mixtures, counted once)."""
    return (claims.dropna(subset=["crop_key"]).groupby("crop_key")["azole"].nunique()
            .rename("n_azoles").reset_index())


def unmatched_crops(crosswalk):
    """Register crop keys with no crop-area column in the crosswalk."""
    col = crosswalk["lus_column"].fillna("").astype(str).str.strip()
    return sorted(crosswalk.loc[col.eq(""), "crop_key"].tolist())


def state_ranking(area, intensity, no_mrl_crops, consumption, sites):
    """area: state, crop_key, kha. Returns state, weighted_area, share_no_mrl, pesticide_t, network_site, rank."""
    a = area.assign(state=area["state"].map(norm_state)).merge(intensity, on="crop_key", how="inner")
    a["w"] = a["kha"] * a["n_azoles"]
    a["w_no_mrl"] = a["w"].where(a["crop_key"].isin(no_mrl_crops), 0.0)
    g = a.groupby("state", as_index=False).agg(weighted_area=("w", "sum"), w_no_mrl=("w_no_mrl", "sum"))
    g["share_no_mrl"] = (g["w_no_mrl"] / g["weighted_area"]).where(g["weighted_area"] > 0)
    cons = consumption.assign(state=consumption["state"].map(norm_state)) if len(consumption) else \
        pd.DataFrame({"state": pd.Series(dtype=str), "tonnes": pd.Series(dtype=float)})
    g = g.merge(cons[["state", "tonnes"]].rename(columns={"tonnes": "pesticide_t"}), on="state", how="left")
    site_set = {norm_state(s) for s in sites}
    g["network_site"] = g["state"].isin(site_set)
    g["rank"] = g["weighted_area"].rank(ascending=False, method="average")
    return g.drop(columns="w_no_mrl").sort_values(["rank", "state"]).reset_index(drop=True)


def rank_agreement(ranking, comparator):
    """Spearman rho (average ranks) between weighted area and a comparator area (state, kha), States with weight > 0."""
    c = comparator.assign(state=comparator["state"].map(norm_state)).groupby("state", as_index=False)["kha"].sum()
    m = ranking[ranking["weighted_area"] > 0].merge(c, on="state", how="inner")
    return float(m["weighted_area"].rank().corr(m["kha"].rank()))
