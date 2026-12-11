"""Title and abstract screening: the word rule (DEV-1), batching and strict reading of decisions."""
import csv
import re
from pathlib import Path

from caz.register import load_aliases

ROOT = Path(__file__).resolve().parents[2]
MEDICAL = ["fluconazole", "itraconazole", "voriconazole", "posaconazole", "isavuconazole", "ketoconazole",
           "clotrimazole", "miconazole", "luliconazole", "sertaconazole", "eberconazole", "efinaconazole", "econazole",
           "oxiconazole"]
FARM = [k for k, v in load_aliases(ROOT / "data" / "azole_aliases.csv").items() if v["group"] == "fungicide"]
DRUG = re.compile(r"azole|antifungal|fungicid|\bTR34|\bTR46|cyp51|\bERG11|" + "|".join(FARM + MEDICAL), re.I)
TESTING = re.compile(r"resistan|susceptib|\bMICs?\b|minimum inhibitory|sensitiv|mutation", re.I)
DECISIONS = ("include", "exclude")


def has_drug_and_testing_words(record):
    """True when the record goes to screening: no abstract, or both an antifungal word and a testing word."""
    if not record["abstract"]:
        return True
    text = record["title"] + " " + record["abstract"]
    return bool(DRUG.search(text) and TESTING.search(text))


def make_batches(records, prefix, max_chars):
    """[[(id, record), ...], ...] in the order given, each batch within max_chars of title and abstract."""
    batches, size = [], max_chars + 1
    for number, record in enumerate(records, 1):
        length = len(record["title"]) + len(record["abstract"])
        if size + length > max_chars:
            batches.append([])
            size = 0
        batches[-1].append((f"{prefix}{number:04d}", record))
        size += length
    return batches


def collect(folder, expected):
    """id -> decision from every CSV in a pass folder; every expected record exactly once, nothing else."""
    found = {}
    for path in sorted(Path(folder).glob("*.csv")):
        with open(path, encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                key, decision = row["id"].strip(), row["decision"].strip().lower()
                if decision not in DECISIONS:
                    raise ValueError(f"{path.name} {key}: decision must be include or exclude, not {decision!r}")
                if key in found:
                    raise ValueError(f"{key} decided twice")
                found[key] = decision
    missing, unknown = set(expected) - set(found), set(found) - set(expected)
    if missing:
        raise ValueError(f"{len(missing)} records missing, for example {sorted(missing)[:5]}")
    if unknown:
        raise ValueError(f"unknown records: {sorted(unknown)[:5]}")
    return found
