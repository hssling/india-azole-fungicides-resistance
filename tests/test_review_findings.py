"""Faults found by the review before registration (11 December 2026); each is pinned here."""
import json
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

from caz.dppqs import azole_use, change, read_table
from caz.fetch import search_europepmc, search_pubmed
from caz.register import crop_keys, load_aliases, load_crop_map, register_rows, route_of_use
from caz.review import audit_sample, eligible, grade, reconcile, ta_keep
from caz.search import Record, build_queries, dedupe, parse_europepmc, parse_pubmed
from caz.sources import sha256_file

ROOT = Path(__file__).resolve().parents[1]
A = load_aliases(ROOT / "data" / "azole_aliases.csv")
CROPS = load_crop_map(ROOT / "data" / "study24" / "crop_map.csv")
CLAIMS = pd.read_csv(ROOT / "data" / "study24" / "label_claims_raw.csv", dtype=str).fillna("")


def test_evidence_search_names_every_farm_and_medical_azole():
    names = [k for k, v in A.items() if v["group"] == "fungicide"] + [
        "fluconazole", "itraconazole", "voriconazole", "posaconazole", "isavuconazole", "ketoconazole",
        "clotrimazole", "miconazole", "luliconazole", "sertaconazole"]
    extra = ["resistan*", "susceptib*", "fungicide*", "nakaseomyces", "pichia", "neocosmospora", "onychomycosis",
             "keratitis", "ringworm", "aspergillosis"]
    for db, query in build_queries(ROOT / "data" / "search" / "evidence_map.yaml").items():
        low = query.lower()
        assert not [n for n in names + extra if n not in low], db
    epmc = build_queries(ROOT / "data" / "search" / "evidence_map.yaml")["europepmc"]
    assert "TITLE_ABS:(" not in epmc and "TITLE_ABS:tebuconazole" in epmc


def test_per_active_search_also_has_one_query_for_class_wording():
    q = build_queries(ROOT / "data" / "search" / "per_active.yaml", azoles=["tebuconazole"])
    assert "DMI fungicide" in q["pubmed:class"] and "europepmc:class" in q


def test_doi_is_never_taken_from_the_reference_list():
    xml = ('<PubmedArticle><PMID Version="1">5</PMID><ArticleTitle>T</ArticleTitle><PubmedData><ArticleIdList>'
           '<ArticleId IdType="pubmed">5</ArticleId></ArticleIdList><ReferenceList><Reference><ArticleIdList>'
           '<ArticleId IdType="doi">10.9/cited</ArticleId></ArticleIdList></Reference></ReferenceList>'
           "</PubmedData></PubmedArticle>")
    assert parse_pubmed(xml)[0].doi == ""


def test_less_than_and_greater_than_signs_survive_and_core_journal_is_read():
    r = parse_europepmc({"resultList": {"result": [{"pmid": "1", "title": "t", "pubYear": "2020",
                        "abstractText": "<h4>R</h4>MIC <0.5 for 90% and >8 mg/L",
                        "journalInfo": {"journal": {"title": "Mycoses"}}}]}})[0]
    assert r.abstract == "R MIC <0.5 for 90% and >8 mg/L" and r.journal == "Mycoses"


def test_same_title_and_year_with_different_identifiers_stay_apart():
    a = Record("", "1", "10.1/a", "Same title", "2020", "", "", {"pubmed"})
    b = Record("", "2", "10.1/b", "Same title", "2020", "", "", {"pubmed"})
    assert len(dedupe([a, b])) == 2


def test_searches_page_to_the_end_and_check_the_count():
    pages = [{"hitCount": 3, "nextCursorMark": "n", "resultList": {"result": [
        {"pmid": "1", "title": "a"}, {"pmid": "2", "title": "b"}]}},
        {"hitCount": 3, "nextCursorMark": "n", "resultList": {"result": [{"pmid": "3", "title": "c"}]}}]
    urls = []

    def get(url):
        urls.append(url)
        return json.dumps(pages[len(urls) - 1])

    assert [r.pmid for r in search_europepmc("q", get)] == ["1", "2", "3"]
    assert "pageSize=1000" in urls[0] and "resultType=core" in urls[0] and "cursorMark=n" in urls[1]
    with pytest.raises(RuntimeError, match="found 1 of 3"):
        search_europepmc("q", lambda u: json.dumps({"hitCount": 3, "resultList": {"result": [{"pmid": "1"}]}}))

    article = '<PubmedArticle><PMID>{}</PMID><ArticleTitle>x</ArticleTitle></PubmedArticle>'

    def pm(url):
        if "esearch" in url:
            return json.dumps({"esearchresult": {"count": "2", "idlist": ["7", "8"]}})
        return article.format(7) + article.format(8)

    assert [r.pmid for r in search_pubmed("q", pm)] == ["7", "8"]
    with pytest.raises(RuntimeError, match="found 1 of 2"):
        search_pubmed("q", lambda u: pm(u) if "esearch" in u else article.format(7))


def test_seed_treatment_wording_and_codes_and_crop_text_first():
    assert route_of_use("Prochloraz 5.7% + Tebuconazole 1.4% w/w ES", "Chickpea") == "seed treatment"
    assert route_of_use("Ipconazole 2.35% + Metalaxyl 1.88% w/w ME", "Maize",
                        "This is used as seed treatm ent") == "seed treatment"
    assert route_of_use("Tebuconazole 50% + Trifloxystrobin 25% WG", "Potato", "NA Seed dresse r") == "seed treatment"
    assert route_of_use("Hexaconazole 2% FS", "Grape (soil drench)") == "soil"
    assert route_of_use("Hexaconazole 5% EC", "Rice", "40") == "foliar"
    seeded = register_rows(CLAIMS, A, CROPS)
    dressers = seeded[seeded["product_raw"].str.contains("Ipconazole|ES$", regex=True)]
    assert len(dressers) and set(dressers["route"]) == {"seed treatment"}


