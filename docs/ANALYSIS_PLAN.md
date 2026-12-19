# Analysis plan: farm azole fungicides in India and azole-resistant fungi (v1.0)

Author: Siddalingaiah H S (ORCID 0000-0002-4771-8285). Fixed 11 December 2026, before the systematic searches are run
and before the register tables are computed. Later changes are logged in `DEVIATIONS.md` with date and reason.

## Questions

1. Which azole fungicides are registered in India, on which crops, through how many products, by which route of use,
   and which of those food uses lack a residue limit?
2. How much of each was used nationally from 2021-22 to 2025-26?
3. Which registered farm azoles have published evidence of selecting, or of cross-resistance with, medical azoles?
4. What does Indian evidence show about azole resistance in *Aspergillus*, *Candida*, dermatophytes, *Fusarium* and
   *Cryptococcus*, by source and mechanism, and has any Indian study tested farm azoles?
5. What do India's surveillance networks test for, and what do they not test?

The study is descriptive. It estimates no effect of farm use on human infection.

## Inputs

Addresses and SHA-256 hashes are in `data/source_register.csv` (study 24 files: `data/study24/MANIFEST.csv`).

- Registrations: study 24 census v1.0.2 (doi 10.5281/zenodo.25091533), register date 30 September 2026.
- Use: DPPQS pesticide-wise consumption table, 2021-22 to 2025-26. The import table is not used: it lists azoles only
  as abbreviations grouped with other pesticides, so azole imports cannot be separated.
- Surveillance: ICMR AMRSN annual reports 2017-2025 and NCDC NARS-Net annual reports 2017-2025.
- Benchmarks: FRAC Code List 2026; WHO fungal priority pathogens list 2022; the European Union agencies' report on
  non-medical azole use (EFSA J 2025); National List of Essential Medicines 2022.

## Rules

**Azole.** A triazole or imidazole fungicide in FRAC group 3, including triazolinthiones. Tricyclazole, etoxazole and
carfentrazole are not azoles for this study. Paclobutrazol, a triazole growth regulator, is reported separately.
Spellings are matched through `data/azole_aliases.csv`. A product naming two azoles counts once for each.

**Route of use.** From the printed crop text first (post-harvest; seed, sett or seedling treatment; soil or drench),
then the label note ("seed dresser", "seed treatment"), then the formulation code (FS, DS, WS, ES, LS, SS: seed; GR:
soil); otherwise foliar spray.

**Registrations.** All crops are counted, by study 24's crop key (a printed name covering several crops counts for
each). A product is its printed name ignoring spacing and punctuation. Residue-limit status applies to food uses only.

**Use.** The published figure of every row naming an azole (mixtures at full product weight; rows for the same name are
added). No active-ingredient tonnage is estimated, because no row prints a strength. A blank or "NR" cell is not
reported, not zero. 2025-26 is provisional. Change is measured for each active from 2021-22 to 2024-25, as the
difference and the ratio, using only the table rows reported in both years; the number of rows left out is shown, and an
active with no such row has no change figure. No trend is claimed for the total.

**Cross-resistance grade** for each registered azole, from a worldwide search per active, one further search for
studies that name only the class (`data/search/per_active.yaml`) and the European report. "Shown" means, for the named
active tested on its own, either (i) a rise of at least two doubling dilutions in the minimum inhibitory concentration
(MIC) of a medical azole after exposure to the active, or (ii) isolates with reduced susceptibility to both the active
and a medical azole, judged by a published cut-off or an MIC at least two doubling dilutions above susceptible
reference strains in the same study. Docking or computer studies, field association without testing of isolates,
mixtures and group-level statements about azoles do not count; the European report contributes only the primary results
it cites for a named active. Only human-pathogenic fungi count (*Aspergillus*, *Candida* and related yeasts,
*Cryptococcus*, *Trichosporon*, dermatophytes, and the *Fusarium solani* and *F. oxysporum* complexes); plant pathogens
do not. The highest grade applies:

- **A** shown in *A. fumigatus*;
- **B** shown only in other human-pathogenic fungi;
- **C** tested in a human-pathogenic fungus and not shown;
- **D** no study found.

