# X399: review of the finished change

2027-01-02. Library `codex/x399` at 77aa2aa2 against ea8a2941 (X424's head), build report at ae46f1be.

**Verdict: clear. 0 blockers, 0 majors, 0 minors. The study may start on 77aa2aa2.**

## What I checked

- **Limits against my own calculation.** 120 fits in three laws (`extrap`, `ref_p2` with 5 folds, and 500 people with three continuous covariates and poor overlap), shifts -1 and +2, PAR and PAF: 480 pairs of limits agree to 5e-14.
- **The study's own cells**, separate draws of the smoke stream:

  | cell | fits | PAR all | PAR restored | PAF all | PAF restored | should |
  | --- | ---: | ---: | ---: | ---: | ---: | --- |
  | `ordinary` | 200 | 194 | none | 194 | none | pass |
  | `few` | 400 | 388 | 91 of 91 | 390 | 91 of 91 | pass |
  | `ref_p2` | 400 | 400 | 79 of 79 | 400 | 79 of 79 | pass |
  | `extrap` | 650 | 643 | 231 of 235 | 643 | 231 of 235 | pass |
  | `multi_logit` | 700 | .939 | 89 of 96 | .951 | 87 of 93 | restored .90 |
  | `slope` | 200 | 173 | 24 of 45 | 179 | 32 of 45 | fail on PAR |
  | `rev3` | 200 | 200 | 41 of 41 | 174 | 15 of 41 | fail on PAF |
  | `extrap_slope` | 200 | 131 | 0 of 67 | 131 | 0 of 67 | fail on PAF |

- **Groups without responders.** X426 had a fault there ([its review](../X426/independent-build-review.md)): the move is a bound and needs the sampling noise on top. Here 351 of 351 such fits of the study cells cover. In `small12`, a law with one very small group, 107 of 115 cover at -1 and 113 of 115 at +2, for PAF. So nothing holds this row, and the noise reserve stays with [X433](../X433/scope.md), which should include tilted estimates.
- **The three edits of the plan review** are in: `multi_tree` only reports, a law with continuous covariates has its widths pinned, and the docs name `poor_overlap` and the intervals that say nothing.
- **Cost.** 4.0 s against 3.7 s for 100,000 rows, by the builder's timing.
- 128 tests in the three files nearest the change pass. Static tier: 12524 passed.

## Order of merging

X399 merges before X426. X426 needs a repair anyway and takes this commit in with it.

Scripts in [evidence/review](evidence/review/): `c399`, `s399` (study cells), `cmp399`, `cmp399p`, `targeted_par` (limits).
