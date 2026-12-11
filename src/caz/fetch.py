"""Run a search to the last record and check the count. get(url) -> response text is supplied by the runner."""
import json
from urllib.parse import quote

from caz.search import parse_europepmc, parse_pubmed

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=core&pageSize=1000"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
PUBMED_LIMIT, BATCH = 9999, 200


def _check(found, total):
    if found != total:
        raise RuntimeError(f"found {found} of {total} records")


def search_europepmc(query, get):
    records, cursor, total = [], "*", None
    while True:
        page = json.loads(get(f"{EPMC}&cursorMark={quote(cursor)}&query={quote(query)}"))
        total = page["hitCount"] if total is None else total
        batch = parse_europepmc(page)
        records += batch
        following = page.get("nextCursorMark")
        if not batch or len(records) >= total or not following or following == cursor:
            break
        cursor = following
    _check(len(records), total)
    return records


def search_pubmed(query, get):
    found = json.loads(get(f"{EUTILS}esearch.fcgi?db=pubmed&retmode=json&retmax={PUBMED_LIMIT}&term={quote(query)}"))
    found = found["esearchresult"]
    total, ids = int(found["count"]), found["idlist"]
    if total > PUBMED_LIMIT:
        raise RuntimeError(f"{total} records exceed the {PUBMED_LIMIT} that one search returns; split the query by year")
    _check(len(ids), total)
    records = []
    for i in range(0, len(ids), BATCH):
        records += parse_pubmed(get(f"{EUTILS}efetch.fcgi?db=pubmed&retmode=xml&id={','.join(ids[i:i + BATCH])}"))
    _check(len(records), total)
    return records
