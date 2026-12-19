# Plan v0.2 adherence check

Checked 19 Dec 2026 against `docs/ANALYSIS_PLAN.md`, section "Extension: plan v0.2" (Q6, Q7, Q8 rules, Checking, Display items). Read-only audit: no pipeline script was re-run and no output was written. Verbatim quotes and the benchmark wording were re-checked in this audit against the PDFs and the EFSA XML (the EFSA text uses a non-breaking hyphen, so a1 and e1 match after that glyph is normalised). The 32 tests in `test_plan_v02.py`, `test_medicines.py`, `test_states.py`, `test_governance.py`, `test_lus.py` and `test_policy_tables.py` pass.

| rule (short paraphrase) | implemented by | status | note |
|---|---|---|---|
| Q6: seven azole medicines checked against NLEM 2022, WHO EML 24th and WHO FPPL 2022 | `src/caz/medicines.py` (LISTS, MEDICINES); `data/medicines_extract.csv`, `data/medicines_reader2.csv`; `src/06_medicines.py` | implemented | 21 list x medicine pairs in both readers; coverage tested in `tests/test_medicines.py` |
| Q6: "listed" only as a list entry, not an index or footnote | `data/medicines_extract.csv` (note column, reader judgement) | partly | not coded; the code only requires the medicine name in the quote |
| Q6: section, PDF page and verbatim quote recorded for each entry | `src/caz/medicines.py:settle`; `data/medicines_extract.csv` | partly | quote and page are carried through, but no code checks the quote against the PDF (unlike Q8) |
| Q6: disagreement between readers settled by quoted text | `src/caz/medicines.py:settle`, `_supported` | implemented | a "yes" with a quote naming the medicine on a cited page wins; otherwise "not found in the documents examined" |
| Q6/Checking: where both readings are supported, the narrower reading prevails | none | partly | `settle` treats only a "yes" with a quote as supported, so the narrower branch cannot arise; not coded for Q8 either (settlements are typed by hand) |
| Q7: crop area from Land Use Statistics 2023-24 Table 10, provisional, thousand ha | `src/caz/lus.py:parse_table10` (YEAR "2023-24(p)", PAGES); `src/07_states.py:main`; `outputs/t_lus_area_2023-24.csv` | implemented | |
| Q7: every registered crop matched through a written crosswalk; unmatched listed | `data/crop_area_crosswalk.csv`; `src/caz/states.py:unmatched_crops`; `src/07_states.py:main`; `outputs/t_crop_unmatched.csv` | implemented | |
| Q7: a group column used only where the crosswalk says so, and flagged | `data/crop_area_crosswalk.csv` (match = group); `src/07_states.py:main` (units, match column); `outputs/t_state_rho.json` | implemented | |
| Q7: weight = crop area x distinct azole actives registered on that crop (mixtures counted once) | `src/caz/states.py:crop_intensity`, `state_ranking` (w = kha x n_azoles); `src/07_states.py:main`; input `outputs/t_register_claims.csv` | implemented | tested in `tests/test_states.py:test_weighting` |
| Q7: group column area counted once, weighted by distinct azoles over all mapped crops | `src/07_states.py:main` (units grouped by lus_col, nunique azole) | implemented | |
| Q7: sensitivity ranking without group-matched crops | `src/07_states.py:main` (label "exact_only"); `outputs/t_state_ranking_exact_only.csv` | implemented | |
| Q7: rank on weighted area, largest = 1, ties take average rank | `src/caz/states.py:state_ranking` (rank, method="average") | implemented | |
| Q7: share of weighted area in crops with an azole food use lacking an MRL (non-food crops in denominator) | `src/caz/states.py:state_ranking` (share_no_mrl); `src/07_states.py:main` (unit_no_mrl from `data/study24/census_pairs.csv`) | implemented | a Table 10 group column counts as no-MRL as a whole if any mapped crop lacks an MRL; the plan does not address group columns |
| Q7: total chemical pesticide consumption 2024-25 shown beside rank, labelled "all pesticides" | `src/07_states.py:consumption_2024_25`; column `pesticide_t` in `outputs/t_state_ranking.csv` | partly | the value is present, but the output column name does not say "all pesticides" |
| Q7: AMRSN or NARS-Net site in the 2025 reports shown beside rank | `src/07_states.py:network_states`; column `network_site` in `outputs/t_state_ranking.csv` | implemented | |
| Q7: context columns shown beside rank, never combined into it | `src/caz/states.py:state_ranking` (rank uses weighted_area only); `tests/test_states.py:test_context_columns_do_not_change_rank` | implemented | |
| Q7: mirror check = Spearman rho (average ranks) vs Table 10 total area, States with weight > 0 | `src/caz/states.py:rank_agreement`; `src/07_states.py:main` (lus col 83); `outputs/t_state_rho.json` (rho_total_area 0.990) | implemented | |
| Q7: correlation with plain matched-crop area reported but not decisive | `src/07_states.py:main` (rho_matched_area); `outputs/t_state_rho.json` (0.997) | implemented | |
| Q7: if rho >= 0.9, the ranking figure moves to the supplement | `src/07_states.py:main` writes `outputs/STATE_RANKING_MIRRORS_AREA.txt` (exists) | partly | the decision flag is coded; placement in the paper is outside the repo |
| Q7: State names normalised (Orissa/Odisha, J&K) and UTs kept as listed | `src/caz/states.py:norm_state`, `ALIASES`; `src/07_states.py:main` (only "ALL INDIA" dropped) | implemented | outputs carry normalised names only; original spellings are not kept |
| Q7: area year (2023-24) and consumption year (2024-25) differ, and this is stated | `src/07_states.py:consumption_2024_25` (uses 2024-25); Fig. 3 caption does not state it | partly | the statement belongs in the paper text; not in the outputs or figure |
| Q7: a State missing from one source keeps its rank, blank column, listed; no imputation | `src/caz/states.py:state_ranking` (left merge, NaN); `outputs/t_state_rho.json` (states_without_consumption_row) | partly | done for a missing consumption row; a State present only in the consumption table drops out unlisted |
| Q8: stages (a) to (g) fixed | `src/caz/governance.py:STAGES`, `validate`; `tests/test_plan_v02.py:test_stages_gap_codes_and_horizons_are_fixed` | implemented | |
| Q8: items a1 to g1 fixed; no extra, missing or repeated items | `src/caz/governance.py:ITEMS`, `validate`; `src/08_governance.py:M` (17 items) | implemented | |
| Q8: India-now verbatim quote, source and page for each item | `src/08_governance.py:main` (quote checked against cited PDF page); `src/caz/governance.py:validate` (non-empty); `data/governance_matrix.csv` | partly | PDF index checked; printed page not checked; cells b1 to b3 and c1 checked by `check_cells` only |
| Q8: benchmark quoted from efsa_2025 or who_fppl_2022, else "no benchmark" | `src/caz/governance.py:validate` (source name only) | partly | benchmark wording is not verified in code; checked by hand in this audit (all present after hyphen normalisation) |
| Q8: gap codes fixed (present, partial, absent, not found in the documents examined); no "absent in practice" | `src/caz/governance.py:CODES`, `validate` | implemented | |
| Q8: a source not read in full is capped at "not found in the documents examined" | none | not implemented | no read-status field in the register or the matrix; applied by hand only |
| Q8: a "present" row carries no action | `src/caz/governance.py:validate` | implemented | |
| Q8: time horizons short or medium; no mandated body gives medium | `src/caz/governance.py:validate` (HORIZONS, NO_BODY rule) | implemented | |
| Q8: a body is named only with a mandate source; otherwise "no body identified in the documents examined" | `src/caz/governance.py:validate` (mandate_source must be a register id); `src/08_governance.py:REVIEW` | partly | the code does not check that the cited document gives the remit (for example, the rule was broken for DPPQS until the action review) |
| Q8: any proposed convening body marked "Author's proposal" | `src/08_governance.py:M` and `REVIEW` (text only) | partly | not checked by code |
| Q8: State plans (Kerala 2018, Madhya Pradesh 2019, Delhi 2020) read for fungi, antifungals and agricultural fungicides, with pages | `data/state_plans_audit.csv`; `src/09_policy_tables.py:table2` (panel B); items f3 to f5 in `src/08_governance.py:M` | implemented | |
| Q8: statements on State plans limited to plans read; other plans listed | `data/sources_not_obtained.csv` | implemented | the limit on wording is a drafting rule |
| Q8: national plans (2017-2021, 2025-2029) read the same way | `data/state_plans_audit.csv`; items f1 and f2 in `src/08_governance.py:M` | implemented | |
| Q8 g1: every azole antifungal on the WHO Model List (24th) is on NLEM 2022 | `src/08_governance.py:M` (g1, hand-written); consistent with `outputs/t_medicines.csv` | partly | the item is typed, not derived; the consistency was checked by hand |
| Checking: every Q6 entry and matrix cell quoted verbatim with PDF page index and printed page | `src/08_governance.py:main` (PDF index and quote); `src/08_governance.py:check_cells`; `data/medicines_extract.csv` | partly | medicine quotes are not checked against the PDF; printed page not checked |
| Checking: second reader blind to the first; disagreements settled by quoted text | `data/governance_reader2.csv` (settlement column); `src/caz/governance.py:unsettled` (tests only); `src/caz/medicines.py:settle` | partly | blindness cannot be verified from the repo; `unsettled` is not called by the pipeline (only tests); all 17 items have a settlement or agree |
| Checking: separate sonnet reviewer challenges action, body and horizon; each point applied or declined with a reason | `data/governance_review.md` (15 points); applied in `src/08_governance.py:REVIEW` | implemented | point 4 (c1 count) declined with a reason; point 14 partly applied |
| Checking: author checks the whole matrix once | no code; no record in `data/governance_review.md` or `docs/DEVIATIONS.md` | not implemented | no evidence in the repo either way |
| Display: Table 1, register and use per azole (v1 Tables 1 and 2) | `src/09_policy_tables.py:table1`; `outputs/table1_register_use.csv` | implemented | |
| Display: Table 2, surveillance and action-plan audit (v1 Table 3 plus national and State plans) | `src/09_policy_tables.py:table2`; `outputs/table2_surveillance_plans.csv` | implemented | |
| Display: Table 3, governance matrix (stage, gap, body, action, horizon; sources in the supplement) | `src/09_policy_tables.py:table3`; `outputs/table3_governance.csv` | partly | the table also carries source_id and mandate_source columns, which the plan puts in the supplement |
| Display: Figure 1, azole x crop register (v1 Fig. 2) | `src/04_figures.py:register_figure` (Fig2_register) | implemented | |
| Display: Figure 2, State ranking for sampling | `src/07_states.py:figure` (Fig3_states) | implemented | placement depends on the rho flag (see above) |
| Display: full v1 use figure, full tables, crosswalk and full matrix with quotes go to the supplement | none in this repo | not implemented | no supplement build in `src/`; the matrix with quotes exists only as `data/governance_matrix.csv` |
| Display: at most five display items in the paper | plan text only | implemented | the five listed items are the only ones with build outputs for the paper |

