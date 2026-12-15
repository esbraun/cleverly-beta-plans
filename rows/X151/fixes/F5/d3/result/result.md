# D3 result (2026-12-09)

**Outcome: `SELECTED: none`. No candidate floor passes; under rule 6 the plan returns to review and
no floor ships.** Selection run by the row thread at plans `deedeba2` (decisions E1 = label,
E2 = fund) on key `9c733212db_a8e33bfe54` (phase A, 4 shards, 452 units, 89,600 replicates, 0
errors). Full output: `select-output.txt`. Phase A-SL (key `63c4ee0f3c_a8e33bfe54`, 2 shards, 0
errors) is on the branch; its detector step (declaration "After the run", step 3) does not run
because there is no regular F_C1, and phase B is not launched.

| F | rule 1 (Holm rejects) | rule 2 | rule 3 |
| --- | --- | --- | --- |
| 60 | 25 | contrast and arm mean fail | pass |
| 80 | 15 | contrast and arm mean fail | pass |
| 100 | 6 (S0.01_4 ATE/EY1; S0.02_4 EY1 bin 1; S0.04_4 EY1 bin 2) | pass | pass |
| 120 | 5 (S0.01_4, S0.02_4 bin 0) | pass | ct_equal100 ATT share < 0.99 |
| 150 | 2 (S0.02_4 EY1 [150, 225) 0.920; S0.04_4 EY1 [225, 338) 0.9225) | pass | ct_equal100 ATT |
| 200 | 0 | pass | ct_equal100 ATE, ATT (min share 0.962) |
| 300 | 0 | ATT unresolved | ct_equal100 all four |

## What it says (for the review)

- The rule 1 failures above F = 100 are all in the smooth-propensity family. Within one cell the
  arm Kish count does not order coverage: S0.04_4 EY1 covers 0.951 in [150, 225) and 0.9225 in
  [225, 338); S0.02_4 EY1 0.932 in [100, 150) and 0.920 in [150, 225). The steep smooth tail
  (b = 4) leaves a coverage deficit of 2-3 points with an SE ratio of 0.92-0.94 at counts the
  mix and ladder families pass at. The count statistic does not see it.
- At F = 200 rules 1 and 2 pass, but the label would withdraw `supported` from 3.8% of the
  well-supported ct_equal100 fits (rule 3), and no D3 cell can calibrate at 200 (plan, rule 6).
- Below 100 the count does separate: S0.01_4 (count bin [100, 150), truncation cell) reads 0.888
  and SE ratio 0.81-0.83; mix and ladder cells fail rule 2 at 60 and 80.
- The plan's named alternatives at this branch: a different statistic (the variance-share count),
  or a correction, or a label that does not claim to cover the smooth tail.
