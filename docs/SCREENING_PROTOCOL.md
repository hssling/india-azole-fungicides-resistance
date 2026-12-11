# Screening protocol (evidence map and per-active search)

Fixed before any search. Rules in code: `src/caz/review.py`.

1. Records from all queries are merged on PMID, DOI, or title and year (`caz.search.dedupe`).
2. Title and abstract screening by two independent passes of `claude-sonnet-5-5`, neither seeing the other's decisions.
   A record is kept for full text if either pass keeps it.
3. Full-text eligibility by the same two passes; disagreements are resolved by reading the full text again with both
   reasons shown, and the choice and its reason are recorded. The model is never asked to guess from a title when the
   full text cannot be obtained: such records are listed as "full text not obtained".
4. Evidence map: include Indian studies of azole susceptibility by CLSI or EUCAST on at least 10 isolates of a
   species; or any number where a resistance mechanism is characterised or the isolates are environmental. Exclude
   reviews, non-English reports and case reports without a characterised mechanism.
5. Per-active search: include any study testing whether exposure to the named azole selects resistance to a medical
   azole, or whether isolates show cross-resistance to both. Grade A, B, C or D as in the analysis plan.
6. The author checks a random 10 per cent of decisions (at least 50) and every included study's key figures.
