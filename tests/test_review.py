import pandas as pd

from caz.review import eligible, grade, reconcile

BASE = dict(india=True, english=True, design="susceptibility", method="CLSI", isolates=9, mechanism=False,
            environmental=False)


def test_floor_and_exceptions():
    assert eligible(BASE) == (False, "under 10 isolates")
    assert eligible({**BASE, "isolates": 10}) == (True, "included")
    assert eligible({**BASE, "environmental": True})[0]
    assert eligible({**BASE, "mechanism": True})[0]
    case = {**BASE, "design": "case report", "isolates": 1}
    assert eligible(case) == (False, "case report without mechanism")
    assert eligible({**case, "mechanism": True})[0]


def test_other_exclusions():
    ten = {**BASE, "isolates": 10}
    assert eligible({**ten, "india": False}) == (False, "not India")
    assert eligible({**ten, "english": False}) == (False, "not English")
    assert eligible({**ten, "design": "review"}) == (False, "review")
    assert eligible({**ten, "method": "disk"}) == (False, "not CLSI or EUCAST")
    assert eligible({**ten, "method": "disk", "mechanism": True})[0]


def test_grade_takes_the_highest():
    assert grade([]) == "D"
    assert grade([{"organism": "Candida tropicalis", "shown": True},
                  {"organism": "Aspergillus fumigatus", "shown": False}]) == "B"
    assert grade([{"organism": "Aspergillus fumigatus", "shown": True}]) == "A"
    assert grade([{"organism": "Aspergillus fumigatus", "shown": False}]) == "C"


def test_reconcile_separates_agreement_from_disagreement_and_keeps_one_sided_rows():
    one = pd.DataFrame({"key": ["a", "b", "c"], "include": ["yes", "no", "yes"]})
    two = pd.DataFrame({"key": ["a", "b"], "include": ["YES ", "yes"]})
    agreed, differ = reconcile(one, two, ["key"], ["include"])
    assert agreed["key"].tolist() == ["a"] and agreed["include"].tolist() == ["yes"]
    assert sorted(differ["key"]) == ["b", "c"]
    assert differ.set_index("key").loc["c", "include_2"] == ""
