# X314 bound-active targeting and the S pilot

Static finding for [review item 1](independent-plan-review.md). The hold remains. X314 owns a
stopping-rule defect before further studies. The reported correction uses the intended final
bounded equation. Its agreement with the score does not establish an influence function for a
bound-active fit.

Library anchors below use **fc4b3f216c0**, relative to `src/cleverly/` unless marked otherwise.
The relevant library source and S law also match **e8935ffeb594**. The only observations used
here are the existing S pilot and the independent review's published paired summary.

## What actually failed

Read the 400 archived files at `11b74042d4ff:rows/X314/pilot-data/pilot/S-00000.json`
through `S-00399.json`, all at 8,000. Group each row by the recorded outer exit and
post-closing convergence. For each of mean (8), mechanism (9), reduction (10), take the
largest absolute final score across the two columns. The absolute bar is
$10^{-3}/8000=1.25\times10^{-7}$. Compare each target's original-scale SE with twice
its own full-sample median (.0551003 ATE, .0529220 EY1). See
`tests/studies/drtmle_sparse_support_laws.py:257–272` and
`tests/studies/drtmle_sparse_support_readings.py:202–217` at the library pin.

| Outer exit | Converged after closing | Draws | (9) above absolute bar | ATE above twice median | EY1 above twice median |
| --- | --- | ---: | ---: | ---: | ---: |
| tolerance | yes | 192 | 0 | 0 | 0 |
| cap | yes | 4 | 0 | 0 | 0 |
| stall | yes | 96 | 0 | 33 | 31 |
| stall | no | 108 | 108 | 74 | 47 |

Every (8) and (10) clears the absolute bar, with maxima below $9.77\times10^{-13}$
and $3.12\times10^{-13}$ respectively. Among the 108 failures, (9) misses on both
columns in 73 draws, treated only in 30 and control only in five. Its median maximum
absolute residual there is $6.60\times10^{-5}$ and its largest is .23674. This identifies
the **final** unresolved equation. The archive omits roundwise scores and active sets, so
it cannot identify which equation first stopped improving. A miss on the absolute bar
alone would not generally prove nonconvergence. Here the recorded verdict agrees exactly.

Large SEs survive successful closing. Draw 3 exited at stall, converged with worst (9)
residual $1.59\times10^{-9}$ and reported EY1 SE .301714. Its treated corrected coefficient
count was 1,454 of 2,166 rows, raw count 30.35. Among the 78 high-EY1-SE draws the median
corrected count was **458.7**, against **37.8** on the other 322. Multiplying all coefficients
by the same constant leaves this count unchanged. Across both targets the largest variance
multiplier was below 1.092. Dividing each SE by the square root of its multiplier still gives
ATE median .05355 and maximum .39191, EY1 median .05153 and maximum .36286. The variance
explosion is already in the curve. Neither a small corrected count nor an open final equation
is necessary for it.

## What the solver and curve share

S uses the two guards, univariate foldwise reductions and default order
(`tests/studies/drtmle_sparse_support_laws.py:31–34,141–157`). Work on the binary, equal-weight,
complete outcome scale. For arm $a$ let $I_a=1(A=a)$, $q_a$ be the targeted outcome,
$g_1$ the bounded treatment probability, $g_0=1-g_1$, $r_a$ the fitted outcome residual
regression, $u_a$ the bounded reduced arm probability and $b_a=\widehat g_{r,2,a}/u_a$.
The signed regressions use actual fits, including foldwise training arrays. The numerator
of $b_a$ regresses $I_a/g_a-1$ at fit time. Closing freezes the reductions, so this numerator
need not be a regression at the final mechanism. See `estimators/reduced.py:739–766,956–1002`.

Suppress arm subscripts. The three row contributions whose means are checked are

$$
S_8=I(Y-q)/g,\qquad S_9=r(I/g-1),\qquad S_{10}=Ib(Y-q).
$$

The reported curve is
$D=q-\hat\psi+S_8-J_Q S_9-J_g S_{10}$, with $\hat\psi=P_nq$.
Guard Q selects (9), guard g selects (10). The bivariate version uses $b=1/g-1/u$.
See `fluctuation/reduced.py:158–174,255–278`,
`inference/influence.py:4894–4919,5139–5166,5170–5206,5253–5265`.
Consequently $P_nD$ is the same signed sum of the stored final scores, to roundoff,
even when that sum is appreciable. Check each arm and each term before any centering.

