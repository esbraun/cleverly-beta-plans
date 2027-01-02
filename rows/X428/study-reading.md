# X428: reading of the registered study

Results: cleverly-tmle branch `codex/x428-results` at e5ca7ea6, run on 38ab556d.
152,000 rows, no interval missing. Coverage recomputed from `rows.parquet` agrees with the
recorded hits. Outcome: all 31 deciding checks clear, and the change can ship.

| law | PAR | PAF |
| --- | ---: | ---: |
| 0 ordinary | 94.6% | 94.4% |
| 1 few | 99.2% | 96.6% |
| 2 reference | 100% | 99.6% |
| 3 few, identical rows in a cluster | 99.9% | 99.4% |
| 5 few, jackknife over 40 groups | 99.0% | 97.0% |
| 6 extrapolation, five folds | 99.6% | 99.1% |
| 15 small12 (12,000 fits) | 95.2% | 93.7% |
| 14 poor overlap (report only) | 99.1% | 99.0% |

Controls without the addition cover 28% to 81%. Without the empty group's sampling noise:
PAR 86.2% in `small12`, PAF 73.9% in the extrapolation law when nobody responds.

## What the documentation must say

- Cell 4 (shared treatment, covariate and response, own outcomes): over all 4,000 fits PAR
  covers 91.4% (99% interval 90.2 to 92.5) and PAF 91.5% (90.3 to 92.6). When the small group
  shows both outcomes it covers 67.7% and 68.0% of 1,061; otherwise 2,939 of 2,939.
  Its control, cell 10: 21.5% and 28.4% over all, 71.0% and 70.2% of 1,112 with both outcomes.
- The gap with both outcomes is there in other laws: PAF 89.8% of 1,146 in cell 1 and 4 of 24 in
  cell 6, PAR 17 of 24 in cell 6. The change does not touch those fits.
- Price: under poor overlap 84% of PAF and 89% of PAR intervals widen, median ratio 1.32 and
  1.35, 95th percentile 2.24 and 2.11. Intervals without a responder are wide: median PAF width 4.0
  in cell 1, median PAR width 0.20.
- The `small12` PAF is the closest to the line: 93.7%, lower 99% limit 93.1%, and 666 of its
  755 misses lie below the truth.
- Cautions were not recorded on this build ("unavailable" on every row), so the study says
  nothing about how often a miss carries no caution.