def test_crops_and_products_are_counted_by_standard_keys():
    rows = register_rows(CLAIMS, A, CROPS)
    assert not rows["crop_key"].isin(["", "unresolved"]).all()
    assert rows[rows["crop_key"].eq("")].empty, "every azole claim crop resolves"
    assert crop_keys("Paddy", CROPS) == ["rice"]
    one = pd.DataFrame({"row_id": ["a", "b"], "actives": ["Hexaconazole", "Hexaconazole"],
                        "product_raw": ["Hexaconazole 5 % EC", "Hexaconazole 5% EC"], "crop_raw": ["Rice", "Paddy"],
                        "waiting_period_raw": ["", ""]})
    out = register_rows(one, A, CROPS)
    assert out["product_key"].nunique() == 1 and set(out["crop_key"]) == {"rice"}
    assert register_rows(CLAIMS, A, CROPS, group="growth regulator")["azole"].unique().tolist() == ["paclobutrazol"]


def book(tmp_path, rows):
    wb = openpyxl.Workbook()
    for row in [["S. No.", "Pesticides", "Group", "2021-22", "2024-25"]] + rows:
        wb.active.append(row)
    wb.save(tmp_path / "t.xlsx")
    return read_table(tmp_path / "t.xlsx")


def test_change_uses_only_rows_reported_in_both_years(tmp_path):
    t = book(tmp_path, [["1", "Hexaconazole", "f", 10, 15], ["2", "Hexaconazole", "i", "", 100],
                        ["3", "Tebuconazole", "f", "", 5]])
    out = change(t, A, "2021-22", "2024-25").set_index("azole")
    h = out.loc["hexaconazole"]
    assert (h.first_t, h.last_t, h.difference, h.ratio, h.rows_matched, h.rows_unmatched) == (10, 15, 5, 1.5, 1, 1)
    assert out.loc["tebuconazole"].rows_matched == 0 and pd.isna(out.loc["tebuconazole"].difference)
    assert "ai_t" not in azole_use(t, A).columns


BASE = dict(india=True, english=True, design="susceptibility", method="CLSI M38-A2", isolates=10, mechanism=False,
            environmental=False)


def test_eligibility_reads_method_versions_and_refuses_unclear_input():
    assert eligible(BASE)[0] and eligible({**BASE, "method": "EUCAST E.Def 9.4", "design": "Susceptibility"})[0]
    assert eligible({**BASE, "design": "Review"}) == (False, "review")
    for bad in ({"mechanism": "no"}, {"environmental": None}, {"isolates": float("nan")}, {"isolates": "12"}):
        with pytest.raises(ValueError):
            eligible({**BASE, **bad})


def test_grade_counts_human_pathogens_only_and_refuses_text_answers():
    assert grade([{"organism": " A. fumigatus ", "shown": True}]) == "A"
    assert grade([{"organism": "Fusarium graminearum", "shown": True}]) == "D"
    assert grade([{"organism": "Botrytis cinerea", "shown": False}]) == "D"
    assert grade([{"organism": "Fusarium solani", "shown": True}]) == "B"
    with pytest.raises(ValueError):
        grade([{"organism": "Aspergillus fumigatus", "shown": "no"}])


def test_screening_rules_either_pass_keeps_and_audit_is_fixed():
    assert ta_keep("exclude", "include") and ta_keep("include", "include") and not ta_keep("exclude", "exclude")
    keys = [f"k{i}" for i in range(1000)]
    assert len(audit_sample(keys)) == 100 and audit_sample(keys) == audit_sample(list(reversed(keys)))
    assert len(audit_sample(keys[:200])) == 50 and len(audit_sample(keys[:20])) == 20
    twice = pd.DataFrame({"key": ["a", "a"], "v": ["1", "2"]})
    with pytest.raises(ValueError):
        reconcile(twice, twice, ["key"], ["v"])


def test_binary_files_are_hashed_as_they_are(tmp_path):
    import hashlib
    (tmp_path / "a.pdf").write_bytes(b"x\r\ny")
    (tmp_path / "a.csv").write_bytes(b"x\r\ny")
    assert sha256_file(tmp_path / "a.pdf") == hashlib.sha256(b"x\r\ny").hexdigest()
    assert sha256_file(tmp_path / "a.csv") == hashlib.sha256(b"x\ny").hexdigest()


def test_europepmc_phrases_carry_no_wildcard_because_the_database_ignores_it():
    import re as _re
    for name, kwargs in (("per_active.yaml", {"azoles": ["tebuconazole"]}), ("evidence_map.yaml", {})):
        for key, query in build_queries(ROOT / "data" / "search" / name, **kwargs).items():
            if key.startswith("europepmc"):
                assert not [p for p in _re.findall(r'"([^"]*)"', query) if "*" in p], key
    q = build_queries(ROOT / "data" / "search" / "per_active.yaml", azoles=["tebuconazole"])["europepmc:class"]
    assert 'TITLE_ABS:"DMI fungicide"' in q and 'TITLE_ABS:"DMI fungicides"' in q
