# X140 acceptance reading

Every run gave the baseline's selection, `cv_risk` and estimates. Every primary limit is met, so
parts A and B stay, with B3 (wide fit 0.67, limit 0.90) and A3 for `oat` (0.33, limit 0.90).

| cell | primary measure | median | limit |
| --- | --- | ---: | ---: |
| A-ordered | memory above the input | 0.39 | 0.60 |
| A-ordered-300k | memory | 0.40 | 0.65 |
| A-lasso | memory | 0.11 | 0.30 |
| A-greedy | memory | 0.57 | 1.05 |
| A-oat | memory | 0.33 | 0.90 |
| B-main | time | 0.37 | 0.50 |
| B-overlap | time | 0.42 | 0.55 |
| B-uncensored | time | 0.33 | 0.50 |
| B-redundant | time | 0.37 | 0.55 |
| B-large | time | 0.38 | 0.60 |
| B-wide, trials, horizons 5, 10, 20 | time | 0.08, 0.12, 0.16 | 0.25 |
| B-wide, fit | time | 0.67 | 0.90 |

**One secondary limit failed and stays recorded as failed:** A-greedy's wall time, median 1.089
against 1.05 (pairs 1.09, 1.09, 0.84). The plan drops a part only for a failed primary limit. The
miss is timing noise, by a check made after the runs and kept apart from them:

- Both codes do the same work: 5,275 model fits, 1,494 candidates, and 30,412,036 against
  30,412,266 function calls at a fifth of the size (`greedy-check/`).
- Five more pairs at full size on another machine had CPU-time ratios of 0.94, 0.87, 1.03, 0.94
  and 0.99, median 0.94. The same code's times ranged from 43 to 49 s.

No claim of a faster greedy search is made. The candidate of the runs was cleverly-tmle `6ec8c3c8`;
later commits change the price, the guard's stated factor, tests and docs.