At one inner mechanism step the fixed two-column design is
$H=(-r_0/g_0,r_1/g_1)$ at the incoming denominator. For raw tilt
$z_\epsilon=\operatorname{expit}(\text{offset}+H\epsilon)$ the solver targets
$F=P_n[H^\top(A-C(z_\epsilon))]=0$, where $C$ clips to the declared interval.
The incoming offset uses a numerically guarded logit. The first incoming propensity
can itself be raw. Only the residual moves inside this solve. A zero of $F$ need
not zero (9) with the **new** denominator. Default rounds update the mechanism, refit
the reduced mechanisms, update (10) then (8), refit $r$, and restate all scores.
Closing repeats (9) up to 20 times at frozen reductions, rebuilding its denominator,
then solves (8) and (10) jointly. See `fluctuation/mechanism.py:723–810`,
`estimators/targeting.py:1825–1880,2100–2112,2279–2415,3244–3268,3345–3399,3440–3487`.

The outer stall compares likelihood progress with the preceding round and relative
score progress with the best previous worst score (factor .95). This differs from the
post-closing convergence check, the looser failure threshold and the statistical
score check. Keep all four readings and the closing cap. See
`estimators/targeting.py:154–162,202–246,2417–2470,2521–2606`.

## Why a root does not settle the variance

Away from a kink, for fixed incoming design and offset, the negative Jacobian of $F$ is

$$
B=P_n[H^\top H\,z(1-z)1\{\ell<z<h\}].
$$

Pinned rows retain score contributions but supply zero local derivative. A small eigenvalue
can amplify the step, or the root can be infeasible. For example if the design is a constant
one and the sample treatment frequency is below the floor there is no root. At a regular,
interior-to-an-active-set root, perturbing the empirical law with the design frozen gives
coefficient influence $B^{-1}H_i^\top(A_i-C(z_i))$. This is only the inner tilt's derivative.
The reported target would require differentiating the incoming nuisance fits, repetitions,
moving directions, closing and empirical mean as well. For a smooth finite joint system
$P m(\theta)=0$, that derivative would have the form
$q_i-\psi-(P\partial_\theta q)(P\partial_\theta m)^{-1}m_i$.
No such nonsingular smooth system is guaranteed across clip kinks, changing exits or
arbitrary learners. The clipped Bernoulli likelihood derivative drops pinned rows,
while the estimator's $F$ retains them. Deleting them from the reported curve or projecting
the score onto free rows would change the equations. No general constrained IF follows
from the score identity. Keep the existing theorem and remainder conditions, including
the separate cross-fitting qualifications (`docs/technical-reference/dr-tmle/targeting.md:360–414`).

One route to a large SE is a tilt pinning many observed arm members at a small $g$.
On members $D=q-\hat\psi+(Y-q-J_Qr)/g-J_g b(Y-q)+J_Q r$.
At the 8,000-row floor $1/g$ can reach about 161. Both the signed regressions and
their covariance with the main residual can magnify or cancel this term. A changed
$g$ in closing can leave $b$ out of step. These are candidate mechanisms. No archived
component arrays establish their relative sizes. An equation can have zero mean and a
large second moment.

## A separate, demonstrable defect in stopping

`fluctuation/iterative.py:1464–1496` computes the unconstrained likelihood.
`fluctuation/mechanism.py:478–493,751–769,779–810` retains it on both bounded paths,
even when returning a different probability or epsilon. The armwise wrapper sums it
at lines 848–887. `estimators/targeting.py:1365–1372,1943–1977,2417–2469` explicitly
describes a joint log likelihood at the iterates and uses this value to decide stall.
The alternative order can also use (8)'s likelihood after (10) moved the outcome
(lines 2221–2260, 3115–3187). The score restatement refreshes no likelihood.

A two-row witness uses $A=(1,0)$, $g=(.8,.3)$, bounds $[.2,.8]$, and one fixed
column $H=(.5,.25)$. The initial unnormalised score is $.1-.075=.025$.
Every positive tilt pins the first row. The bounded root takes the second probability
to .4, so the endpoint log likelihood **falls** by $\log(.6/.7)$. The unconstrained
likelihood **rises** strictly since its initial derivative is positive and it is
strictly concave with a finite maximum. This disproves both the recorded objective's
identity and the asserted ascent of the clipped path. It does not prove how many S
decisions changed. The cap guarantees termination.

