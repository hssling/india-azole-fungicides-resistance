"""Which registrations name an azole, and how the product is applied."""
import csv
import re

import pandas as pd

SEED_CODES, SOIL_CODES = ("FS", "DS", "WS"), ("GR",)


def load_aliases(path):
    """as_printed (lower case) -> {azole, class, group}; group is fungicide, growth regulator or excluded."""
    with open(path, encoding="utf-8") as fh:
        return {r["as_printed"]: r for r in csv.DictReader(fh)}


def azoles_in(actives, aliases, group="fungicide"):
    """The azoles of one group named in an actives string, each once, in alphabetical order."""
    found = set()
    for part in re.split(r"\+|,|&|\band\b", str(actives)):
        for word in re.findall(r"[a-z]+", part.lower()):  # a strength or formulation code may follow the name
            row = aliases.get(word)
            if row and row["group"] == group:
                found.add(row["azole"])
    return sorted(found)


def route_of_use(product_raw, crop_raw):
    """Route from the printed crop text first, then the formulation code; foliar spray otherwise."""
    crop = str(crop_raw).lower()
    codes = set(re.findall(r"\b[A-Z]{2}\b", str(product_raw)))
    if "post harvest" in crop or "post-harvest" in crop:
        return "post-harvest"
    if re.search(r"seed|sett|seedling", crop) or codes & set(SEED_CODES):
        return "seed treatment"
    if re.search(r"soil|drench", crop) or codes & set(SOIL_CODES):
        return "soil"
    return "foliar"


def register_rows(claims, aliases):
    """One row for each azole fungicide in each registration claim."""
    rows = []
    for claim in claims.itertuples():
        azoles = azoles_in(claim.actives, aliases)
        combination = len([p for p in str(claim.actives).split("+") if p.strip()]) > 1
        for azole in azoles:
            rows.append({"azole": azole, "row_id": claim.row_id, "product_raw": claim.product_raw,
                         "crop_raw": claim.crop_raw, "route": route_of_use(claim.product_raw, claim.crop_raw),
                         "combination": combination})
    return pd.DataFrame(rows, columns=["azole", "row_id", "product_raw", "crop_raw", "route", "combination"])
