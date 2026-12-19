"""Q7 (plan v0.2): State ranking for sentinel environmental sampling. Run: PYTHONPATH=src python src/07_states.py

Writes outputs/t_lus_area_2023-24.csv, t_state_ranking.csv, t_state_ranking_exact_only.csv, t_crop_unmatched.csv,
t_state_rho.json, figures/Fig3_states.{png,tif,eps}; STATE_RANKING_MIRRORS_AREA.txt if rho >= 0.9.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from caz.lus import parse_table10  # noqa: E402
from caz.states import norm_state, rank_agreement, state_ranking, unmatched_crops  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
STUDY23 = ROOT / "data" / "study23"  # copies of study 23 site lists, hashes in MANIFEST.csv
# City -> State for 2025 AMRSN site rows whose State the report does not print (geography, not data).
CITY_STATE = {"Bhopal": "Madhya Pradesh", "Bhubaneswar": "Odisha", "Chandigarh": "Chandigarh", "Chennai": "Tamil Nadu",
              "Delhi": "Delhi", "New Delhi": "Delhi", "Faridabad": "Haryana", "Gorakhpur": "Uttar Pradesh",
              "Hyderabad": "Telangana", "Imphal": "Manipur", "Jodhpur": "Rajasthan", "Kolkata": "West Bengal",
              "Lucknow": "Uttar Pradesh", "Manipal": "Karnataka", "Mumbai": "Maharashtra", "Muzaffarpur": "Bihar",
              "Puducherry": "Puducherry", "Pune": "Maharashtra", "Rishikesh": "Uttarakhand",
              "Silvassa": "Dadra and Nagar Haveli and Daman and Diu", "Srinagar": "Jammu and Kashmir",
              "Ujjain": "Madhya Pradesh", "Vellore": "Tamil Nadu", "Wardha": "Maharashtra"}


def network_states():
    states = set()
    for f in ("sites_amrsn.csv", "sites_narsnet.csv"):
        d = pd.read_csv(STUDY23 / f, dtype=str).fillna("")
        d = d[d.report_year == "2025"]
        for st, city in zip(d.state, d.city):
            name = st or CITY_STATE.get(city.strip(), "")
            if not name:
                raise SystemExit(f"no State for 2025 site city {city!r}")
            states.add(norm_state(name))
    return states


def consumption_2024_25():
    raw = pd.read_excel(ROOT / "data_raw/dppqs_statewise_consumption_2021-26.xlsx", header=None)
    head = raw.index[raw.iloc[:, 2].astype(str).str.strip().eq("2021-22")][0]
    col = [c for c in raw.columns if str(raw.iloc[head, c]).strip() == "2024-25"][0]
    rows = raw.iloc[head + 1:]
    rows = rows[pd.to_numeric(rows.iloc[:, 0], errors="coerce").notna()]
    return pd.DataFrame({"state": rows.iloc[:, 1].astype(str).str.strip(),
                         "tonnes": pd.to_numeric(rows.iloc[:, col], errors="coerce")})


def main():
    lus = parse_table10(ROOT / "data_raw/crop_area/lus_2023-24.pdf")
    lus.to_csv(OUT / "t_lus_area_2023-24.csv", index=False, lineterminator="\n")
    lus = lus[lus.state != "ALL INDIA"]
    cross = pd.read_csv(ROOT / "data/crop_area_crosswalk.csv", dtype=str).fillna("")
    pd.DataFrame({"crop_key": unmatched_crops(cross)}).to_csv(OUT / "t_crop_unmatched.csv", index=False, lineterminator="\n")
    matched = cross[cross.lus_col != ""].assign(lus_col=lambda d: d.lus_col.astype(int))
    claims = pd.read_csv(OUT / "t_register_claims.csv")
    pairs = pd.read_csv(ROOT / "data/study24/census_pairs.csv", dtype=str)
    azoles = set(claims.azole)
    no_mrl = set(pairs[(pairs.pesticide_key.isin(azoles)) & (pairs.category == "registered_no_mrl")].crop_key)
    # unit = Table 10 column; weight = distinct azoles registered on any crop mapped to it (group columns once)
    cm = claims.merge(matched[["crop_key", "lus_col", "match"]], on="crop_key")
    units = cm.groupby("lus_col").agg(n_azoles=("azole", "nunique"), match=("match", "first")).reset_index()
    unit_no_mrl = set(matched[matched.crop_key.isin(no_mrl)].lus_col.astype(str))
    sites, cons = network_states(), consumption_2024_25()
    results = {}
    for label, keep in (("all", units), ("exact_only", units[units.match == "exact"])):
        area = lus[lus.col.isin(keep.lus_col)].rename(columns={"col": "crop_key"}).assign(crop_key=lambda d: d.crop_key.astype(str))
        inten = keep.assign(crop_key=keep.lus_col.astype(str))[["crop_key", "n_azoles"]]
        r = state_ranking(area, inten, unit_no_mrl, cons, sites)
        totals = lus[lus.col == 83][["state", "kha"]]
        plain = area.groupby("state", as_index=False)["kha"].sum()
        results[label] = {"rho_total_area": rank_agreement(r, totals), "rho_matched_area": rank_agreement(r, plain),
                          "n_states": int((r.weighted_area > 0).sum())}
        r = r.merge(totals.assign(state=totals.state.map(norm_state)).rename(columns={"kha": "total_area_kha"}), on="state", how="left")
        r.to_csv(OUT / ("t_state_ranking.csv" if label == "all" else "t_state_ranking_exact_only.csv"), index=False, lineterminator="\n")
        if label == "all":
            ranking = r
    missing_cons = sorted(set(ranking.state) - set(cons.state.map(norm_state)))
    results.update({"units": units.to_dict("records"), "states_without_consumption_row": missing_cons,
                    "network_states_2025": sorted(sites)})
    json.dump(results, open(OUT / "t_state_rho.json", "w", encoding="utf-8"), indent=1)
    flag = OUT / "STATE_RANKING_MIRRORS_AREA.txt"
    if results["all"]["rho_total_area"] >= 0.9:
        flag.write_text(f"rho = {results['all']['rho_total_area']:.3f} >= 0.9 (plan v0.2): Figure 2 goes to the supplement.\n")
    elif flag.exists():
        flag.unlink()
    figure(ranking)
    print(json.dumps({k: v for k, v in results.items() if k != "units"}, indent=1))


def figure(r):
    top = r.sort_values("weighted_area", ascending=False).head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(6.75, 5.2))
    ax.barh(top.state, top.weighted_area / 1000, color=["#1f4e79" if s else "#9dc3e6" for s in top.network_site])
    ax.set_xlabel("Registration-weighted crop area (million hectare x registered azoles), 2023-24")
    for y, (v, sh) in enumerate(zip(top.weighted_area / 1000, top.share_no_mrl)):
        ax.text(v, y, f"  {sh:.0%}", va="center", fontsize=7)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Where to start sampling: top 15 States", fontsize=10, loc="left")
    fig.text(0.01, 0.005, "Dark bars: State has an AMRSN or NARS-Net site (2025). Labels: share of weighted area in crops "
             "with an azole use lacking a matching explicit MRL.", fontsize=6.5)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    for ext, kw in (("png", {"dpi": 300}), ("tif", {"dpi": 1200, "pil_kwargs": {"compression": "tiff_lzw"}}), ("eps", {})):
        fig.savefig(OUT / "figures" / f"Fig3_states.{ext}", **kw)
    plt.close(fig)


if __name__ == "__main__":
    main()
