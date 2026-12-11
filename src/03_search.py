"""Run the registered searches once. Run: PYTHONPATH=src python src/03_search.py

Identifiers, titles and counts are written to data/search/ and outputs/; abstracts stay in data_raw/search/.
"""
import csv
import datetime as dt
import json
from pathlib import Path

import pandas as pd

from caz.fetch import http_get, search_europepmc, search_pubmed
from caz.search import build_queries, dedupe

ROOT = Path(__file__).resolve().parents[1]
RUNNERS = {"pubmed": search_pubmed, "europepmc": search_europepmc}
FIELDS = ["key", "pmid", "doi", "title", "year", "journal", "sources"]


def main():
    azoles = pd.read_csv(ROOT / "outputs" / "t1_register.csv")["azole"].tolist()
    streams = {"evidence": build_queries(ROOT / "data" / "search" / "evidence_map.yaml"),
               "cross": build_queries(ROOT / "data" / "search" / "per_active.yaml", azoles=azoles)}
    raw = ROOT / "data_raw" / "search"
    raw.mkdir(parents=True, exist_ok=True)
    log = []
    for stream, queries in streams.items():
        found = []
        for query_id, query in queries.items():
            database = query_id.split(":")[0]
            records = RUNNERS[database](query, http_get)
            for record in records:
                record.sources = {query_id}
            found += records
            log.append({"stream": stream, "query_id": query_id, "database": database, "query": query,
                        "records": len(records), "date": dt.date.today().isoformat()})
            print(stream, query_id, len(records), flush=True)
        merged = dedupe(found)
        with open(raw / f"{stream}.jsonl", "w", encoding="utf-8") as fh:
            for r in merged:
                fh.write(json.dumps({**r.__dict__, "sources": sorted(r.sources)}, ensure_ascii=False) + "\n")
        with open(ROOT / "data" / "search" / f"records_{stream}.csv", "w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, FIELDS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows({**r.__dict__, "sources": "; ".join(sorted(r.sources))} for r in merged)
        print(f"== {stream}: {len(found)} found, {len(merged)} after merging")
    pd.DataFrame(log).to_csv(ROOT / "outputs" / "search_log.csv", index=False)


if __name__ == "__main__":
    main()
