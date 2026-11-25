# Claim ledger: model-based-over-time

Main-path words: 2,623 before, 2,573 after (budget 2,600). No cell moved; no code cell changed.

| cell | claim (short) | fate |
| --- | --- | --- |
| data-reading | column list: `lives_alone` (1 or 0), `discharge_risk` (0 to 1, higher worse), then offers, flags and score in time order | reworded ("columns in time order; `discharge_risk` runs from 0 to 1, higher is worse"; the remaining columns are named in `plan`) |
| data-reading | 0.624 vs 0.132 discharge offers; meaning of `ey_regimen[always]` and `ate_regimen` | kept |
| protocol-reading | the rationale gives the reason to believe three of the next section's conditions, and overlap is probed from the data | reworded ("argues for the three conditions of the next section that need judgment"); the overlap half repeats `identify-reading` "'Check overlap' probes the fourth" |
| identify-reading | the four conditions in plain words | kept ("In plain words" removed) |
| gformula-reading | the p-values test a mean score of zero, which nobody asks, so ignore them | reworded ("test a mean score of zero; ignore them") |
| compare-reading | LTMLE needs `q_bounds` because it works on a 0-to-1 scale and, fitted in folds, cannot take the scale from the observed scores | reworded (kept the 0-to-1 reason; dropped the fold clause, an implementation detail the reader does not need) |
