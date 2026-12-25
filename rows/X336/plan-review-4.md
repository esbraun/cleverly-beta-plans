# X336 plan rev 4: review 4

**Verdict: amend the text, then implement.** Only the change from `50c98c16` to rev 4 was reviewed. Code read at cleverly-tmle `36e56a91`. No further review round is needed: each fix is a sentence and a test case.

Counts: **0 blockers, 1 major, 4 minors.**

## Verified

- **The bound B, for one score: no finding.** An independent brute force at row level (3,000 laws, 30 weighted rows each, both scales, bad cells in one or both arms, scores at the best constant, predictions near 0) finds no change of the row above B. The largest ratio is 1.0000 on each scale.
- **Concavity: no finding.** The risk of the best constant is $-(\mu_1-\mu_0)^2$ on the difference scale. On the log-ratio scale it is $(\mu_1+\mu_0)H(\mu_1/(\mu_1+\mu_0))$, with $H$ the entropy. Both are concave, also at a mean of 0 (400,000 midpoints). The tangent gap is therefore convex, and its maximum over the box is at a corner.
- **The paired row has $D=0$ on both scales: no finding.** It is linear in the means. The union of bad rows covers the case that review 3 named. M2 is about $r$ only.
- **$r_{ap}$ for an empty cell: computable.** The arm's prediction exists on every row of the pattern, so its mean there does too. $P_p$ over all rows is right.
- **The log-ratio scale always has a bounded outcome** (binary, or declared on `q_bounds=(0, upper)`), so the standard-deviation reading of $R$ does not reach it.
- **The threshold at $10^{-12}$ withholds no legitimate design.** The ratio is about the finite-population correction of the units that decide the combination. On review 3's design it separates 1 from 6e-33 to 2e-31, and from 3e-21 with a modifier offset by 100.
- **$C$ on the range of $V_A$ follows a recoding.** What $C$ does off the range is not invariant, but only units with $A_{gg}=0$ have a curve there, and the form does not read them.
- **The joint test** on a singular span stays refused by the rank check in `curves` (by reading, not run).
- **T6b and T11 agree with the rule**, and each new mutation fails: an exact 0 (treatment coding), dropping $D$ (score at $\hat\tau_{\text{ATE}}$ or at the constant), and one arm's rows (the empty cell gives 0). Choose $P_p$ in the $D$ case so that $D > .25$ SE.

## Major

**M1. "The inverse on its range" has no rule for the rank, and the obvious one depends on the units of the outcome.** (Section 2, "The correction"; T3.)

The prototype keeps the eigenvalues of $V_A$ above $10^{-12}$ of the largest, in the user's basis. Section 2 now puts the risk difference into the same coefficient vector as the calibration. Its variance grows as the fourth power of the outcome's unit, and the slope's does not grow at all. So a direction that the design reads well is taken as "off the range", and $C$ is 0 there.

Curves of one continuous score, 4,000 rows, from the formulas at `curves:2402`, with strong heterogeneity:

| unit of outcome and score | directions kept, of 3 | SE of the slope that is kept |
| --- | --- | --- |
| 1 | 3 | 1.000 |
| 1,000 (such as a cost) | 2 | **.787** |
| 100,000 | 2 | .787 |
| any, with the variances scaled to 1 first | 3 | 1.000 |

Two scores keep 4 of 6, with .800 for one slope. The slope would be shown with an SE about 21% too small. The loss depends on the law: it is below .1% for a binary score. A working model escapes, because `_MIN_RCOND` refuses such a design. T3 recodes by a rotation and an order, and would pass. This check applies the projector to the curves; the score route has no prototype to run.

*Fix.* State the rank rule: scale the coefficients to $\operatorname{diag}(V)=1$, form $V_A$, $E$ and $C$ in that scale, cut there at $10^{-12}$ of the largest eigenvalue, and scale back. Add to T3 a rescaling: outcome and score times 1e4 leave the calibration slope and its SE unchanged. Mutation: cut in the raw basis.

## Minors

**m1. The threshold must read the trace of the form, not a $p\times p$ matrix.** (Section 2, "A coefficient the design gives no variance".) $\operatorname{tr}S_c$, with $c$ applied to each unit first, leaves 1e-33 to 1e-21. The same number from $c^\top (V_A) c$ with the stored matrix leaves about 1e-16 times the cancellation: up to 1.3e-11 at an offset of 100 (200 draws), which passes $10^{-12}$.
*Fix.* Say that $c^\top V_A c$ is summed over units after $c$ is applied to each unit's map. Give T6b's treatment-coded model a modifier offset by 100.

**m2. $r$ is not defined for the paired row's union.** (Section 2, "Which patterns".) The formula has one $r_{ap}$ a pattern, but $\omega$ varies by row inside a pattern of one score alone, and a row can be in several bad cells. The pattern's mean prediction is then not a bound: with $\omega=\pm1$ on two halves whose predictions are .1 and .9, it gives .50 and the row can move .90. With joint patterns, or $r$ by row, the brute force finds no violation.
*Fix.* For the paired row take $r$ row by row, from that row's own prediction, or use $r=R$.

**m3. The corner of the box can be a mean of 0, where the code form of the log-ratio risk is NaN.** (Section 2, $D$.) When both cells of an arm are bad, the lower corner is exactly $\mu_a=0$. An example is a binary score whose treated rows are all 0 at one value and all 1 at the other. The whole-arm check does not catch it. $\mu\log(1+e^{-c})$ with $c=\log(\mu_1/\mu_0)$ is then 0 times infinity, and rounding can make the mean slightly negative. `NaN > .25 SE` is false, so the row is shown. `bound_check.py` clips at 1e-9 and cannot see it.
Also, "on the difference scale it is $\{\sum P_p r_{ap}\}^2$" holds for one bad cell. With several, that expression is up to 4 times the corner value. It is still a bound, but the two readings give different verdicts.
*Fix.* Clip the corners to means of at least 0, use $0\log 0=0$, and withhold when $B$ is not finite. Write "at most" for the square, and say that the corners are what the code computes. Add the example to T11, on both scales.

**m4. A rounded weight file gets through $10^{-12}$ under `mse=True`.** (Section 2, same bullet.) If the full weight has all its digits and the replicate columns are rounded, a unit that no replicate deletes has $A_{gg}$ of 1.1e-9 (4 decimals) or 8.8e-6 (2 decimals), at weights near 3, 72 replicates. Its level is shown with an SE of .003% to .3% of the right one, as on main. Under the default centre the offset cancels (2e-30).
*Fix.* Use $10^{-4}$ in place of $10^{-12}$ for the threshold of $\nu_c$ only. A real design reaches it only when it samples 99.99% of its units. Otherwise state the limit in the docs.

## Remediation

Plan rev 5, written by the implementing session.

| finding | answer |
| --- | --- |
| M1 | Fixed as proposed, in section 2 and T3 |
| m1 | Fixed: the trace is summed over units after the combination is applied. T6b has the offset |
| m2 | Fixed: the move is read row by row, for every risk row |
| m3 | Fixed as proposed. T11 has the example |
| m4 | Fixed: the threshold is 1e-4 of the largest unit weight of the design, so a correction of the whole design does not reach it. T6b has rounded weights |