## Gaps

- Q6: "listed" as a list entry, not index or footnote (reader judgement only).
- Q6: medicine quotes, PDF page and section are not checked against the source documents in code.
- Q6 and Q8: the "narrower reading prevails" settlement rule is not coded; settlements are typed by hand.
- Q7: consumption column is not labelled "all pesticides" in the outputs.
- Q7: the rho >= 0.9 rule sets a flag only; figure placement is manual.
- Q7: the area-year versus consumption-year statement is not in the outputs or Figure 3.
- Q7: a State present only in the consumption table drops out of the ranking unlisted.
- Q8: printed page numbers and benchmark wording are not verified in code (benchmark checked by hand here).
- Q8: a source not read in full is not capped at "not found in the documents examined" (no code, no record).
- Q8: the mandate source is checked for existence only, not for giving the remit.
- Q8: "Author's proposal" marking is text only, not checked.
- Q8 g1: the WHO-to-NLEM item is typed, not derived from `outputs/t_medicines.csv`.
- Checking: second-reader blindness is not verifiable; `unsettled` is not run by the pipeline.
- Checking: the author's whole-matrix check has no record in the repo.
- Display: Table 3 carries source columns the plan puts in the supplement.
- Display: the supplement (full v1 use figure, full tables, crosswalk, full matrix with quotes) is not built in this repo.

