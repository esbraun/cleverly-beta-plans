# X399: reading of plan rev 3

2027-01-01. **Verdict: the stop was right, and its cause is found. Replace choice 1: restore both the PAR and the PAF with one corrected formula.** Plan at `aefef3e7`.

## Cause

Rev 3 takes the group's fitted part from the initial prediction. The reported means average the targeted ones. At tilt 2 the two differ widely in a group without responders, because targeting weighs it by 1/.007.

Draw 5 shows it. B is .279. The rows outside the group contribute about .055 by the law, so the group of 498 rows contributes about .22, which is a tilted risk near .9. Rev 3 removes only its initial risk, .243 on average. The true risk cannot rescue the interval either, because the subtraction is wrong before any replacement.

## The corrected formula

The rule is in [X424's reading](https://github.com/esbraun/cleverly-beta-plans/blob/92424c8d4b9485fd06262dce9357f92331706a6f/rows/X424/independent-plan-review-rev2-withdrawn.md): take the fitted part from the targeted surface of each mean, B over the cut when the arm is the reference, and O over the rows of the cut that received the arm. With a tilt, the fitted risk and the replacement both go through M(x) = P x + (1 − P) expit(logit x + t), with the risk *and* the response chance of that mean's own solve. The slope, the endpoint reach and the credit stay.

[targeted.py](https://github.com/esbraun/cleverly-beta-plans/blob/92424c8d4b9485fd06262dce9357f92331706a6f/rows/X424/independent-plan-review/targeted.py), one set of draws per line. "Restored" are the fits that main withholds.

| law, tilt | fits | restored | restored PAF covers, rev 3 | corrected | all PAF, rev 3 | corrected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `ref_p2`, 2 | 330 | 77 | **.351** | 1.000 | .848 | 1.000 |
| `few`, 2 | 330 | 55 | 1.000 | 1.000 | .967 | .967 |
| `ratio_p2`, 2 | 250 | 51 | .980 | .980 | .932 | .932 |
| `ratio_m1`, −1 | 250 | 124 | 1.000 | 1.000 | .916 | .924 |
| `extrap`, 2 | 250 | 103 | 1.000 | 1.000 | 1.000 | 1.000 |
| `ordinary`, 2 | 330 | 0 | | | .948 | .948 |

In the 54 fits of `ref_p2` with an empty group, rev 3 covers .074 and the corrected formula 1.000. The restored intervals there have a median length of 1.55, against .42. Rev 2 had 1.39 and covered as well, but through a second rule.

## Why not the PAR alone

Choice 1 is safe, and it is the fallback. But the corrected formula restores both and keeps one rule in the library. It is also the formula X424 needs.

## Next

1. X424 first. X399 follows with the same function.
2. The plan keeps the cells of its study: `ref_p2` and `extrap` gated on all fits and on the restored ones. The control of `ref_p2` is rev 3's formula, which must fail on the restored fits.
3. This is the third reading with the blocker open, so the choice between one more amendment and the PAR alone is with Eric, together with X424's.
