# Azole fungicides on Indian crops and the One Health governance of medical antifungals

Code, extracted data and derived outputs for a study by Siddalingaiah H S: which azole fungicides India registers and uses, which azole medicines are at stake, where environmental sampling could start, and a stage-by-stage governance-gap matrix from fungicide registration to antifungal-resistance surveillance, with the responsible body for each gap.

**Status:** release v2.3.0 holds the analyses of plan v0.2 (Q6 medicines at stake, Q7 State ranking, Q8 governance matrix) with the author check applied (DEV-7) and the changes from an independent pre-submission review (DEV-8): two post hoc checks (`src/10_posthoc.py`), the documented function of each named body (`data/governance_mandates.csv`), the sequence of gap codes per item (`data/governance_code_sequence.csv`), a test that every matrix quote is verbatim in its source (`tests/test_quotes.py`) and wording changes to items a2, d1 and d3. No v2.0.0 code, count or ranking changed. In v2.2.0, item a2 is coded from the Insecticides Act 1968 (DEV-10: not found -> partial) and the FSSAI compendium date is corrected (DEV-9). In v2.3.0, two post hoc, exploratory checks are added (DEV-11: the habitats of the published resistant isolates read against the register, and the gap codes of the benchmarked items), and the first of them is corrected to cover every site of each habitat (DEV-12). No registered analysis, count or ranking changed. Every departure from the plans is in `docs/DEVIATIONS.md`.

## Versions

- v0.1.0 - analysis plan v1.0, registered 11 Dec 2026 before the systematic searches: https://doi.org/10.5281/zenodo.25094581
- v1.0.0 - register tables, national use, surveillance audit, deviations log: https://doi.org/10.5281/zenodo.25100885
- v1.1.0 - plan v0.2 (One Health governance extension, DEV-6), registered 19 Dec 2026 before any new extraction: https://doi.org/10.5281/zenodo.25420830
- v2.0.0 - plan v0.2 results after the author check, doi 10.5281/zenodo.25425396
- v2.1.0 - pre-submission review changes, DEV-8, doi 10.5281/zenodo.25427601
- v2.2.0 - item a2 coded from the Insecticides Act 1968 (DEV-10) and FSSAI date (DEV-9), doi 10.5281/zenodo.25441146
- v2.3.0 - post hoc habitat and benchmark checks (DEV-11), habitat correction (DEV-12) (this release), doi 10.5281/zenodo.25808651
- All versions: https://doi.org/10.5281/zenodo.25094580

## Run

Python 3 with pandas, openpyxl, PyMuPDF (fitz), matplotlib, scipy and pytest. Raw documents are not redistributed: download each into `data_raw/` from the address in `data/source_register.csv` (file names and SHA-256 hashes there). The 2025 AMRSN and NARS-Net reports (source ids amrsn2025, narsnet2025; addresses and hashes in the study 23 archive, hssling/india-human-amr-networks-harmonisation, doi 10.5281/zenodo.25023445) are not redistributed there either: download them as `data_raw/amrsn2025.pdf` and `data_raw/narsnet2025.pdf` here, or into `<study 23 folder>/data_raw/sources/` and set `CAZ_STUDY23_DIR` to that folder. Tests that read raw files skip when they are absent. Study 23 site lists are copied into `data/study23/` with hashes.

```
PYTHONPATH=src python src/02_register_tables.py   # v1 register and use tables
PYTHONPATH=src python src/04_figures.py           # v1 figures
PYTHONPATH=src python src/06_medicines.py         # Q6 medicines at stake (two readers + author corrections)
PYTHONPATH=src python src/07_states.py            # Q7 State ranking (Land Use Statistics 2023-24, Table 10)
PYTHONPATH=src python src/08_governance.py        # Q8 matrix: every quote checked verbatim against its page
PYTHONPATH=src python src/09_policy_tables.py     # paper tables
PYTHONPATH=src python src/10_posthoc.py           # post hoc checks (DEV-8): use-data coverage, sensitivity
python -m pytest -q
```

`src/01_register_sources.py` (v1 register builder) is superseded: since v1.1.0 `data/source_register.csv` is maintained by hand with a `layer` column. `src/03_search.py` and `src/05_ta_batches.py` belong to the systematic search stopped under DEV-3.

## Checking record

- Second readers (AI models, blind): `data/medicines_reader2.csv`, `data/governance_reader2.csv`, `data/plan_update_2026-12-19.csv` (column reader2).
- Action review: `data/governance_review.md`.
- Author check: `docs/AUTHOR_HOLD_v2.md`, `docs/AUTHOR_REVIEW_2026-12-19.md`, `data/governance_author_check.csv`, `data/medicines_corrections.csv`.
- Plan adherence: `docs/PLAN_ADHERENCE_v02.md`.
- Pre-submission review (20 Dec 2026, prepared with OpenAI Codex and relayed by the author): `docs/AUTHOR_REVIEW_2026-12-20.md`; changes in DEV-8.

## Layout

| Folder | Content |
|---|---|
| `docs/` | Analysis plans, deviations log, adherence check, author check |
| `src/` | Analysis code (`src/caz/` package) |
| `data/` | Extractions, readers' coding, source register; `data/ocr/` OCR text of scanned State plans used for quote checks |
| `outputs/` | Aggregate results tables and figures |
| `tests/` | Checks of the data build and of the results |

## Licence

Code: MIT (`LICENSE`). Derived outputs and extractions: CC BY 4.0 (`LICENSE-DATA`). The OCR text in `data/ocr/` reproduces published government action plans (Madhya Pradesh 2019 and 2026-2030, Rajasthan 2024 pages without a text layer) solely so that quoted passages can be verified; the documents remain the property of their publishers.

## Citation

See `CITATION.cff`.
