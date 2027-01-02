# X426: reading of the registered study

Run on 5c391905, 2,560 blocks, 1,536,000 rows, all rows on cleverly-tmle branch `codex/x426-mar-ckpt2` at
cb2d32db. I recomputed every hit from the blocks. Every gate clears. The 1,764 blocks saved from
the first run are the same lines plus two empty fields.

Coverage in percent, 16,000 draws per cell; in brackets, the interval without the allowance.

| cell | RR | natural | OR | risk 0 | risk 1 | difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 ordinary | 95.2 (95.2) | 95.4 (95.4) | 95.2 (95.2) | 95.0 (95.0) | 95.1 (95.1) | 95.3 (95.3) |
| 1 few | 99.7 (51.3) | 99.6 (95.2) | 99.7 (49.3) | 95.1 (95.1) | 99.7 (35.7) | 99.5 (33.8) |
| 2 extrap | 99.4 (62.2) | 99.4 (77.2) | 99.5 (62.3) | 94.9 (94.9) | 99.5 (62.3) | 99.2 (62.0) |
| 3 reference | 99.6 (36.2) | 99.3 (92.0) | 99.7 (36.1) | 99.6 (29.7) | 95.0 (95.0) | 99.5 (33.8) |
| 4 grouped extrap | 100 (62.8) | 99.2 (57.1) | 100 (62.8) | 95.0 (95.0) | 100 (62.8) | 100 (62.8) |
| 8 extrap, five folds | 99.8 (63.1) | 99.6 (77.8) | 99.9 (63.2) | 95.1 (95.1) | 99.9 (63.2) | 99.7 (63.0) |
| 9 smooth, moderate overlap (report) | 95.9 (95.5) | 96.5 (96.3) | 95.8 (95.4) | 95.8 (95.7) | 95.5 (95.2) | 96.1 (95.4) |
| 10 smooth, poor overlap (report) | 98.8 (95.5) | 98.6 (98.4) | 98.9 (95.5) | 97.7 (94.8) | 99.3 (95.6) | 99.5 (95.6) |
| 12 few, copied rows (report) | 99.8 (70.4) | 99.9 (44.6) | 99.8 (69.6) | 93.8 (93.8) | 99.8 (48.0) | 99.8 (49.6) |
| 13 few, wrong response model (report) | 81.7 (20.2) | 83.3 (80.0) | 81.3 (19.1) | 95.8 (95.8) | 76.6 (6.4) | 78.6 (9.9) |
| 14 small12 (difference gated) | 94.4 (87.4) | 94.5 (85.7) | 94.5 (87.3) | 95.3 (95.3) | **89.6** (80.6) | 95.9 (86.2) |
| 15 small12 without the noise (control) | 93.9 | 94.1 | 94.0 | 95.2 | 81.9 | 86.0 |

Withheld: 24 draws of cell 12, each for four of the six outputs.

## What the documentation must say

- **The risk of one arm in `small12` covers 89.6%** (14,336 of 16,000), 88.4% of the 12,571 draws in
  which nobody in the small group responds. The declaration reports this output without a gate.
  It is better than without the allowance (80.6%), and it is below 92%. 9.8 of the 10.4 points
  missed lie below the truth. The first screen of the repair gave 93.2%; the build itself covered
  762 of 850 (89.6%) in the check of the repair, which I did not report then.
- With a response model that leaves out the interaction, coverage is 77% to 83%; when the small group
  shows both outcomes, 20% for the risk and 27% for the difference.
- With both outcomes shown, `extrap` covers 20 of 104 for the treated risk. Rare, outside the rule.
- Price: no change at the median in `ordinary` and in the smooth law with moderate overlap (95th
  percentile 1.00 to 1.25). Poor overlap: median 1.5 and 1.6 times for difference and treated risk,
  95th percentile 2.3 and 2.7. In the thin laws the median reaches 31 times (treated risk, grouped `extrap`).

## Why the risk of one arm is short

`_mar_bound` takes the squared reach of a cut and subtracts the residual variance of the arm's followers, which the
standard error already pays. At a group without responders the reach is `(D + zS')² − z²S²`, which is
already net of the standard error. For the risk of one arm the followers' residuals are nearly all
of the variance, so it goes off twice, and the allowance is often small or 0. A difference keeps the other
arm's variance and hides it.

Trial: no subtraction at cuts without a responder. 800 new draws of cell 14: treated risk 97.1%, difference
96.9%, RR 97.1%. But it widens ordinary fits: in cell 9 (moderate overlap, 400 draws) the median
width goes to 1.16 for the risk, 1.22 for the difference and 1.19 for the RR, for laws that cover
95% to 96% already. So it is a trade to plan, not a repair to slip into this pull request.
