# Deviations from the analysis plan

| id | date | change | results seen (yes/no) | reason |
|---|---|---|---|---|
| DEV-1 | 2026-12-11 | Before title and abstract screening, a rule sets aside records whose title and abstract do not contain both an antifungal word (azole, antifungal, fungicide, an azole name, TR34, TR46, cyp51 or ERG11) and a testing word (resistant or resistance, susceptible or susceptibility, MIC, minimum inhibitory, sensitivity, mutation). Records without an abstract are kept. Rule in code: `caz.screen.has_drug_and_testing_words`. Check, fixed in advance: a random 100 set-aside evidence records (seed 20261211) are screened unmarked among the others; if either pass keeps more than 2 of them, all set-aside records are screened. | yes (search counts and the number the rule keeps; no record had been screened) | The searches returned 5,632 records; the author chose to reduce screening. A record lacking both kinds of word is unlikely to report azole susceptibility. |
