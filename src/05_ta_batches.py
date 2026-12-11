"""Build the screening batches. Run: PYTHONPATH=src python src/05_ta_batches.py

Batch files hold abstracts, so they stay in data_raw/screening/. The id list and the list of set-aside records mixed in
for the DEV-1 check are committed; screeners are given neither.
"""
import csv
import json
import random
import textwrap
from pathlib import Path

from caz.review import SEED
from caz.screen import has_drug_and_testing_words, make_batches

ROOT = Path(__file__).resolve().parents[1]
OUT, RAW = ROOT / "data" / "screening", ROOT / "data_raw" / "screening"
CHECK, MAX_CHARS = 100, 170_000


def load(stream):
    with open(ROOT / "data_raw" / "search" / f"{stream}.jsonl", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (RAW / "batches").mkdir(parents=True, exist_ok=True)
    ids, check_ids = [], []
    for stream, prefix in (("evidence", "E"), ("cross", "C")):
        records = load(stream)
        kept = [r for r in records if has_drug_and_testing_words(r)]
        aside = sorted((r for r in records if not has_drug_and_testing_words(r)), key=lambda r: r["key"])
        check = random.Random(SEED).sample(aside, min(CHECK, len(aside)))
        pool = sorted(kept + check, key=lambda r: r["key"])
        random.Random(SEED).shuffle(pool)
        checked = {r["key"] for r in check}
        for number, batch in enumerate(make_batches(pool, prefix, MAX_CHARS), 1):
            lines = []
            for key, record in batch:
                ids.append((key, stream, record["key"], number))
                if record["key"] in checked:
                    check_ids.append((key,))
                lines += [f"### {key}", "T: " + " ".join(record["title"].split())]
                lines += textwrap.wrap("A: " + (" ".join(record["abstract"].split()) or "(no abstract)"), 400)
            (RAW / "batches" / f"{prefix}{number:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(stream, "| kept", len(kept), "| set aside", len(aside), "| mixed in for the check", len(check),
              "| batches", number)
    for name, header, rows in (("ids.csv", ["id", "stream", "key", "batch"], ids),
                               ("set_aside_check.csv", ["id"], check_ids)):
        with open(OUT / name, "w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(header)
            writer.writerows(rows)


if __name__ == "__main__":
    main()
