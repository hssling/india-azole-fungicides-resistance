"""Paper tables for plan v0.2 (Display items): Table 1 register and use, Table 2 surveillance and action plans,
Table 3 governance gaps. Run after 02 (register), 06-08. Run: PYTHONPATH=src python src/09_policy_tables.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
DASH = "–"


def r1(v):
    return DASH if pd.isna(v) else f"{v:.1f}"


def table1():
    t = pd.read_csv(OUT / "t1_register.csv")
    ch = pd.read_csv(OUT / "t_change.csv").set_index("azole")
    cs = pd.read_csv(OUT / "t_change_single.csv").set_index("azole")
    for col, src, field in [("use_2021_22_all", ch, "first_t"), ("use_2024_25_all", ch, "last_t"),
                            ("use_2021_22_single", cs, "first_t"), ("use_2024_25_single", cs, "last_t")]:
        t[col] = t.azole.map(src[field]) if field in src else None
    # 'All' = matched rows (a value in both 2021-22 and 2024-25) naming the azole; 'Single' = matched rows naming only it
    for col, src, field in [("rows_matched_all", ch, "rows_matched"), ("rows_unmatched_all", ch, "rows_unmatched"),
                            ("rows_matched_single", cs, "rows_matched"), ("rows_unmatched_single", cs, "rows_unmatched")]:
        t[col] = t.azole.map(src[field]).map(lambda v: DASH if pd.isna(v) else str(int(v)))
    num = ["products", "crops", "food_uses", "food_uses_without_mrl"]
    tot = {"azole": "Total", "class": "", "routes": "", **{c: int(t[c].sum()) for c in num}}
    for c in ["use_2021_22_all", "use_2024_25_all", "use_2021_22_single", "use_2024_25_single"]:
        tot[c] = None  # a sum across azoles counts two-azole mixtures twice, so no total is given
    for c in ["rows_matched_all", "rows_unmatched_all", "rows_matched_single", "rows_unmatched_single"]:
        tot[c] = DASH
    claims = pd.read_csv(OUT / "t_register_claims.csv", dtype=str).fillna("")
    # products with two azoles and crops with several azoles appear in more than one row: totals count distinct ones
    tot["products"] = claims.product_key.nunique()
    tot["crops"] = claims.loc[claims.crop_key.ne(""), "crop_key"].nunique()
    t = pd.concat([t, pd.DataFrame([tot])], ignore_index=True)
    for c in ["use_2021_22_all", "use_2024_25_all", "use_2021_22_single", "use_2024_25_single"]:
        t[c] = t[c].map(r1)
    t.to_csv(OUT / "table1_register_use.csv", index=False)
    return t


def years(sub, col, yes=lambda v: v not in ("no", "not reported", "none")):
    ys = [str(y) for y, v in zip(sub.year, sub[col]) if yes(str(v))]
    return f"{len(ys)}/{len(sub)}" + (f" ({ys[0]}-{ys[-1]})" if len(ys) > 1 else f" ({ys[0]})" if ys else "")


def table2():
    a = pd.read_csv(ROOT / "data/surveillance_audit.csv")
    rows = []
    for net, sub in a.groupby("network", sort=False):
        genes = sorted({g.strip() for v in sub.azole_target_gene for g in str(v).split(";") if g.strip() != "none"})
        rows.append(dict(panel="A", document=f"{net} annual reports", years=f"{sub.year.min()}-{sub.year.max()}",
                         fungi=years(sub, "fungi_reported"),
                         antifungal_medicines=f"Candida azoles {years(sub, 'candida_azoles')}",
                         aspergillus_or_fungicides=f"Aspergillus azoles {years(sub, 'aspergillus_azoles')}",
                         target_gene="; ".join(genes) or "none",
                         non_patient_sampling="; ".join(sorted(set(sub.non_patient_sampling) - {"none"})) or "none"))
    rows.append(dict(panel="A", document="INFAAR analytical report (animal and fisheries network)", years="2019-2022",
                     fungi="no (bacteria only: E. coli, S. aureus, Aeromonas, Vibrio)", antifungal_medicines="no",
                     aspergillus_or_fungicides="no", target_gene=DASH, non_patient_sampling="farmed animals and fish"))
    p = pd.read_csv(ROOT / "data/state_plans_audit.csv", dtype=str).fillna("")
    u = pd.read_csv(ROOT / "data/plan_update_2026-12-19.csv", dtype=str).fillna("")
    for panel, src in (("B", p), ("C", u)):  # C = dated update obtained at the author check (DEV-7)
        for _, r in src.iterrows():
            rows.append(dict(panel=panel, document=f"{r.state}: {r.plan_title}", years=r.year, fungi=r.mentions_fungi,
                             antifungal_medicines=r.mentions_antifungals,
                             aspergillus_or_fungicides=r.mentions_agri_fungicides, target_gene=DASH,
                             non_patient_sampling=DASH))
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "table2_surveillance_plans.csv", index=False)
    return t


def table3():
    m = pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).fillna("")
    t = m[m.gap != "present"][["stage", "item", "gap", "body", "action", "horizon", "source_id", "mandate_source"]]
    t = t.replace("", DASH)
    t.to_csv(OUT / "table3_governance.csv", index=False)
    return t


if __name__ == "__main__":
    for f in (table1, table2, table3):
        print(f.__name__, len(f()))
