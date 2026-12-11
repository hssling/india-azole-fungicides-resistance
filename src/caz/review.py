"""Eligibility, two-pass agreement and cross-resistance grades, fixed before any search is run."""
import pandas as pd

FLOOR = 10


def eligible(study):
    """(included, reason). A characterised mechanism or an environmental source lifts the isolate floor."""
    if not study["india"]:
        return False, "not India"
    if not study["english"]:
        return False, "not English"
    if study["design"] == "review":
        return False, "review"
    if study["design"] == "case report":
        return (True, "included") if study["mechanism"] else (False, "case report without mechanism")
    if study["mechanism"]:
        return True, "included"
    if study["method"] not in ("CLSI", "EUCAST"):
        return False, "not CLSI or EUCAST"
    if study["isolates"] < FLOOR and not study["environmental"]:
        return False, "under 10 isolates"
    return True, "included"


def grade(evidence):
    """A: shown in A. fumigatus; B: shown only in other fungi; C: tested, not shown; D: no study."""
    shown = [e["organism"] for e in evidence if e["shown"]]
    if "Aspergillus fumigatus" in shown:
        return "A"
    if shown:
        return "B"
    return "C" if evidence else "D"


def reconcile(pass1, pass2, keys, fields):
    """Rows where both passes give the same value in every field, and all other rows with both versions."""
    both = pass1[keys + fields].merge(pass2[keys + fields], on=keys, how="outer", suffixes=("", "_2"))
    both = both.fillna("")
    clean = lambda s: s.astype(str).str.strip().str.lower()  # noqa: E731
    same = pd.Series(True, index=both.index)
    for name in fields:
        same &= clean(both[name]).eq(clean(both[name + "_2"]))
    return both.loc[same, keys + fields].reset_index(drop=True), both.loc[~same].reset_index(drop=True)
