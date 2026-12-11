"""Which registrations name an azole, how the product is applied, and on which crop."""
import csv
import re

import pandas as pd

SEED_CODES, SOIL_CODES = ("FS", "DS", "WS", "ES", "LS", "SS"), ("GR",)
COLUMNS = ["azole", "row_id", "product_raw", "product_key", "crop_raw", "crop_key", "route", "combination"]


def load_aliases(path):
    """as_printed (lower case) -> {azole, class, group}; group is fungicide, growth regulator or excluded."""
    with open(path, encoding="utf-8") as fh:
        return {r["as_printed"]: r for r in csv.DictReader(fh)}


def _key(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def load_crop_map(path):
    """Study 24's crop lookup: printed name (exact, then letters and digits only) -> its crop keys."""
    out = {}
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            keys = [k.strip() for k in r["crop_key"].split(";") if k.strip()]
            out[r["name_raw"]] = keys
            out.setdefault("~" + _key(r["name_raw"]), keys)
    return out


def crop_keys(crop_raw, crops):
    return crops.get(crop_raw) or crops.get("~" + _key(crop_raw)) or []


def product_key(product_raw):
    """The same product printed with different spacing or punctuation is one product."""
    return _key(product_raw)


def azoles_in(actives, aliases, group="fungicide"):
    """The azoles of one group named in an actives string, each once, in alphabetical order."""
    found = set()
    for part in re.split(r"\+|,|&|\band\b", str(actives)):
        for word in re.findall(r"[a-z]+", part.lower()):  # a strength or formulation code may follow the name
            row = aliases.get(word)
            if row and row["group"] == group:
                found.add(row["azole"])
    return sorted(found)


def route_of_use(product_raw, crop_raw, note_raw=""):
    """From the printed crop text first, then the label note, then the formulation code; foliar spray otherwise.

    The note column of the lists carries wording such as "seed dresser", sometimes with a stray space, so it is
    compared with spaces removed.
    """
    crop, note = str(crop_raw).lower(), _key(note_raw)
    codes = set(re.findall(r"\b[A-Z]{2}\b", str(product_raw)))
    if "post harvest" in crop or "post-harvest" in crop:
        return "post-harvest"
    if re.search(r"seed|sett|seedling", crop):
        return "seed treatment"
    if re.search(r"soil|drench", crop):
        return "soil"
    if re.search(r"seedtreat|seeddress", note) or codes & set(SEED_CODES):
        return "seed treatment"
    if codes & set(SOIL_CODES):
        return "soil"
    return "foliar"


def register_rows(claims, aliases, crops, group="fungicide"):
    """One row for each azole of the group, crop and registration claim."""
    rows = []
    for claim in claims.to_dict("records"):
        azoles = azoles_in(claim["actives"], aliases, group)
        if not azoles:
            continue
        combination = len([p for p in str(claim["actives"]).split("+") if p.strip()]) > 1
        route = route_of_use(claim["product_raw"], claim["crop_raw"], claim.get("waiting_period_raw", ""))
        for azole in azoles:
            for crop in crop_keys(claim["crop_raw"], crops) or [""]:
                rows.append({"azole": azole, "row_id": claim["row_id"], "product_raw": claim["product_raw"],
                             "product_key": product_key(claim["product_raw"]), "crop_raw": claim["crop_raw"],
                             "crop_key": crop, "route": route, "combination": combination})
    return pd.DataFrame(rows, columns=COLUMNS)
