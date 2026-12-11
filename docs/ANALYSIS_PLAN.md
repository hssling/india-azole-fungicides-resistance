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
