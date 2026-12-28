# X314. Reporting and judging a fit held at the treatment movement limit
Rev 2, 2026-12-27

Binding answer to [review 4, finding 3](independent-plan-review-4.md).
At library `68579f9b8f07` the reviewer saw 72/199 and 73/199 ordinary
nonconvergences and 6/60 canonical, against 0/200, 2/200 and 0/60
originally. Six traced fits and a maximum score divided by the ATE SE
do not classify the other fits or bound errors on other targets. Preserve
these diagnostics. Freeze the following before the new paired comparison.
No change to the [treatment step](targeting-repair.md).

## What stopped

Use separate final dispositions `movement_limit` and `free_cap` on a complete Q-guard
fit. Keep the observed **outer** `exit_reason`, rounds, cap, closing steps,
`closing_capped`, `failure`, warnings, actual scores, scales and
`converged` exactly as computed. In particular a tolerance exit can precede
a missed final equation. The final failure threshold, convergence tolerance
and public `score_check()` answer different questions. See
`src/cleverly/estimators/targeting.py:237–247,1394–1419,2928–3010,3839–3960`
at the library pin above.

Require **all** of the following for either disposition, per reduction record.

1. A valid committed fit, successful required inner solves and checks,
   capped closing treatment stage, `converged=False`, (8) and any (10)
   meeting their original final tests and (9) missing **both** its relative
   and absolute tests. Reconstruct at the returned pair after the final
   outcome solve, including frozen regression vintage and actual denominators.
2. For every positive production block contributing to the miss, verify
   its last closing (9) design at the incoming probabilities and replay
   the accepted segment. Require its endpoint to equal the returned
   probabilities. Rebuild the restated design with that denominator and
   the same frozen reductions, masks, weights and treatment indicators.
   Only the denominator may change in this design. Include a block if any column exceeds either individual
   bar when the equation as a whole fails. Use the original full divisors
   and masks. Preserve the equation's max-over-columns decision even when
   different columns miss the two bars.
3. Reconstruct the maximizing segment on every such block. Verify the
   derivative, gain, fraction, projected rows, odds or explicit contact
   and stored endpoint. Apply [the block rule](movement_rule.py) only
   after these independent checks.
   * A held block requires projection of a positive-weight row and a
     strict shortening. At zero require unchanged probabilities and
     blockage or a nonpositive initial derivative. At an interior maximum
     require actual movement and the existing two-sided derivative test.
   * A free cap requires an unprojected full certified moving step.
     Report separately as unfinished closing with no verified obstruction.
   * Require unanimous offending blocks. Mixed, unverified, flat,
     rounded identity and projected full steps remain unexplained.

At an interior maximum more movement on this segment would no longer
improve likelihood. This establishes no general constrained optimum.
No small-fraction threshold is needed. A free cap can also leave little
imbalance. Judge both by the same target budget and retain both as misses.
Keep solved fits distinct even if closing capped. Never
stop earlier, retry an update or change a score to obtain this disposition.
An unsafe transaction still rolls back and withholds all dependent outputs.
An isolated evaluation failure retains its own refusal.

## Size on the target's scale

For each reported target and each contributing fit show the signed final
scores and two nonnegative shares. For an equal-row complete arm with
observed-arm indicator I, express the three means in **outcome units**,

$$
s_{8a}=P_n I(Y-q)/g,\qquad
s_{9a}=P_n r(I/g-1),\qquad
s_{10a}=P_n I b_g(Y-q).
$$

Use the guard to omit absent terms. The signed residual is
$s_{8a}-s_{9a}-s_{10a}$ because the plug-in part averages to zero.
Undo response scaling once, including the units of the fitted r. For
weighted or stratified targets use the curve's actual normalized weights,
masks and population mass, without changing the raw solver diagnostics.
Keep separate terms by solved stratum. For projections use the actual
basis terms and linearization of the target equations. See
`inference/influence.py:5139–5264` under `src/cleverly/`.

Write $s_j$ for those component means and $d_{tj}$ for their signed
coefficients in the target's pre-centering curve, including any transform.
For a mean use its own arm, for ATE difference the two arms, for a log
ratio use $1/\psi_1,-1/\psi_0$ before the equation signs. Use the
target's own finite positive plug-in SE $e_t$ on that same scale with
joint covariance, design and actual leverage convention. Compute

$$
R_t=\frac{|P_n IC_t-\mathrm{offset}_t|}{e_t},\qquad
U_t=\frac{\sum_j |d_{tj}s_j|}{e_t}.
$$

Read the signed numerator independently before variance centering.
Reconcile it against the signed sum and the estimate's score, accounting
for any structural offset (`inference/influence.py:3031–3040,3145–3154`).
Report the (9) subtotal of U too. Take absolute values **after** each
column mean and **before** summing across equations, arms or blocks.
For a logit comparison multiply numerator components and SE alike by
$1/[\psi(1-\psi)]$ at an interior mean. For MOVER use the actual
difference SE. Neither an arm SE nor an interval width substitutes for it.
Keep each repeat's check and take the worst share, with its key. Report
the pooled score separately where available. A cancelled average cannot
clear a repeat. Never invent a comparable score or SE for an unsupported
mapping, singular transform, zero variance, point-only or withheld result.
Mark unavailable with reason. A missing required comparison blocks passage.

**Budget.** Require both shares at most **0.10** for every required
candidate nonconvergence and target in [frozen acceptance](frozen-acceptance.md).
At equality pass. This allocates one percent of the target's sampling
variance in squared units to the measured residual, since
$(.10 e_t)^2=.01 e_t^2$. U also guards against cancellation. This is
an engineering tolerance for this regression decision. It does not bound
bias, the change from solving a different fit, remainder terms or coverage
loss. A fixed fraction of an SE cannot prove a little-o condition. The
same limit applies regardless of law, sample size, guard, bounds or target.

## Interpretation and release

Show the disposition and shares in diagnostics and summaries alongside
the original check and its threshold. For example, “Treatment targeting
was held at the movement limit. Equation (9) remains unsolved. The ATE
residual is 0.02 SE, or 0.04 SE before cancellation. The interval may be
unreliable.” Identify an over-budget or unavailable comparison explicitly.
Use diagnostic-only wording if inference is withheld. Preserve these facts
by fit in frames, saved results, replay and derived reports.

This comparison controls **acceptance of the change**. It grants no
exception to `score_check()`, warning, support, withholding or interval
rules. Keep a safe returned estimate with its actual qualification.
A failed equation check retains experimental support where applicable
(`estimators/tmle.py:1428–1480`, `_support.py:4794–4857`), including on
a small residual. Preserve stronger restrictions. Never promote a held
fit to converged or count a score-qualified experimental interval as
clear under [boundary design](boundary-design.md). Report that loss of
clear yield separately from sparse warnings. Check feasibility before
further studies. Neither a favourable count nor aggregate coverage
rescues a failed movement gate. Stop and diagnose in X314 before release.

Pin positive and negative examples for both zero branches, a tiny positive
step, changed final design, mixed offending blocks, a solved capped fit,
a failed outcome and an unsafe return. Check opposite-signed components
that cancel, a small contrast SE with correlated arms, rescaled outcomes,
logit, ratio, unequal weights, repeat disagreement and unavailable SE.
Use exact ratios of 1/10 and adjacent values on each side. Mutations that
erase failure, relabel convergence, use a centered curve, divide all scores
by the largest SE or restore withheld inference must fail.
