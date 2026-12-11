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

Hashes and addresses are in `data/source_register.csv`.

- Registrations: study 24 census v1.0.2 (doi 10.5281/zenodo.25091533), register date 30 September 2026.
- Use and imports: DPPQS pesticide-wise tables, 2021-22 to 2025-26.
- Surveillance: ICMR AMRSN annual reports 2017-2025 and NCDC NARS-Net annual reports 2017-2025.
- Benchmarks: FRAC Code List 2026; WHO fungal priority pathogens list 2022; the European Union agencies' report on
  non-medical azole use (EFSA J 2025); National List of Essential Medicines 2022.

## Rules

**Azole.** A triazole or imidazole fungicide in FRAC group 3, including triazolinthiones. Tricyclazole, etoxazole and
carfentrazole are not azoles for this study. Paclobutrazol, a triazole growth regulator, is reported separately.
Spellings are matched through `data/azole_aliases.csv`. A product naming two azoles counts once for each.

**Route of use.** From the printed crop text first, then the formulation code: post-harvest; seed treatment (including
sett and seedling treatment; codes FS, DS, WS); soil (including drench; code GR); otherwise foliar spray.

**Registrations.** All crops are counted. Residue-limit status applies to food uses only.

**Use.** The published figure for rows naming an azole (mixtures at full product weight), with active ingredient where
the strength is printed. A blank or "NR" cell is not reported, not zero. Imports are shown separately and not added to
use. 2025-26 is provisional; change is reported from 2021-22 to 2024-25 for each active. No trend is claimed for the
total.

**Cross-resistance grade** for each registered azole, from a worldwide search per active (`data/search/per_active.yaml`)
and the European report; the highest grade applies:

- **A** selection of, or cross-resistance to, a medical azole shown in *A. fumigatus*;
- **B** shown only in other human-pathogenic fungi;
- **C** tested and not shown;
- **D** no study found.

**Evidence map.** Search strings in `data/search/evidence_map.yaml`, PubMed and Europe PMC, all years to the date of the
run. Include Indian studies of azole susceptibility by CLSI or EUCAST on at least 10 isolates of a species; or any
number where a resistance mechanism is characterised or the isolates are environmental. Exclude reviews, non-English
reports and case reports without a characterised mechanism. Mucorales are not searched. Reported to PRISMA 2020.
Quality by the JBI prevalence checklist. Proportions are reported study by study with denominators; they are not pooled,
because methods, breakpoints and sampling differ.

**Screening and extraction.** Two independent passes of `claude-sonnet-5-5`, as in `SCREENING_PROTOCOL.md` and
`EXTRACTION_FORM.md`; the author checks a random sample and the key figures of every included study.

**Surveillance audit.** For each network and year: fungi tested, sample sources, azoles tested, molecular testing, and
any environmental, food or animal sampling. "Not reported" is recorded as such.

## Display items

- Table 1: register of farm azoles (class, products, crops, routes, food uses without a residue limit, 2024-25 use,
  grade).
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

The registration rules above were written after these counts. The systematic searches in `data/search/` had not been
run.
