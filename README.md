# Azole fungicides registered and used on Indian crops, and what fungal surveillance does not test: a national register analysis

Code and derived outputs for a study by Siddalingaiah H S.

**Status:** release v1.0.0 holds the register tables, the national use figures, the surveillance audit and the deviations log. It follows Analysis Plan v1.0, registered as v0.1.0 before the systematic searches. The registered systematic search of Indian resistance studies was stopped before completion and no result from it is reported; this and every other departure is in `docs/DEVIATIONS.md`. Source documents are recorded in `data/source_register.csv`; none is redistributed.

Analysis plan v1.0, registered 11 December 2026 before the systematic searches: https://doi.org/10.5281/zenodo.25094581 (v0.1.0). Release v1.0.0 (tables, surveillance audit, deviations log): https://doi.org/10.5281/zenodo.25100885. Plan v0.2 (One Health policy extension, DEV-6), registered 19 December 2026 before any new extraction: release v1.1.0, https://doi.org/10.5281/zenodo.25420830. All versions: https://doi.org/10.5281/zenodo.25094580.

## Data

CIB&RC lists of registered pesticide uses (study 24 census, Zenodo 10.5281/zenodo.25091533), DPPQS pesticide-wise consumption and import tables, ICMR and NCDC antimicrobial resistance reports, and published studies of antifungal resistance (published documents). Unit-level survey files are not redistributed; obtain them from the original provider.
Only code and aggregate outputs are kept here.

## Layout

| Folder | Content |
|---|---|
| `docs/` | Analysis plan and data notes |
| `src/` | Analysis code |
| `outputs/` | Aggregate results tables (no unit-level data) |
| `tests/` | Checks of the data build and of the results |

## Licence

Code: MIT (`LICENSE`). Derived aggregate outputs: CC BY 4.0 (`LICENSE-DATA`).

## Citation

See `CITATION.cff`. The DOI is added at the first release.
