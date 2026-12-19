"""Q8 governance-gap matrix checks (plan v0.2, 'Q8 rules').

validate(matrix, register) returns a list of problems; an empty list means the matrix meets the plan's rules.
"""
STAGES = tuple("abcdefg")
CODES = ("present", "partial", "absent", "not found in the documents examined")
HORIZONS = ("short", "medium")
ITEMS = ("a1", "a2", "b1", "b2", "b3", "c1", "d1", "d2", "d3", "e1", "e2",
         "f1", "f2", "f3", "f4", "f5", "g1")
BENCHMARK_SOURCES = ("efsa_2025", "who_fppl_2022")
NO_BODY = "no body identified in the documents examined"
COLUMNS = ("stage", "item", "india_now", "source_id", "page", "quote", "benchmark", "benchmark_source",
           "gap", "body", "mandate_source", "action", "horizon")


def _s(v):
    return "" if v is None or (isinstance(v, float) and v != v) else str(v).strip()


def validate(matrix, register):
    """matrix: DataFrame with COLUMNS; register: set of source_ids in data/source_register.csv."""
    probs = [f"missing column {c}" for c in COLUMNS if c not in matrix.columns]
    if probs:
        return probs
    for st in STAGES:
        if st not in set(matrix["stage"].map(_s)):
            probs.append(f"stage {st} missing")
    items = list(matrix["item"].map(_s))
    probs += [f"item {i} missing" for i in ITEMS if i not in items]
    probs += [f"item {i} not in the fixed list" for i in items if i not in ITEMS]
    probs += [f"item {i} repeated" for i in set(items) if items.count(i) > 1]
    for _, r in matrix.iterrows():
        r = {c: _s(r[c]) for c in COLUMNS}
        it = r["item"]
        if r["stage"] != it[:1]:
            probs.append(f"{it}: stage {r['stage']} does not match item")
        if r["gap"] not in CODES:
            probs.append(f"{it}: gap code {r['gap']!r} not fixed")
        if r["source_id"] not in register:
            probs.append(f"{it}: source {r['source_id']!r} not in register")
        if not r["page"] or not r["quote"] or not r["india_now"]:
            probs.append(f"{it}: india_now, page and quote required")
        if r["benchmark"] != "no benchmark" and r["benchmark_source"] not in BENCHMARK_SOURCES:
            probs.append(f"{it}: benchmark must come from {BENCHMARK_SOURCES} or read 'no benchmark'")
        has_action = any(r[c] for c in ("action", "body", "mandate_source", "horizon"))
        if r["gap"] == "present":
            if has_action:
                probs.append(f"{it}: present rows carry no action")
            continue
        if not (r["action"] and r["body"] and r["horizon"]):
            probs.append(f"{it}: non-present row needs action, body and horizon")
        if r["horizon"] and r["horizon"] not in HORIZONS:
            probs.append(f"{it}: horizon {r['horizon']!r} not fixed")
        if r["body"] == NO_BODY:
            if r["horizon"] != "medium":
                probs.append(f"{it}: no mandated body -> horizon must be medium")
        elif r["body"] and r["mandate_source"] not in register:
            probs.append(f"{it}: body named without a mandate source in the register")
    return probs


def unsettled(reader1, reader2):
    """Items where the readers differ on gap or quote and reader 2's row has no settlement note."""
    a = reader1.set_index("item")
    out = []
    for _, r in reader2.iterrows():
        it = _s(r["item"])
        if it not in a.index:
            out.append(it)
            continue
        differs = _s(a.loc[it, "gap"]) != _s(r["gap"]) or _s(a.loc[it, "quote"]) != _s(r["quote"])
        if differs and not _s(r.get("settlement", "")):
            out.append(it)
    return out


def eml_not_on_nlem(medicines):
    """Azoles listed on the WHO Model List (who_eml_24) but not on NLEM 2022, from outputs/t_medicines.csv."""
    listed = lambda lid: set(medicines[(medicines.list_id == lid) & (medicines.listed == "yes")].medicine)
    return sorted(listed("who_eml_24") - listed("nlem_2022"))
