"""Eligibility, two-pass agreement, audit sample and cross-resistance grades, fixed before any search is run."""
import math
import random

import pandas as pd

FLOOR, SEED = 10, 20261211
# Human-pathogenic genera, plus the Fusarium species complexes that infect people.
HUMAN = ("aspergillus", "candida", "candidozyma", "nakaseomyces", "pichia kudriavzevii", "cryptococcus",
         "trichophyton", "microsporum", "epidermophyton", "trichosporon", "fusarium solani", "fusarium oxysporum",
         "fusarium keratoplasticum", "fusarium falciforme", "neocosmospora")
SHORT = {"a.": "aspergillus", "c.": "candida", "t.": "trichophyton"}


def _flag(study, name):
    if not isinstance(study[name], bool):
        raise ValueError(f"{name} must be True or False, not {study[name]!r}")
    return study[name]


def eligible(study):
    """(included, reason). A characterised mechanism lifts the floor and the method rule; an environmental source
    lifts the floor. Anything unclear is refused rather than guessed."""
    india, english, mechanism, environmental = (_flag(study, n) for n in
                                                ("india", "english", "mechanism", "environmental"))
    isolates = study["isolates"]
    if isinstance(isolates, bool) or not isinstance(isolates, (int, float)) or math.isnan(isolates):
        raise ValueError(f"isolates must be a number, not {isolates!r}")
    design = str(study["design"]).strip().lower()
    if not india:
        return False, "not India"
    if not english:
        return False, "not English"
    if design == "review":
        return False, "review"
    if design == "case report":
        return (True, "included") if mechanism else (False, "case report without mechanism")
    if mechanism:
        return True, "included"
    if not str(study["method"]).strip().upper().startswith(("CLSI", "EUCAST")):
        return False, "not CLSI or EUCAST"
    if isolates < FLOOR and not environmental:
        return False, "under 10 isolates"
    return True, "included"


def _organism(name):
    words = str(name).strip().lower().split()
    if words and words[0] in SHORT:
        words[0] = SHORT[words[0]]
    return " ".join(words)


def grade(evidence):
    """A: shown in A. fumigatus; B: shown only in other human pathogens; C: tested there, not shown; D: no study.
    Studies of plant pathogens do not count."""
    human = []
    for e in evidence:
        if not isinstance(e["shown"], bool):
            raise ValueError(f"shown must be True or False, not {e['shown']!r}")
        if _organism(e["organism"]).startswith(HUMAN):
            human.append((_organism(e["organism"]), e["shown"]))
    shown = [name for name, yes in human if yes]
    if "aspergillus fumigatus" in shown:
        return "A"
    if shown:
        return "B"
    return "C" if human else "D"


def ta_keep(pass1, pass2):
    """Title and abstract: kept for full text if either pass keeps it."""
    return "include" in (str(pass1).strip().lower(), str(pass2).strip().lower())


def audit_sample(keys, share=0.10, minimum=50):
    """The decisions the author checks: a seeded random tenth, at least 50, whatever order the keys arrive in."""
    keys = sorted(keys)
    size = min(len(keys), max(minimum, math.ceil(share * len(keys))))
    return sorted(random.Random(SEED).sample(keys, size))


def reconcile(pass1, pass2, keys, fields):
    """Rows where both passes give the same value in every field, and all other rows with both versions."""
    for frame in (pass1, pass2):
        if frame.duplicated(keys).any():
            raise ValueError("a key appears twice in one pass; add the field that tells the rows apart to the keys")
    both = pass1[keys + fields].merge(pass2[keys + fields], on=keys, how="outer", suffixes=("", "_2"))
    both = both.fillna("")
    clean = lambda s: s.astype(str).str.strip().str.lower()  # noqa: E731
    same = pd.Series(True, index=both.index)
    for name in fields:
        same &= clean(both[name]).eq(clean(both[name + "_2"]))
    return both.loc[same, keys + fields].reset_index(drop=True), both.loc[~same].reset_index(drop=True)
