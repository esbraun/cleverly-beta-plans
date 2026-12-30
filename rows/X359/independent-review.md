# X359: independent review of the finished change

Read: `fcae02df...fba5e8fa` (branch `codex/x359`), plan rev 6, [build report](build-report.md), merged with main `2e70534f`. Scripts in [evidence-build-review](evidence-build-review/).

**Verdict: merge after one fix, the pilot and the declared study.** 0 blockers, 1 major (fixed at `f35641e0`), 2 minors.

## The two choices made after numbers had been seen

Both stand, for reasons that do not depend on the draw that missed.

**The curve is judged by its root mean square against its standard deviation, not by its largest row in standard errors.**

- *Reason.* A row of the curve has the size of the standard deviation, which is `√n` standard errors. The old measure therefore asks for a relative error of 1e-8/√n in each row, stricter as the sample grows, and no reported number depends on a single row at that level. Everything reported reads the curve through its second moments. By Cauchy–Schwarz the relative error of a standard error is at most the RMS gap over the standard deviation, so the new measure bounds what is reported, at the same 1e-8. One wrong row of size `δ` SD still shows as `δ/√n`.
- *Under the old measure* the build's check reads 49 of 50 guarded draws, one at 3.2e-8 SE. That is 1e-9 SD in one row.
- *My own implementation.* I wrote both forms again from the estimating equations: the declared form as an AIPW mean with the regression `Q̄ + Q_r`, the estimated form with pivoted columns, a separate Newton solver and centred cubics. With finding 1 fixed, on 260 fresh draws of 5 laws, 60 of them with weights and clusters, every fit solves. The largest gaps are 6.5e-10 SE in the point, 4.9e-10 SD in the curve and 3e-10 in the standard error ([results](evidence-build-review/own-results.txt)). The old measure would flag 28 of the 260, 27 of them in the estimated form, and the new one none. So the old one flags rounding.
- *It still fails a wrong build:* main fails both measures on all 50 draws.
- *Only converged reference draws count.* The library reports failure on the same draws, and the script asserts that. The exclusion does not read the gap. But it hid finding 1.

**A column counts as zero below 1e-12 of its natural size, before scaling.**

- *Reason.* Dropping a column leaves a score of at most 1e-12 times its size and the residual's RMS, about `1e-12 √n` standard errors, whether the column was noise or real. So the rule can never cost anything the expansion reads. Keeping one can: scaled to unit length, rounding becomes a direction that the data then fit.
- *It sits where rounding is.* With a saturated outcome regression, `Q_r` is zero in truth. Over four spreads of the index and two codings, 12 draws each, the largest column is 3e-14 to 3e-13 of its size, except 4e-11 where the index spans 0.495 to 0.505. There the columns stay, every fit solves, and the point moves by at most 5e-9 SE. So the rule does not catch every zero, and the misses do no harm there ([zero.py](evidence-build-review/zero.py)).

## Findings

1. **Major, fixed.** *With an estimated mechanism and some probabilities outside the bounds, the tilt often has no solution.* `Q_r` was read at the raw probability and divided by the bounded one. Section 2 counts at most `d + 2` functions, which holds only when both are the same index. On the rows outside the bounds they differ, a sixth column appears that is nonzero on those rows alone, and along it the bounded score has no root: a direct minimiser of its convex potential runs to infinity as well.

   | 1,000 rows, cubic reductions, in sample | fits solved, as built | fixed | main (120 draws) | RMSE of the point over the empty guard's SD: as built, fixed |
   | --- | --- | --- | --- | --- |
   | `strong`, logit 1.2 V − 0.8 W | 11 of 40 | 40 of 40 | 74% | 1.02, 1.03, 0.97; 1.02, 1.05, 0.93 |
   | `tail`, logit 2 V | 18 of 40 | 39 of 40 | 87% | 1.02, 1.02, 1.05; 1.01, 1.08, 0.97 |

   The interval is withheld in this form, so no interval was wrong, and the point was not worse. But the row exists to end unsolved fits, and it had made them more common than on main; each such fit also reads `experimental`. *Fix:* train and read the tilt's `Q_r` at the bounded probability, in the rows and in each slab. With no probability outside the bounds nothing changes, and the declared form does not use it. The test fails when either half is undone. Five-fold fits solved before and after.
2. **Minor.** The solver's own flag on the tilt is false at scores near 1e-12 while the fit as a whole is solved. No reader I found uses that flag for a projection. Older than this row; no change.
3. **Minor.** The zero rule misses an index in a very narrow range (above). No change.

## Checked, no finding

- The declared form for two arms, a pair of three arms, weights with clusters, a continuous outcome, and guards both, `("g",)` and empty: at most 7e-11 SE in the point from my own.
- Of four mutations of mine each fails a test: an unweighted mean of `C`, the divisor of `D_A` at the tilted probability, and each half of finding 1.
- The label rule, the guard in force on each reader, the bound check before the dispatcher and the refusals match section 3. No gate, margin, seed or size of the study moved. The shared-test edits are those of section 4 and the point-treatment entry of `test_longitudinal_mixed_node_sites.py`.
- The static tier passes on the merged commit: 12,219 tests.