**Evidence map.** Search strings in `data/search/evidence_map.yaml`, PubMed and Europe PMC (including preprints), all
years to the date of the run, every result retrieved and the count checked. Include Indian studies of azole
susceptibility by CLSI or EUCAST on at least 10 isolates of a species in that study. A characterised resistance
mechanism removes both the isolate floor and the method requirement; isolates from a non-patient source (soil, air,
water, plant, food, animal) remove the floor. Exclude reviews, non-English reports and case reports without a
characterised mechanism. Conference abstracts are excluded; preprints are included and marked. The same isolates
published twice are counted once, from the fullest report. Multi-country studies are included only where the Indian
results can be separated. Mucorales are not searched. Reported to PRISMA 2020. Quality by the JBI prevalence checklist.
Proportions are reported study by study with denominators and are not pooled, because methods, breakpoints and sampling
differ.

**Screening and extraction.** Two independent passes of `claude-sonnet-5-5`, as in `SCREENING_PROTOCOL.md` and
`EXTRACTION_FORM.md`. At title and abstract a record is kept if either pass keeps it. The author checks a random tenth
of decisions (at least 50; seed 20261211) and the key figures of every included study. If more than 5 per cent of the
sampled decisions are wrong, the cause is corrected, all records at that stage are screened again, and the change is
logged.

**Surveillance audit.** For each network and year: fungi tested, sample sources, azoles tested, molecular testing, and
any environmental, food or animal sampling. What a report does not mention is recorded as "not reported", not as "not
tested".

## Display items

- Table 1: register of farm azoles (class, products, crops, routes, food uses without a residue limit, 2024-25 use,
  grade). Paclobutrazol is shown beneath, outside the counts.
- Fig. 1: national use by active, 2021-22 to 2025-26, last year marked provisional.
- Table 2: Indian resistance evidence by organism and source.
- Fig. 2: evidence map of studies by organism, source and State, with mechanisms.
- Table 3: what the surveillance networks test and do not test.
- Supplement: search strings, PRISMA flow, extraction and appraisal sheets, full claim list.

## What had been seen before registration

A feasibility check and a literature check were done first, on 11 December 2026. The following had been seen.

- Register: 18 azole fungicides in 133 registered pesticide-crop food pairs on 30 crops, 72 pairs without a residue
  limit; 354 label rows naming an azole or paclobutrazol; the formulation codes printed in them.
- Use: totals of consumption rows naming an azole of 704, 370, 390, 464 and 502 t from 2021-22 to 2025-26;
  hexaconazole, propiconazole and tebuconazole are the largest. Of the import table, only its headings.
- Literature: exploratory searches of PubMed, Europe PMC and the web, and the abstracts listed in the study's
  literature note, including Indian soil isolates with TR34/L98H and a 2026 multicentre study of patient isolates.
- Surveillance: the surveillance reports were searched for fungal terms, so some results (voriconazole susceptibility
  of *A. fumigatus*, fluconazole resistance of *C. tropicalis*, no mention of fungicides) are known.

- Pre-registration review: an independent review of this plan and code read the pesticide names in the import table,
  the pesticide names and pattern of blank cells in the consumption table, and recomputed the totals above only to
  confirm them. Rules were changed after that review: the import table was dropped, and the change measure, route,
  search and grading rules were made precise. A printed page was checked for one label entry.

The registration rules above were written after these counts. The systematic searches in `data/search/` had not been
run.

## Extension: plan v0.2 (fixed 19 December 2026, before any new extraction)

Why: the v1 paper was desk-rejected by Medical Mycology on 19 Dec 2026 as descriptive, with no new insight. The author
chose One Health Bulletin and asked for a One Health policy analysis (design approved 19 Dec 2026). v1 results (Q1, Q2,
Q5) are kept unchanged; v1 Q3 and Q4 remain dropped (DEV-3). The extension adds three questions. It is descriptive and
makes no causal claim. Logged as DEV-6.

Working question: where along India's chain from fungicide registration to antifungal-resistance surveillance are the
gaps that would let resistance arising on farms go unnoticed, which body is responsible for each, and where should action
start?

### New questions

- **Q6 Medicines at stake.** For each of clotrimazole, fluconazole, itraconazole, ketoconazole, voriconazole, posaconazole
  and isavuconazole: is it listed in India's National List of Essential Medicines 2022, in the WHO Model List of Essential
  Medicines (24th list, 2025), and named in the WHO fungal priority pathogens list 2022? Listed = the medicine name appears
  as a list entry (not only in an index or a footnote); section and page recorded with a verbatim quote.
- **Q7 Where to start.** A State ranking for sentinel environmental sampling (where to start looking, not exposure, risk
  or blame).
- **Q8 Governance gaps.** A matrix along the chain, stage by stage.

