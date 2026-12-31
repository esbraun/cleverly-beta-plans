# X388 plan rev 2: repeat of the independent review

**Verdict: cleared, ready to build.** 0 blockers, 0 majors, 2 minors. Read: the change from rev 1 to [rev 2](plan.md)
at plans `19008910`, with its [check](independent-plan-review-check.md) and the amended [decision](decision.md). Main is still `f692d5fe`.

| Finding of [round one](independent-plan-review.md) | State |
| --- | --- |
| B1, false exact null | closed. Rows are compared in column-length units, in both readers, per horizon. The weighted factor keeps true zeros below 2e-16 and the others above .29, from kelvin to 49000 SD, at 1e±12, n = 600 and 60000 ([repeat.py](independent-review/repeat.py)) |
| M1, flag and QR path | closed. Each solve reads its own Gram, nothing is stored, and the residual is recomputed from the rows |
| Minors 1 to 4 | closed |

The added reader fix is right: `msm.py:2594` compares with an absolute 1e-12, so it takes a modifier in tiny units for a
constant. Restoring the prefix record by masks, and not by value, is better than the trial patch. The changed clause of
the decision says what the rule does.

## Minor, for the build to take without another round

1. **Leave room for rounding in T1 at 45000.13.** The limits of 1% for the SE and .001 for the curve stand against measured .685% and
   6.8e-4 at n = 60000. That error is accumulated rounding, which another BLAS can change. Use 3% and .005. The control loses nothing: the raw
   solve is caught by the coefficients (.00137 against a limit of 1e-6).
2. **`working_model_means`: prefer a tolerance relative to each column over exact equality**, `ptp(column) <= 1e-12 * max(abs(column))`.
   It refuses the two tiny-unit cases, kelvin and 45000 + Z, and it still accepts a design of the arm alone whose rows differ in the last digit.
   No such design was found here (0 of 80 matrix products), so this is a precaution.
