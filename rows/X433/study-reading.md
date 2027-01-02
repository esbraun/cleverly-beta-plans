# X433: reading of the registered study

Results: cleverly-tmle branch `codex/x433-results` at ffdee596, run on a0147fe7. 67,200 readings,
no interval missing. Coverage recomputed from `rows.parquet` agrees with `summary.csv`.
Outcome: all 18 gates clear, and the change can ship.

| cell | PAR, all | PAR, nobody responds | PAF, all | PAF, nobody responds |
| --- | ---: | ---: | ---: | ---: |
| 0 extrap, five folds | 99.9% | 100% of 1,819 | 99.4% | 100% |
| 1 extrap, in sample | 99.4% | 100% of 1,712 | 99.3% | 100% |
| 2 small12, five folds, tilt −1 | 97.2% | 96.8% of 3,835 | 95.9% | 95.7% |
| 3 small12, in sample | 95.2% | 95.6% of 3,782 | 94.4% | 94.4% |
| 4 control: 0 without the noise | 99.6% | 99.7% | 96.2% | 91.4% of 1,759 |
| 5 control: 3 without the noise | 86.3% | 83.8% of 3,739 | 89.0% | 87.0% |
| 6 small8 (report only) | 94.4% | 94.3% | 93.7% | 93.4% of 4,052 |

## What the documentation must say

- Compare cell 3 with cell 5: samples without a responder go from 83.8% to 95.6% for the PAR and
  from 87.0% to 94.4% for the PAF. The median PAF width there goes from 0.41 to 0.49.
- In the extrapolation law the gain is small (91.4% to 100%), and the median PAF interval is 2.7
  wide, more than the whole possible range of a helpful fraction.
- Samples that show both outcomes in the small group stay uncovered by the rule: 10 of 29 and
  5 of 28 for the PAF in cells 0 and 1, 11 of 28 for the PAR in cell 1.
- Misses are one-sided in the `small12` cells: 235 of 269 PAF intervals of cell 3 lie below the truth.
- This replaces the X424 counts "none" (93.0% and 90.1%) in `policy-ratio-interval.md`: those fits
  ran before this change. Keep them as a record of the earlier rule or point to this study.
- Cautions were not recorded on this build.
