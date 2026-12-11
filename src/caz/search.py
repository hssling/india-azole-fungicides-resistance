"""Search strings, record parsing and de-duplication."""
import html
import re
from dataclasses import dataclass, field

import yaml


@dataclass
class Record:
    key: str
    pmid: str
    doi: str
    title: str
    year: str
    journal: str
    abstract: str
    sources: set = field(default_factory=set)


def build_queries(yaml_path, azoles=None):
    """Query strings by database, or by database:azole where the file asks for one search per azole."""
    spec = yaml.safe_load(open(yaml_path, encoding="utf-8"))
    quoted = lambda t: f'"{t}"' if " " in t else t  # noqa: E731

    def fill(template, azole=""):
        def group(match):
            suffix = f"[{match[2]}]" if match[2] else ""
            return " OR ".join(quoted(t) + suffix for t in spec[match[1]])
        return re.sub(r"\{(organisms|topic)(?::(\w+))?\}", group, template).replace("{azole}", azole)

    databases = ("pubmed", "europepmc")
    if spec.get("per_azole"):
        return {f"{db}:{a}": fill(spec[db], a) for db in databases for a in azoles}
    return {db: fill(spec[db]) for db in databases}


def _text(fragment):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", fragment or "")).split())


def _first(pattern, text):
    found = re.search(pattern, text, re.S)
    return _text(found[1]) if found else ""


def parse_pubmed(xml):
    out = []
    for art in re.findall(r"<PubmedArticle>.*?</PubmedArticle>", xml, re.S):
        pmid = _first(r"<PMID[^>]*>(\d+)", art)
        abstract = " ".join(_text(a) for a in re.findall(r"<AbstractText[^>]*>(.*?)</AbstractText>", art, re.S))
        out.append(Record("", pmid, _first(r'<ArticleId IdType="doi">(.*?)</ArticleId>', art).lower(),
                          _first(r"<ArticleTitle[^>]*>(.*?)</ArticleTitle>", art),
                          _first(r"<PubDate>.*?(\d{4})", art), _first(r"<ISOAbbreviation>(.*?)<", art), abstract,
                          {"pubmed"}))
    return out


def parse_europepmc(obj):
    return [Record("", r.get("pmid", ""), r.get("doi", "").lower(), _text(r.get("title", "")),
                   str(r.get("pubYear", "")), r.get("journalTitle", ""), _text(r.get("abstractText", "")),
                   {"europepmc"}) for r in obj["resultList"]["result"]]


def dedupe(records):
    """Merge records sharing a PMID, a DOI, or a title and year; the first seen keeps its fields."""
    out, index = [], {}
    for record in records:
        title = re.sub(r"[^a-z0-9]", "", record.title.lower())
        keys = [k for k in (record.pmid and "pmid:" + record.pmid, record.doi and "doi:" + record.doi.lower(),
                            title and f"title:{title}:{record.year}") if k]
        kept = next((index[k] for k in keys if k in index), None)
        if kept is None:
            kept = Record(keys[0], record.pmid, record.doi.lower(), record.title, record.year, record.journal,
                          record.abstract, set(record.sources))
            out.append(kept)
        else:
            kept.sources |= record.sources
            for name in ("pmid", "doi", "abstract", "journal"):
                setattr(kept, name, getattr(kept, name) or getattr(record, name))
        index.update({k: kept for k in keys})
    return out