**Repair in X314 before study work.** Compute the bounded mechanism log likelihood at
the returned probabilities with the original response and weights on both clip paths.
Check the initial score's raw versus clipped meaning and identify proposal-only curvature
and epsilon errors as such or leave them unavailable. Check all consumers, including
armwise and missing-outcome traces. Use the final outcome step's objective under each
order with its own loss, scaling and mask. Recompute the joint trace and stall comparison
at the same state. Retain the existing score rules, cap, updates and bounds. Document
the likelihood as a progress diagnostic with no monotonicity guarantee. Pin both clip
paths, identity of already current finite free paths, both orders, a changed stall comparison, and agreement of the
closing trace with the returned state. Check the actual endpoint and the decision at
each round independently, including the witness above. Preserve prior score and support
failures.

This solver repair can change rounds, points and study evidence. Separate its review and
affected-study audit from the support change. Keep original versus repaired points in
the paired report. Require bitwise point and numerical inference identity with and
without the **support check on the same corrected solver**. If the baseline must remain
the original solver across both changes, resolve that scope conflict explicitly before
adopting a new exit. Updating the displayed trace alone while the old value still
drives stall leaves the defect open.

## Required checks after independent clearance

1. Pair S at 4,000, 8,000 and 16,000 on the exact same observations, folds, learners and
   seeds. Cross original and repaired stopping with auto and fixed $[.0001,.9999]$,
   using full fresh fits per bound. A truncation sweep leaves fit-time reductions fixed.
   The auto floors .00953, .00622 and .00408 straddle the low truth .0065
   (`utils/bounds.py:169–179`). The fixed pair is diagnostic. Verify inactivity,
   retain every exception, and never silently relabel that entire arm inactive.
2. For each round and closing step retain incoming and returned bounded probabilities,
   raw tilt, pinned fractions by true region, arm and membership, carried-fold clipping,
   weighted free-design rank and singular values, inner residual and restated (9),
   (8) and (10), their scales and absolute and relative verdicts, likelihood at proposal
   and endpoint, both stall decisions up to first divergence, iteration failures and
   post-closing verdicts. Distinguish unsolved inner $F$, denominator drift, refitting
   $r$, and stalled progress. A singular local derivative alone cannot prove infeasibility.
   For a frozen design, certify infeasibility if $P_n H^\top A$ is outside the image of
   the probability box under $v\mapsto P_nH^\top v$. An attainable box moment alone
   does not prove a finite tilt. Investigate attainable failures with an independent
   convex solve of the integral of $C(\operatorname{expit}(t))-A_i$ in each linear
   predictor, whose gradient is $-F$. Resolve reproducible root-finder defects here.
3. Save the centered covariance matrix of $(q-\hat\psi,S_8,-J_QS_9,-J_gS_{10})$
   stacked across arms and the raw means. Reconstruct EY1 and ATE variances including
   all cross terms, normalization and each target's leverage once. Partition centered
   products by region, arm and pin state. Compare paired changes in each contribution,
   counts, absolute coefficient norms, points and SEs, including draw 3 on any authorized
   development replay. Report the full population and contract × exit × convergence
   groups with denominators, coverage, bias, SD, mean, median and RMS SE/SD and tail
   counts. Use paired draw resampling for differences, retaining both targets. Separate
   a changed SD from a changed SE. Subgroup associations are descriptive.
4. Record the public contract and its actual witnesses independently of the warning
   threshold. Initial clipping, final margin and reduced probability margin are distinct.
   The margin rule is $10^{-4}$ of the interval width and includes near contact
   (`validation/drtmle.py:191,524–569,794–815,968–981`). Also record actual path
   clipping. An endpoint contract cannot exclude transient constraints. Check only
   applicable guards when explaining use, and keep the fit-wide contract separate
   from local attribution.
5. On eligible complete-arm reports preserve stronger statuses, reasons, score warnings
   and prior floors. Add a visible independent reason when the contract flags a bound,
   identifying the draw and affected stages, including near contact. For example,
   “The treatment probability or a reduced probability reached or approached its bound.
   The interval is experimental. Check the correction and score diagnostics.”
   Report any unsolved equation separately. Never let the largest concentration violation
   suppress the bound reason, or a bound alone assert concentration. Cover repeats,
   contrasts, retargeting, summaries, assessment and bands. The current single winning
   reason and generic sparse wording require explicit handling
   (`estimators/drtmle.py:896–939`, `estimators/_arm_leverage.py:816–886,904–943`,
   `_inference_status.py:1768–1795`). Report bound-only, concentration-only, both and
   neither. Bound warnings cannot earn credit for detecting concentration.