### Q7 rules

- Crop area: Land Use Statistics at a Glance 2023-24, Table 10 (State-wise area under crops), year 2023-24 (provisional),
  thousand hectares. Every crop in the v1 register (food and non-food) is matched to a Table 10 crop column through a
  written crosswalk (`data/crop_area_crosswalk.csv`); crops without a column are listed in `outputs/t_crop_unmatched.csv`.
  Where Table 10 gives only a group total covering a registered crop (for example a fruit or vegetable total), the group
  column is used only if the crosswalk says so, and this is flagged.
- Weight: each crop's area is multiplied by the **number of azole actives registered on that crop**: distinct azole
  active ingredients with at least one registered claim on that crop key in v1 `t_register_claims.csv`, each counted once
  per crop whether it appears alone or in mixtures. A State's weighted area is the sum over matched crops. States are
  ranked on weighted area (largest = rank 1; ties take the average rank).
- Group columns: where the crosswalk maps a registered crop only to a Table 10 group column, the group's area is used
  once for that group, weighted by the distinct azoles registered on any crop mapped to it; the ranking is also reported
  without group-matched crops (sensitivity).
- Shown beside the rank, not combined into it: share of the weighted area in crops that have at least one azole food use
  without an MRL (v1 census crop-azole pairs; non-food crops count in the denominator only); total chemical pesticide consumption 2024-25 (DPPQS State-wise table; all pesticides, labelled so); and
  whether the State has at least one AMRSN or NARS-Net site in the 2025 network reports.
- Mirror check: Spearman rank correlation (average ranks for ties) between the weighted ranking and the State's total
  area under crops (Table 10 total), over States with weighted area above zero. If **rho >= 0.9**, the paper says the
  ranking largely follows cropped area and the ranking figure moves to the supplement. The correlation with the plain
  area of the matched crops is reported as well but does not decide the figure.
- State names are normalised (for example Orissa/Odisha, Jammu & Kashmir/Jammu and Kashmir); States and Union
  Territories are kept as each source lists them. The area year (2023-24) and the consumption year (2024-25) differ; this
  is stated. A State missing from one source keeps its rank with that column blank and is listed; nothing is imputed.

### Q8 rules

Stages (fixed): (a) registration data requirements; (b) use reporting; (c) residue limits; (d) human surveillance;
(e) environmental and agricultural AMR surveillance; (f) national and State action plans on AMR;
(g) protection of medically important antifungals.

Items (fixed; more only by a logged deviation):
a1 registration data requirements include an assessment of resistance or cross-resistance relevant to medical
antifungals; a2 a review of a registered fungicide can be triggered on antifungal-resistance grounds;
b1 consumption reported by active ingredient; b2 consumption by State for each active; b3 mixtures reported
consistently across years; c1 an MRL for each registered azole food use (v1 result);
d1 AMRSN azole susceptibility testing of *Aspergillus*; d2 NARS-Net fungal coverage; d3 target-gene testing of
*A. fumigatus* reported; e1 national surveillance for resistant fungi in farm soil, crops or food; e2 a national
agricultural or animal AMR network that covers fungi; f1 NAP-AMR 2017-2021 and f2 NAP-AMR 2025-2029 each address fungi,
antifungal medicines and agricultural fungicides; f3 Kerala, f4 Madhya Pradesh and f5 Delhi plans, likewise;
g1 every azole antifungal on the WHO Model List (24th) is also on NLEM 2022.

For each item: India now (verbatim quote, source, page); benchmark (quoted from one of two fixed documents: the
European Union agencies' joint 2025 report on non-medical azole use, `efsa_2025` in the source register, or the WHO
fungal priority pathogens list 2022, `who_fppl_2022`; where neither has an applicable recommendation the benchmark reads
"no benchmark" and the gap code rests on the Indian document alone); gap code; responsible body, named only with a
**mandate source** (a cited document giving the body that remit); action; time horizon. If no cited document gives any
body the remit, the body cell reads "no body identified in the documents examined", the horizon is `medium`, and any
proposed convening body is marked as the author's proposal, not a finding.

Gap codes (fixed): `present`, `partial`, `absent`, `not found in the documents examined`. `present` = addressed in full for the
item; `partial` = addressed for some but not all of its scope (crops, azoles, pathogens, States or years) or named
without any operational provision; `absent` = the document's defined list or scope was read in full and the element is
not in it; otherwise `not found in the documents examined`. A source that could not be read in full is capped at
`not found in the documents examined`. Nothing is coded "absent in practice". Time horizons (fixed): `short`
(within an existing mandate) and `medium` (needs a rule or budget change). `present` items carry no action.

