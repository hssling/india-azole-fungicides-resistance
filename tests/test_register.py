from pathlib import Path

import pandas as pd

from caz.register import azoles_in, load_aliases, load_crop_map, register_rows, route_of_use

CROPS = load_crop_map(Path(__file__).resolve().parents[1] / "data" / "study24" / "crop_map.csv")
A = load_aliases(Path(__file__).resolve().parents[1] / "data" / "azole_aliases.csv")


def test_combination_counts_each_azole_once():
    assert azoles_in("Azoxystrobin + Tebuconazole + Thiamethoxam", A) == ["tebuconazole"]
    assert azoles_in("Propiconazole + Difenconazole", A) == ["difenoconazole", "propiconazole"]
    assert azoles_in("Tebuconazole + Tebuconazole", A) == ["tebuconazole"]


def test_names_without_the_azole_suffix_and_misspellings_are_matched():
    assert azoles_in("Bitertanol", A) == ["bitertanol"]
    assert azoles_in("Epoxyconazole", A) == ["epoxiconazole"]
    assert azoles_in("Prochloraz + Triadimefon", A) == ["prochloraz", "triadimefon"]


def test_excluded_names_are_not_azoles():
    assert azoles_in("Tricyclazole + Etoxazole + Carfentrazole", A) == []
    assert azoles_in("Paclobutrazol", A) == []
    assert azoles_in("Paclobutrazole", A, group="growth regulator") == ["paclobutrazol"]


def test_route_of_use():
    assert route_of_use("Tebuconazole 2% DS", "Wheat") == "seed treatment"
    assert route_of_use("Hexaconazole 5% EC", "Okra (seed treatment)") == "seed treatment"
    assert route_of_use("Hexaconazole 4% GR", "Rice") == "soil"
    assert route_of_use("Prochloraz 45% EC", "Mango (post harvest dip)") == "post-harvest"
    assert route_of_use("Propiconazole 25% EC", "Wheat") == "foliar"


def test_register_rows_one_per_azole_and_marks_combinations():
    claims = pd.DataFrame({"row_id": ["a", "b"], "actives": ["Propiconazole + Difenconazole", "Mancozeb"],
                           "product_raw": ["P 15% + D 15% EC", "Mancozeb 75% WP"], "crop_raw": ["Rice", "Potato"]})
    out = register_rows(claims, A, CROPS)
    assert out["azole"].tolist() == ["difenoconazole", "propiconazole"]
    assert out["combination"].all() and set(out["route"]) == {"foliar"}


def test_every_azole_like_active_in_the_register_is_decided():
    """No spelling may fall through: each such name is a fungicide azole, the growth regulator or a listed exclusion."""
    claims = pd.read_csv(Path(__file__).resolve().parents[1] / "data" / "study24" / "label_claims_raw.csv")
    names = {p.strip().lower() for a in claims["actives"].dropna() for p in a.split("+")
             if any(k in p.lower() for k in ("azol", "azeb", "bitertanol", "prochloraz", "flutriafol", "myclobutanil",
                                              "triadim", "imazalil", "triflumizole", "mizole"))}
    assert names <= set(A), sorted(names - set(A))


def test_a_name_printed_with_strength_and_formulation_is_still_matched():
    assert azoles_in("Tebuconazole 25.9% EC", A) == ["tebuconazole"]
    assert azoles_in("Captan 70% + Hexaconazole 5% WP", A) == ["hexaconazole"]
    assert azoles_in("Tricyclazole 75% WP", A) == []
