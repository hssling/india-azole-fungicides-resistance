"""Q6 medicines at stake (plan v0.2)."""
from pathlib import Path

import pandas as pd

from caz.medicines import LISTS, MEDICINES, settle

ROOT = Path(__file__).resolve().parents[1]


def test_extract_covers_lists_and_medicines():
    for name in ("medicines_extract.csv", "medicines_reader2.csv"):
        d = pd.read_csv(ROOT / "data" / name, dtype=str).fillna("")
        assert set(zip(d.list_id, d.medicine)) == {(l, m) for l in LISTS for m in MEDICINES}, name


def test_listed_rows_cite_page_and_quote():
    d = pd.read_csv(ROOT / "data" / "medicines_extract.csv", dtype=str).fillna("")
    yes = d[d.listed == "yes"]
    assert len(yes) > 0 and yes.page.ne("").all() and yes.quote.ne("").all()
    assert all(m in q.lower() for m, q in zip(yes.medicine, yes.quote))


def _row(listed, quote, page="5"):
    return {"list_id": "nlem_2022", "medicine": "voriconazole", "listed": listed, "section": "6", "page": page, "quote": quote}


def test_disagreements_are_settled():
    r1 = pd.DataFrame([_row("no", "")])
    r2 = pd.DataFrame([_row("yes", "6.3 Voriconazole Tablet 200 mg")])
    out = settle(r1, r2)
    assert out.listed.item() == "yes" and out.settled_by.item().startswith("rule:")
    agree = settle(pd.DataFrame([_row("no", "")]), pd.DataFrame([_row("no", "")]))
    assert agree.settled_by.item() == "agree"
    none = settle(pd.DataFrame([_row("yes", "fluconazole")]), pd.DataFrame([_row("no", "")]))
    assert none.listed.item() == "not found in the documents examined"


FPPL_NAMED = {"fluconazole", "isavuconazole", "itraconazole", "posaconazole", "voriconazole"}


def test_fppl_names_five_azoles_after_author_correction():
    t = pd.read_csv(ROOT / "outputs/t_medicines.csv", dtype=str).fillna("")
    f = t[t.list_id == "who_fppl_2022"]
    assert set(f[f.listed == "yes"].medicine) == FPPL_NAMED
    assert (f[f.listed == "yes"].page == "pdf 40 (printed 30)").all()
    assert f[f.listed == "yes"].settled_by.str.startswith("author correction").all()


def test_corrected_quotes_are_contiguous_reader2_passages():
    t = pd.read_csv(ROOT / "outputs/t_medicines.csv", dtype=str).fillna("").set_index(["list_id", "medicine"])
    assert t.loc[("who_eml_24", "voriconazole"), "quote"] == "voriconazole* Tablet: 50 mg; 200 mg"
    assert t.loc[("nlem_2022", "itraconazole"), "quote"] == "6.5.5 Itraconazole S,T Capsule 100 mg"