State action plans: Kerala 2018, Madhya Pradesh 2019 and Delhi 2020, found on 19 Dec 2026 by searching the NCDC AMR
pages, the WHO India AMR technical-documents page and the web ("State action plan" antimicrobial resistance, by State);
other State plans were not obtained and are listed. Statements about State plans are limited to the plans read; absence
from this audit is not absence of State policy. For each: mentions of fungi, of antifungal medicines, and of agricultural fungicides (yes/no, pages).
The two national plans (2017-2021 and 2025-2029) are read the same way.

### Checking

Every Q6 entry and every matrix cell is quoted **verbatim** with its page, recorded as the PDF page index with the
printed page number beside it where one is printed. A **second reader** (claude-sonnet-5-5, blind to
the first entry, given only the documents and the column definitions) checks each Q6 entry and each India-now cell, quote,
page and gap code; disagreements are settled by the quoted text; where both readings are supported, the narrower reading (the lower gap
code, or "not listed") prevails; each settlement is recorded. Both readers are the same model family, so their agreement
measures consistency, not correctness; the author check is the independent check. The action reviewer necessarily
sees the gap codes. A separate
claude-sonnet-5-5 reviewer challenges every action, body and horizon cell for feasibility and traceability; each point is
applied or declined with a reason. The author then checks the whole matrix, including action wording, once.

### Display items (v0.2; at most five in the paper)

- Table 1: register and use per azole (v1 Tables 1 and 2 merged).
- Table 2: surveillance and action-plan audit (v1 Table 3 plus the national and State plans).
- Table 3: governance matrix (stage, gap, responsible body, action, horizon; sources in the supplement).
- Figure 1: azole x crop register (v1 Fig. 2).
- Figure 2: State ranking for sampling (to the supplement if rho >= 0.9).
- The v1 national use figure, the full v1 tables, the crosswalk and the full matrix with quotes go to the supplement.

### What had been seen before registration (v0.2)

- All v1 results (register, use, surveillance audit) and the desk rejection by Medical Mycology.
- NLEM 2022, by text search only: clotrimazole, fluconazole and ketoconazole found; voriconazole and itraconazole not found.
  Not yet read section by section.
- WHO Model List, 24th list (2025), by text search while checking the download: clotrimazole, fluconazole, itraconazole and
  voriconazole appear in the list text and index.
- CIB&RC data requirement document (Annexure 10.58.1, 440th RC meeting): title page, and a text search for "resistan" and
  "cross" that returned no data requirement about resistance in medical fungi (not yet read in full).
- Title pages of NAP-AMR 2017-2021 and NAP-AMR 2025-2029 (Version 2.0), the NAP-AMR 2.0 consultation report, KARSAP
  (Kerala 2018), Delhi SAP-CARD (2020) and the Madhya Pradesh plan (2019, file only).
- Land Use Statistics 2023-24 Table 10: its layout and the rows for the first three States on its first page.
- A web search summary stating that the ICAR fisheries and animal network reports bacteria only (secondary; the network's
  own documents were not obtained).
- Only this one CIB&RC guideline document was seen; no other registration or post-registration guideline was opened.
  Of NAP-AMR 2025-2029, only the title page was seen.
- The AMRSN and NARS-Net reports were read in full for v1 (surveillance audit); their site lists have not been tabulated.
- Expected findings, written in the approved design before extraction: NLEM 2022 may lack voriconazole and itraconazole;
  registration data requirements may not ask for an assessment relevant to medical antifungals; no national surveillance
  of resistant fungi outside hospitals. The v1 paper's three recommendations (environmental sampling, consumption by
  active ingredient and State, a cross-resistance assessment at registration) had been written and seen.

### Changed before registration (v0.2)

An independent review (claude-sonnet-5-5, 19 Dec 2026) of this extension led to: a fixed Q8 item list; named benchmark
documents and a "no benchmark" rule; definitions of `partial` and `absent` and a cap for sources not read in full; exact
weighting, tie, group-column and comparator rules for Q7 (comparator changed to the State's total area under crops, as in
the design); page recording and a settlement rule for reader disagreements; limits on statements about State plans; a rule
for items with no documented mandate; and fuller disclosure of what had been seen, including the expected findings.
