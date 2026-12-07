# X146: Super Learner fit count and cost (pilot, n = 5,000)

Cell `X146-pilot-sl_cb_lgbm` (route `probes/scale_routes.py`, `learner: "sl_cb_lgbm"`): a
`SuperLearner(task="classification")` with CatBoost (L1 settings) and LightGBM (500 trees, 63
leaves, 4 threads) in both slots of the point ATE, binary outcome, n = 5,000, p = 100 (355 encoded
columns), cleverly-tmle `7fec4e78`, 4 cores. Cold fit only (the warm repeat was stopped: the
counts below are what the pilot was for).

| measure | value |
| --- | --- |
| wall, cold fit | 1,653 s |
| learner fits | 440: 2 slots x 10 outer folds x (10 inner folds + 1 refit) x 2 candidates |
| fit rows | 4,050 (inner) and 4,500 (outer refit) |
| CatBoost fit time | 484 s over 220 fits (2.2 s each) |
| LightGBM fit time | 1,165 s over 220 fits (5.3 s each) |
| library overhead (wall minus learner fit time) | about 4 s |
| prediction calls | 480, 220,000 rows |
| `planned_fits` before the fit | `PlannedFits(fits=20, candidate fits=440, exact)`: matches the counted fits (checked on the same composition at n = 600) |

Reading. The ensemble multiplies the learner's cost by 22 per slot (the default ten inner folds
plus the refit, for each candidate), on top of the ten outer folds. The library adds almost
nothing, and `planned_fits` states the full count before any learner runs. At R1 each fit sees 81,000 or 90,000 rows: from the runner's single-learner cells
(`R1-keep` for CatBoost, `R1-lgbm` for LightGBM, 20 fits each), the Super Learner's R1 wall is
about 11 x the sum of the two cells' learner time, an extrapolation, not a run. That is an
intrinsic cost of the user's choice of ensemble and folds (plan section 4: fewer folds or
candidates are user choices), so it is information for X138, not a finding.
