# Screening protocol (evidence map and per-active search)

Fixed before any search. Rules in code: `src/caz/review.py`.

1. Records from all queries are merged on PMID, DOI, or title and year (`caz.search.dedupe`).
2. Title and abstract screening by two independent passes, `claude-sonnet-5-5` then `claude-haiku-5-5` (DEV-2), neither seeing the other's decisions.
   A record is kept for full text if either pass keeps it.
3. Full-text eligibility by the same two passes; disagreements are resolved by reading the full text again with both
   reasons shown, and the choice and its reason are recorded. The model is never asked to guess from a title when the
   full text cannot be obtained: such records are listed as "full text not obtained".
4. Evidence map: include Indian studies of azole susceptibility by CLSI or EUCAST on at least 10 isolates of a
   species in the study. A characterised resistance mechanism removes the floor and the method requirement; a
   non-patient source removes the floor. Exclude reviews, conference abstracts, non-English reports and case reports
   without a characterised mechanism. Preprints are included and marked. The same isolates published twice are counted
   once, from the fullest report. Multi-country studies count only where Indian results can be separated.
5. Per-active and class searches: any year and country; English; primary studies, including preprints; reviews,
   conference abstracts, computer-only studies and plant pathogens excluded. Include a study that tests a named
   registered azole on its own for selection of, or cross-resistance with, a medical azole, whether the result is
   positive or negative. A study found only through the class search must name the azole in its text. "Shown" and the
   grades A to D are defined in the analysis plan.
6. The author checks a random 10 per cent of decisions (at least 50, seed 20261211, `caz.review.audit_sample`) and every
   included study's key figures. Above 5 per cent wrong, the cause is corrected and that stage is screened again.
