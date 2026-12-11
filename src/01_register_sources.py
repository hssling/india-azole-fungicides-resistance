"""Write data/source_register.csv and data/study24/MANIFEST.csv from the files on disk.

Run: python src/01_register_sources.py. Raw documents stay in data_raw/ (git-ignored); the ICMR and NCDC reports are
read from the study 23 archive beside this repository, with the address and hash recorded there.
"""
import csv
from pathlib import Path

from caz.sources import sha256_file

ROOT = Path(__file__).resolve().parents[1]
STUDY23 = ROOT.parent / "india-human-amr-networks-harmonisation"
FIELDS = ["source_id", "title", "url", "file", "sha256", "accessed", "note"]
TODAY = "2026-12-11"
PPQS = "https://ppqs.gov.in/sites/default/files/"
DOCUMENTS = [
    ("dppqs_use", "DPPQS pesticide-wise consumption of indigenous pesticides, 2021-22 to 2025-26",
     PPQS + "10_pesticide-wise_consumption_of_indigenuous_pesticides_0.xlsx",
     "data_raw/dppqs_pesticidewise_consumption_2021-26.xlsx", "2025-26 provisional"),
    ("dppqs_import", "DPPQS pesticide-wise import of pesticides, 2021-22 to 2025-26",
     PPQS + "7_Pesticidewise%20_Import_%20of_%20Pesticides%20_7.xlsx", "data_raw/dppqs_import_2021-26.xlsx", ""),
    ("dppqs_state", "DPPQS State-wise consumption of chemical pesticides, 2021-22 to 2025-26",
     PPQS + "03_state-wise_consumption_of_chemical_pesticides_0.xlsx",
     "data_raw/dppqs_statewise_consumption_2021-26.xlsx", "totals of all pesticides only"),
    ("frac_2026", "FRAC Code List 2026", "https://www.frac.info/media/s1zfrjqa/frac-code-list-2026.pdf",
     "data_raw/frac_code_list_2026.pdf", "copyright FRAC; not redistributed"),
    ("who_fppl_2022", "WHO fungal priority pathogens list, 2022",
     "https://iris.who.int/server/api/core/bitstreams/69af4379-4f27-4ac4-8973-74d7b52af7bd/content",
     "data_raw/who_fppl_2022.pdf", ""),
    ("efsa_2025", "Impact of the use of azole fungicides, other than as human medicines, on the development of "
     "azole-resistant Aspergillus spp. (EFSA J 2025, doi 10.2903/j.efsa.2025.9200)",
     "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11780318/fullTextXML", "data_raw/efsa_2025_azoles.xml",
     "open access full text"),
    ("nlem_2022", "National List of Essential Medicines 2022",
     "https://www.cdsco.gov.in/opencms/resources/UploadCDSCOWeb/2018/UploadPublic_NoticesFiles/reportnlem2022.pdf",
     "data_raw/nlem_2022.pdf", ""),
]


def main():
    rows = []
    for source_id, title, url, file, note in DOCUMENTS:
        rows.append(dict(zip(FIELDS, [source_id, title, url, file, sha256_file(ROOT / file), TODAY, note])))
    for r in csv.DictReader(open(STUDY23 / "data" / "source_register.csv", encoding="utf-8")):
        if r["source_id"].startswith(("amrsn20", "narsnet20")):
            rel = "../" + STUDY23.name + "/" + r["local_file"]
            if sha256_file(STUDY23 / r["local_file"]) != sha256_file(ROOT / rel):
                raise SystemExit("cannot read " + rel)
            rows.append(dict(zip(FIELDS, [r["source_id"], r["title"], r["url"], rel, sha256_file(ROOT / rel),
                                          r["access_date"], "study 23 archive"])))
    with open(ROOT / "data" / "source_register.csv", "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    with open(ROOT / "data" / "study24" / "MANIFEST.csv", "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["file", "sha256"])
        for name in ("label_claims_raw.csv", "census_pairs.csv", "crop_map.csv"):
            writer.writerow([name, sha256_file(ROOT / "data" / "study24" / name)])
    print(len(rows), "sources")


if __name__ == "__main__":
    main()
