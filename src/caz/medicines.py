"""Q6: which azole antifungal medicines are listed (plan v0.2). Two readers; disagreements settled by the quoted text."""
import pandas as pd

LISTS = ("nlem_2022", "who_eml_24", "who_fppl_2022")
MEDICINES = ("clotrimazole", "fluconazole", "itraconazole", "ketoconazole", "voriconazole", "posaconazole",
             "isavuconazole")
KEY = ["list_id", "medicine"]


def _supported(row):
    return row["listed"] == "yes" and row["medicine"].lower() in str(row["quote"]).lower() and str(row["page"]).strip() != ""


def settle(r1, r2):
    """Merge reader 1 and reader 2. Agreement stands. On disagreement, a 'yes' whose quote names the medicine on a cited
    page wins; otherwise the entry is 'not found in the documents examined'."""
    m = r1.merge(r2, on=KEY, suffixes=("", "_2"), how="outer", validate="one_to_one")
    out = []
    for _, r in m.iterrows():
        a = {k: r[k] for k in ("listed", "section", "page", "quote")}
        b = {k: r[k + "_2"] for k in ("listed", "section", "page", "quote")}
        row = {"list_id": r["list_id"], "medicine": r["medicine"]}
        if a["listed"] == b["listed"]:
            row.update(a, settled_by="agree")
        else:
            win = next((x for x in (a, b) if _supported({**x, "medicine": r["medicine"]})), None)
            if win is not None:
                row.update(win, settled_by="rule: quote names the medicine on the cited page")
            else:
                row.update(listed="not found in the documents examined", section="", page="", quote="",
                           settled_by="rule: no supported entry")
        out.append(row)
    return pd.DataFrame(out)


FPPL_QUOTE = ("higher MICs to fluconazole compared with other azoles, including isavuconazole, itraconazole, posaconazole "
              "and voriconazole")


def apply_corrections(settled, corrections):
    """Author-check corrections applied after the two readers' settlement; each changed row is labelled."""
    out = settled.copy()
    for _, c in corrections.iterrows():
        idx = out.index[(out.list_id == c.list_id) & (out.medicine == c.medicine)]
        if len(idx) != 1:
            raise ValueError(f"correction does not match one row: {c.list_id} {c.medicine}")
        i = idx[0]
        out.at[i, c.field] = c.value
        if c.field == "listed" and c.list_id == "who_fppl_2022" and c.value == "yes":
            out.at[i, "section"] = "C. gattii profile"
            out.at[i, "page"] = "pdf 40 (printed 30)"
            out.at[i, "quote"] = FPPL_QUOTE
        out.at[i, "settled_by"] = "author correction 2026-12-19 (" + out.at[i, "settled_by"] + ")"
    return out
