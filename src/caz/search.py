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
    """Query strings by database; where the file asks for one search per azole, by database:azole, plus one
    database:class query for studies that name only the class."""
    spec = yaml.safe_load(open(yaml_path, encoding="utf-8"))
    quoted = lambda t: f'"{t}"' if " " in t or "-" in t else t  # noqa: E731

    def fill(template, azole=""):
        def group(match):
            name, form = match[1], match[2]
            if form == "tiab":
                return " OR ".join(quoted(t) + "[tiab]" for t in spec[name])
            if form == "epmc":  # one field prefix per term: a bracket after TITLE_ABS: is not relied on
                terms = []
                for t in spec[name]:
                    # a wildcard inside a quoted phrase is ignored by Europe PMC (checked 11 December 2026)
                    terms += [t[:-1], t[:-1] + "s"] if " " in t and t.endswith("*") else [t]
                return " OR ".join("TITLE_ABS:" + quoted(t) for t in terms)
            return " OR ".join(quoted(t) for t in spec[name])
        return re.sub(r"\{(organisms|topic|classes)(?::(\w+))?\}", group, template).replace("{azole}", azole)

    databases = ("pubmed", "europepmc")
    if spec.get("per_azole"):
        queries = {f"{db}:{a}": fill(spec[db], a) for db in databases for a in azoles}
        queries.update({f"{db}:class": fill(spec[db + "_class"]) for db in databases})
        return queries
    return {db: fill(spec[db]) for db in databases}


def _text(fragment):
    # only real tags are removed, so "<0.5 mg/L" survives
    return " ".join(html.unescape(re.sub(r"</?[A-Za-z][^<>]*>", " ", fragment or "")).split())


def _first(pattern, text):
    found = re.search(pattern, text, re.S)
    return _text(found[1]).strip(" ") if found else ""


def _raw(pattern, text):
    found = re.search(pattern, text, re.S)
    return found[1] if found else ""


def parse_pubmed(xml):
    out = []
    # textbook chapters (StatPearls and the like) come as PubmedBookArticle
    for art in re.findall(r"<Pubmed(?:Book)?Article>.*?</Pubmed(?:Book)?Article>", xml, re.S):
        # the article's own identifiers only: cited papers carry theirs inside ReferenceList
        own = re.sub(r"<ReferenceList>.*</ReferenceList>", "", art, flags=re.S)
        doi = (_first(r'<ArticleId IdType="doi">(.*?)</ArticleId>', own)
               or _first(r'<ELocationID EIdType="doi"[^>]*>(.*?)</ELocationID>', own))
        abstract = " ".join(_text(a) for a in re.findall(r"<AbstractText[^>]*>(.*?)</AbstractText>", own, re.S))
        out.append(Record("", _first(r"<PMID[^>]*>(\d+)", own), doi.lower(),
                          _text(re.sub(r"</?[ib]>|</?su[bp]>", "", _raw(r"<ArticleTitle[^>]*>(.*?)</ArticleTitle>",
                                                                         own))),
                          _first(r"<PubDate>.*?(\d{4})", own), _first(r"<ISOAbbreviation>(.*?)<", own)
                          or _first(r"<BookTitle[^>]*>(.*?)</BookTitle>", own), abstract,
                          {"pubmed"}))
    return out


def parse_europepmc(obj):
    return [Record("", r.get("pmid", ""), r.get("doi", "").lower(), _text(r.get("title", "")),
                   str(r.get("pubYear", "")),
                   r.get("journalTitle") or r.get("journalInfo", {}).get("journal", {}).get("title", ""),
                   _text(r.get("abstractText", "")), {"europepmc"}) for r in obj["resultList"]["result"]]


def dedupe(records):
    """Merge records sharing a PMID or a DOI, or a title and year where neither identifier differs."""
    out, index = [], {}

    def clash(a, b):
        return (a.pmid and b.pmid and a.pmid != b.pmid) or (a.doi and b.doi and a.doi.lower() != b.doi.lower())

    for record in records:
        title = re.sub(r"[^a-z0-9]", "", record.title.lower())
        keys = [k for k in (record.pmid and "pmid:" + record.pmid, record.doi and "doi:" + record.doi.lower(),
                            title and f"title:{title}:{record.year}") if k]
        kept = next((index[k] for k in keys
                     if k in index and not (k.startswith("title:") and clash(index[k], record))), None)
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
