# X441: reading of the confirmation

Results: cleverly-tmle branch `x441-confirm-results` at 36a8f8e1, run on 9bad9410. 88,000 fits, 736,000 readings, none
withheld or failed. Hits, truths, 99% limits and widths recomputed from `rows.parquet` agree with the recorded tables.
Outcome: **all six decisions clear, and the change can ship.**

| cell | hits of 16,000 (14,809 needed) | coverage, 99% interval | nobody responds | all responders agree | misses below, above |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 small12, in sample | 15,277 | 95.5% (95.0 to 95.9) | 96.0% of 12,653 | 93.3% of 3,269 | 599, 124 |
| 0 old rule (must fail) | 14,296 | 89.4% (88.7 to 90.0) | 88.3% | 93.3% | 1,579, 125 |
| 1 small8, in sample | 15,256 | 95.4% (94.9 to 95.8) | 95.6% of 13,571 | 93.7% of 2,392 | 641, 103 |
| 2 small12, grouped in fours | 15,046 | 94.0% (93.5 to 94.5) | 94.3% of 12,594 | 93.0% of 3,340 | 882, 72 |
| 3 small12, five folds | 15,504 | 96.9% (96.5 to 97.2) | 96.1% of 12,607 | 99.8% of 3,309 | 488, 8 |
| 4 small8, five folds | 15,414 | 96.3% (95.9 to 96.7) | 95.8% of 13,667 | 99.7% of 2,291 | 558, 28 |

## What the documentation must say

- The gain is where it was meant: samples without a responder go from 88.3% to 96.0%. Samples with responders do not move.
- Price: 1.19 times as wide at the median in cell 0. With smooth covariates 1.02 (95th percentile 1.22) for the treated
  risk under moderate overlap and 1.00 (1.16) under poor overlap, and 1.01 (1.12 and 1.21) for the untreated risk.
- Misses stay one-sided.
- Outputs without a gate, lowest: the ratio b/o in cell 2 at 93.25% (92.7 to 93.8), RR in cell 1 at 93.4%, PAF in cell 2 at
  93.4%. All lie above the 92% line, and their rules are not part of this row.
- Cautions were not recorded on this build.