## Response to the gaps (19 Dec 2026)

Closed in code:
- g1 is now derived: `caz.governance.eml_not_on_nlem` reads `outputs/t_medicines.csv`; `src/08_governance.py` fails if the g1 text does not name every WHO-listed azole missing from NLEM (test `test_g1_matches_medicines_output`).
- The settlement check runs in the pipeline: `src/08_governance.py` fails if any reader-2 disagreement lacks a settlement note (`caz.governance.unsettled`).
- State names in the consumption table: 'Andaman and Nicobar' was not normalised, so the Union Territory was wrongly listed as having no consumption row. Fixed in `caz.states.ALIASES` (test `test_andaman_short_name_normalised`); its consumption cell is 'NR' in the source and stays blank. No ranking value changed.

Kept as reader or author judgement, by design of the plan (recorded, not coded): what counts as a list entry; quote, page and section checks for Q6 (both readers quoted each entry; Q8 quotes are machine-checked against the page text in `src/08_governance.py`); the narrower-reading settlement (each settlement is written in `data/governance_reader2.csv`); whether a mandate source gives the remit and the 'Author's proposal' marking (checked by the action reviewer, `data/governance_review.md`, and by the author); the cap for sources not read in full (every Q8 source was read in full, with OCR for image-only pages; recorded in `data/state_plans_audit.csv` and the ledger); figure placement under the rho rule (`outputs/STATE_RANKING_MIRRORS_AREA.txt` records the flag; the paper places the figure in the supplement); blindness of reader 2 (stated in its brief).

Handled in the manuscript package (`manuscripts/29_crop_azoles_OHB`): the 'all pesticides' label of the consumption column and the area-year versus consumption-year statement (supplementary table and methods); Table 3 shows stage, gap, body, action and horizon only, with sources in Supplementary Table S2; the supplement carries the full matrix with quotes, the crosswalk, the use figure and the full tables.

Author check: recorded in `docs/AUTHOR_HOLD_v2.md` (Task 8).
