"""Parse Land Use Statistics at a Glance 2023-24, Table 10 (State-wise area under crops), year 2023-24 (p).

Words are placed by position: each number goes to the column label '(n)' whose centre is nearest; rows are clustered
by vertical position (labels and numbers can sit 1-2 points apart). Returns long data: state, col, kha.
"""
import re

import pandas as pd
import pdfplumber

PAGES = range(151, 186)  # PDF pages of Table 10 (1-based)
YEAR = "2023-24(p)"
COLUMNS = {2: "Rice", 3: "Jowar", 4: "Bajra", 5: "Maize", 6: "Ragi/Marua", 7: "Wheat", 8: "Barley",
           9: "Other cereals & millets", 11: "Gram", 12: "Tur or Arhar", 13: "Other pulses", 16: "Sugarcane",
           17: "Other sugar crops", 19: "Black pepper", 20: "Chillies", 21: "Ginger", 22: "Turmeric", 23: "Cardamom",
           24: "Betelnuts", 25: "Other condiments & spices", 27: "Mango", 28: "Citrus fruits", 29: "Banana",
           30: "Grapes", 31: "Pome fruits", 32: "Papaya", 33: "Apple", 34: "Other fresh fruits", 36: "Cashew-nut",
           37: "Other dry fruits", 40: "Potato", 41: "Tapioca", 42: "Sweet potato", 43: "Onions",
           44: "Other vegetables", 47: "Other food crops", 49: "Groundnut", 50: "Castorseed", 51: "Sesamum",
           52: "Rapeseed & mustard", 53: "Linseed", 54: "Coconut", 55: "Nigerseed", 56: "Safflower",
           57: "Soyabean", 58: "Sunflower", 59: "Other oilseeds", 61: "Cotton", 62: "Jute", 63: "Mesta",
           64: "Sannhemp", 65: "Other fibres", 67: "Indigo", 68: "Other dyes & tanning", 70: "Opium", 71: "Tobacco",
           72: "Cinchona", 73: "Indian hemp", 74: "Tea", 75: "Coffee", 76: "Rubber", 77: "Other plantation & drugs",
           79: "Fodder crops", 80: "Green manure crops", 81: "Other non-food crops"}
TOTALS = {10: "Total cereals & millets", 14: "Total pulses", 15: "Total foodgrains", 18: "Total sugar",
          26: "Total condiments & spices", 35: "Total fresh fruits", 38: "Total dry fruits", 39: "Total fruits",
          45: "Total vegetables", 46: "Total fruits & vegetables", 48: "Total food crops", 60: "Total oilseeds",
          66: "Total fibres", 69: "Total dyes & tanning", 78: "Total drugs, narcotics & plantation",
          82: "Total non-food crops", 83: "Total area under all crops", 84: "Area sown more than once",
          85: "Net area sown"}
NUM = re.compile(r"^-?\d+(\.\d+)?$")


def _rows(words, tol=3):
    rows = []
    for w in sorted(words, key=lambda w: w["top"]):
        if rows and abs(w["top"] - rows[-1][0]) <= tol:
            rows[-1][1].append(w)
        else:
            rows.append([w["top"], [w]])
    return [sorted(ws, key=lambda w: w["x0"]) for _, ws in rows]


def parse_page(page, carry=None):
    """Returns (records, current State name to carry to the next page). A State's block can span two pages."""
    ws = page.extract_words()
    labels = [w for w in ws if re.fullmatch(r"\(\d+\)", w["text"])]
    if not labels:
        return [], carry
    ytop = max(w["bottom"] for w in labels)
    centres = [((w["x0"] + w["x1"]) / 2, int(w["text"][1:-1])) for w in labels if w["text"] != "(1)"]
    out, name, last_was_year = [], list(carry or []), bool(carry)
    for row in _rows([w for w in ws if w["top"] > ytop]):
        first = row[0]
        if first["x0"] < 70 and re.match(r"^\d{4}-\d{2}", first["text"]):
            last_was_year = True
            if first["text"] == YEAR and name:
                state = re.sub(r"\*+", "", " ".join(name)).strip()
                for w in row[1:]:
                    if NUM.match(w["text"].replace(",", "")):
                        c = (w["x0"] + w["x1"]) / 2
                        out.append((state, min(centres, key=lambda t: abs(t[0] - c))[1], float(w["text"].replace(",", ""))))
        elif first["x0"] < 70 and re.fullmatch(r"[A-Z][A-Z&*.\- ]*", " ".join(w["text"] for w in row if w["x0"] < 100)):
            if last_was_year:
                name, last_was_year = [], False
            name.append(" ".join(w["text"] for w in row if w["x0"] < 100))
    return out, name


def parse_table10(path):
    with pdfplumber.open(path) as pdf:
        recs, carry = [], None
        for n in PAGES:
            got, carry = parse_page(pdf.pages[n - 1], carry)
            recs += got
    d = pd.DataFrame(recs, columns=["state", "col", "kha"])
    if d.duplicated(["state", "col"]).any():
        raise ValueError("two values for one state and column: " + str(d[d.duplicated(["state", "col"], keep=False)].head()))
    return d
