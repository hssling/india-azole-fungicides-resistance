"""The register table: one row per azole."""
import pandas as pd

FOOD_CATEGORIES = ("registered_with_mrl", "registered_no_mrl")
FOOD_STRATA = ("field_crop", "stored_product")


def register_table(rows, pairs, aliases):
    """Products and crops from the label claims; food uses and residue-limit status from the census pairs."""
    classes = {r["azole"]: r["class"] for r in aliases.values() if r["azole"]}
    food = pairs[pairs["category"].isin(FOOD_CATEGORIES) & pairs["stratum"].isin(FOOD_STRATA)]
    out = []
    for azole, group in rows.groupby("azole"):
        uses = food[food["pesticide_key"].eq(azole)]
        out.append({"azole": azole, "class": classes[azole], "products": group["product_key"].nunique(),
                    "crops": group.loc[group["crop_key"].ne(""), "crop_key"].nunique(),
                    "routes": "; ".join(sorted(set(group["route"]))), "food_uses": len(uses),
                    "food_uses_without_mrl": int(uses["category"].eq("registered_no_mrl").sum())})
    return pd.DataFrame(out)
