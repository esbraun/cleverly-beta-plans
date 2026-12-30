# X380 plan for excessive standard errors after a projection fit

Rev 3, 2026-12-30. Third rule with [review amendments](independent-plan-review.md). The first two failed
([one](confirmation.md), [two](confirmation-2.md)). Rev 1 remains in plans at `76e3a297c3`.
The [third declaration](confirmation-3.md) and [single reading](results-3.md) are final.

**Decision.** Keep the estimate and the interval. Check how far the correction can move
the variance of *any contrast* of the fitted coefficients. When it exceeds a scalar
leverage benchmark by more than one working variance, mix the whole corrected curve
toward a conservative multiple of the first-order curve. This trades exact working
moments for protection against rare, enormous errors. No tuning by the user.

## 0. Sources read

All library locations refer to `3447345d2c14550a38615519bbf6ad4a63f2a50f`.
Paths below are relative to `src/cleverly/` unless otherwise marked.
P denotes `inference/_projection_leverage.py`, C `inference/cluster.py`, I `inference/influence.py`.

| Source | Use |
| --- | --- |
| `CLAUDE.md:22-48`, `docs/architecture-invariants.md:379-386,980-982` | saved results, mutations, deciding records and stacking |
| `docs/technical-reference/msm-projections.md:31-46,226-244,282-294` | existing target, derivative, residuals and stacking |
| `docs/technical-reference/inference.md:804-837,861-924,1048-1075,1082-1096`, `replicate-weights.md:61-66` in the same directory | scope, working moments, limitations and refits |
| P:1-43,429-443,513-570,1508-1556,1559-1777,2160-2178, C:2572-2636 | correction, working totals, covariance and deciding units |
| [X319](../../archive/closed/2026-12-25-X319.md), [X313](../../archive/closed/2026-12-29-X313.md), [X54](../X54/progress.md) | correction history, few-cluster evidence and pending registration |
| [Severity](rank.md), [feasibility](feasibility.md), [studies](studies.md) | scripts, law locators, costs and unavailable rows |

No published source was opened. No claim of a published correction or new limit theorem.
Section 2 derives the new statements. Existing estimator theory is a premise.

## 1. Scope

A user can get −.041 with SE 31.304 and interval [−88.20,88.12] for a risk coefficient.
Draw 33547, `k3_l2_censored_survival`, 12 unequal clusters, cross-fitted estimated
identity, `few_cluster_estimand_plugin`, `experimental`. [Reproduction](rank.md).
Two failures of the working approximation matter.

- A nonsymmetric score map can transfer a large residual into a coefficient nearly
  orthogonal to it. In draw 3532 its largest eigenvalue was 1.05 and its norm 494.
  Errors 42 and 56 times first order survived the second rule with zero capped share.
- The unit can also have almost all the pull in a direction. In 598 the largest
  eigenvalue was 468. The residual left by other units can dwarf its predicted SD.
  For a Bernoulli prediction b and an event, squared residual divided by working
  variance is (1−b)/b, about 100,000 at b = 1e−5. A prediction bound or a change in
  rounding can matter enormously. See [scope](scope.md) and [failure analysis](confirmation-2.md).

**S2.** Up to 5.4% of fits in the scope. Nineteen supplied errors above ten medians
in three designs of 2,000 at raw floors of 30/40/40 clusters, all experimental.
At 40 clusters the separation warning on draw 51468 said the last iterate was kept.
It did not flag the 61.12-fold error. Zero jumps among 17,889 supported intervals
in three further designs of 2,000 at 800 clusters. No activation in 600 point refits.
The panels had no supported readings at their raw floors. No general clearance of supported fits.

On 500 independent rows, 50 of 24,500 BlipProjection fits (0.2%) had an error
above ten medians, reaching 4,519 against .19 ([evidence](blip-evidence.md)).
At five folds in 3,000 draws, 47 activated, 16 jumps became zero, no interval
was lost and coverage moved by at most .0003.

Apply to every P:1559 call, including point treatment. No new refusal text, status,
label threshold, option or fit change. Existing interval rules can still withhold
or change a label when the variance changes. Keep the existing point estimate even then.
Exclude arm-only corrections, the separate structural nested mean correction
(`longitudinal/_structural_leverage.py:320`), nuisance training, target bounds, and
new floors. This is no cure for a large first-order error or a weakly identified target.

## 2. Theory and complete rule

### Target and first order

Keep the caller's target. For example a working mean solves
$E\sum_a h_a\phi_a(Q_a-m(\phi_a^T\beta))=0$, with $J=E\sum_a h_a m'_a\phi_a\phi_a^T$.
Use consistency, conditional exchangeability and positivity for the intervention and
observation laws at each history, the declared design and weights and nonsingular J.
With known design the point curve is J inverse times the sum of the observed
$h_A\phi_A(Y-Q_A)/g_A$ and the projection score inside that expectation.
For a contrast use its gradient. Retain the corresponding cell, node, hazard, score
or blip estimating equations of the caller. In P:1-17,300-352,2160-2178 the general
form is $X_i=J^{-1}\sum_k K_k U_{ki}^T\hat r_{ki}+f_i$, including offsets, free
pieces and the fixed addition. X here is the empirical first-order curve.

No extra remainder in the estimate. For example conditioning on W in the point
score replaces $\hat Q-Q$ by $(1-g/\hat g)(\hat Q-Q)$ in the error of its mean.
Linearization adds a quadratic link term for smooth nonlinear m and the usual
Jacobian and empirical-process terms. Existing stacked node remainders and rate
requirements stay. **No new linear remainder** from a regression on an estimated
index. No new H1, H2 or known-mechanism exception. Retain every upstream restriction
and withholding status, including reduced regressions. The change is to a variance only.

### What shrinkage to undo

Hold the designs, nuisance values, loadings and pulls fixed. For one solved piece
and fold let $S_g$ be the true unit score total, $V_g$ its working covariance,
$V=\sum_g V_g$, $L_g$ its loading on the total score in the fitted residual.
Unit scores are centred and independent in this calculation. Then
$\hat S_g=S_g-L_g\sum_h S_h$, so expansion gives
$W_g=V_g-L_gV_g-V_gL_g^T+L_gVL_g^T$.
For c put $d=K_k^T J^{-T}c$. Its one contribution before correction is
$d^T\hat S_g$. The scalar multiplier restoring its second moment is
$\sqrt{d^TV_gd/(d^TW_gd)}$ for a positive denominator. A zero denominator
cannot recover positive variance. Choosing that ratio separately for each c
generally gives no single curve linear in c. It can also diverge.

In one direction, write $p=V_g/V$, pull l. Then
$W_g/V=p-2lp+l^2=p(1-p)+(l-p)^2$. Hence the largest required variance
factor for fixed p is $1/(1-p)$, attained at l = p. In the deciding rule
(C:2617-2636), reciprocal df before rounding is
$\sum p_g^2+\sum_{g\ne h} u_gu_h$, $u_g=p_g^2/(1-p_g)$.
For df at least two each p is at most $1/\sqrt2$. Take
**$K=1/(1-1/\sqrt2)=3.41421356\ldots$**. This is a conservative benchmark.
Rounding, several pieces, distinct directions, losses, replicate df and folds need
not obey that scalar argument. K creates no new eligibility test.
In that scalar setting the fallback covers the correction factor for a shown
direction. Large cluster shares loosen the benchmark towards width because F
keeps the divisor 1/(1−s_g) that Y cancels.

### One decision in coefficient space

1. Call the current correction unchanged for one complete coefficient system. Call
   its result D and its curve Y. Include cluster factors, free and fixed parts and
   the final replicate map (P:1733-1761). Form X by P:2160 on exactly the same
   pieces, Jacobian, n and fixed term. No cluster factor or replicate map on X.
2. B and F are P:1764 applied to Y and X with the same cluster, centring and replicate
   arguments. T = `D.design.units.total(w) / n**2`. Use `w=None` without a form and
   `w=D.design.form.weight` otherwise. Use true-score working unit totals, including
   free and fixed parts, before dropping directions. Do not divide by the unit count.
3. Choose the **largest** $a\in[0,1]$ with $a(B-KF)\preceq T$.
   For a positive excess $c^T(B-KF)c$, a is at most the ratio of $c^TTc$ to that
   excess. Intersect over all contrasts. Thus the whole working variance of an
   unshrunk score is the allowance for unexplained excess. This allowance and the
   fallback are design choices checked below. They do not follow from unbiasedness.
4. At a = 1 return D itself. Otherwise report $Z=aY+(1-a)\sqrt K X$.
   Mix all columns, rows and additions together, including free and fixed parts.
   If `D.design.variance` exists replace it by P:1764 of Z. Keep every other
   design field. Use `Corrected(Z, design)`. Never match the replicate form again.
   One a per call, including one per split, per separate cause or per joint set of
   causes as the existing calls group them. Never recompute a on a requested subset.

The direct Y variance contribution scales as a² and vanishes far above the
benchmark, leaving the fallback. Using √a made no material difference in six
designs. Keep a.

**Numerics fixed by [guard.py](probes/guard.py).** For finite covariances scale H = B+F+T
by $s_i=\sqrt{\max(H_{ii},0)}$, replacing zero s by one. Diagonalize symmetrized
$H_{ij}/(s_i s_j)$ with `scipy.linalg.eigh`. Keep $d>10^{-12}\max(0,d_{max})$.
Let $U_{ij}=q_{ij}/(s_i\sqrt{d_j})$ on retained columns. Symmetrize
$A=U^T(B-KF)U$ and $R=U^TTU$. Return one for empty range or largest eigenvalue
of A at most 1e−12. Else take the largest `eigh(A,R,eigvals_only=True)` value e
and return `1/max(1,e)`. On `LinAlgError` of that solve bisect [0,1] 52 times.
Move the upper endpoint to mid if `eigvalsh(mid*A-R)[-1] > 1e-12`, otherwise move
the lower one. Return the lower endpoint. Keep existing invalid-variance handling
when a covariance is undefined, e.g. one mass-bearing cluster (C:275-287).
Return D there, an untested boundary outside the finite-input prototype.

### Guarantees and costs

Write Q for the common linear reporting transform, including scaling. For rows
it centres and divides by $\sqrt{n(n-1)}$. For clusters it totals, recentres by
mass, divides by one minus share and uses $\sqrt{(m-1)/m}/n$ on m read clusters.
Use the equivalent equal-mass formula. Replicate deviations are linear too
(C:1374-1432, `inference/replicate.py:322-338`). For zero mass the same excluded
units must have zero curves throughout (C:290-314). Then for every c,
$\|QZc\|^2\le a c^TBc+(1-a)K c^TFc\le c^T(KF+T)c$.
The first gap is $a(1-a)\|Q(Y-\sqrt K X)c\|^2$. Hence no readout can borrow
unbounded variance from a direction to which both its original and working
variance give little weight. A large T or F can still allow a large error.

Recoding by a nonsingular right map M takes X,Y to XM,YM and B,F,T to their
congruences. Substitution of Mc for c leaves the feasible interval for a identical.
Z transforms by M, including changes of units. This proof requires the same model,
score maps, unit masks and resolved range. If H has a null vector all three PSD
forms vanish on it, so whitening the quotient loses nothing in exact arithmetic.
Numerical rank changes are a real limitation (section 2a). The bound applies per system
before refit or repeated aggregation. Across systems with a common Q the triangle
inequality bounds the SE of a sum by the sum of the block bounds' square roots.

**Correct working covariance.** In the full-rank solved block let
$A_g=W_g^{1/2}(W_g^{-1/2}V_gW_g^{-1/2})^{1/2}W_g^{-1/2}$ (P:1508-1538).
Direct multiplication gives $A_gW_gA_g^T=V_g$. With uncorrelated blocks the
uncentred corrected score squares therefore sum in expectation to the true
variance before reporting factors. For replicate matrix L constant by unit,
independence gives target $\sum_g(LL^T)_{gg}V_g$ in coefficient units before
division by n². With E the expected corrected form, the same construction taking
E to that target proves the linear match (P:513-570,595-635). Row-varying
multipliers use unit means for that calculation only. Loss of rank, estimated
pulls, robust centring and correlated residuals already limit exactness.

The final expected square is exactly the expectation of
$a^2\|QYc\|^2+K(1-a)^2\|QXc\|^2+2a(1-a)\sqrt K\langle QYc,QXc\rangle$.
The random weight stays inside. Even a correct working covariance alone cannot
evaluate it. In particular a correct law can pay extra on an unrelated coefficient
(section 2a). Working df and the joint reference remain working approximations.

**Consistency.** For fixed dimension on a common estimable range assume a rate r
such that $r^2F\to_p\Sigma>0$ (consistent robust first-order variance at that
rate) and $r\|Q(Y-X)\|_F=o_p(1)$. This last condition is checkable as small
aggregate perturbation. For example, after normalizing the loaded fitted unit
scores, a uniformly vanishing correction in operator norm times bounded total
squared score norm suffices if the reporting operators are uniformly bounded
in that normalization. Require this across the fixed stack, including centring
factors and replicate matching. Indeed summing the squared perturbations bounds
them by the squared maximum times the sum of squares, then apply the operator bound
and triangle inequality. Small scalar leverage alone need not suffice.
Since $r\|QX\|_F=O_p(1)$, expansion and Cauchy–Schwarz give
$r^2(B-F)=o_p(1)$. Thus $r^2(B-KF)$ tends to the negative definite
$(1-K)\Sigma$. With probability tending to one a = 1 even without T.
So $r^2\operatorname{cov}_{reported}(Z)\to_p\Sigma$ and SE ratios converge
to one for fixed contrasts of positive limiting variance. No such claim at
fixed few clusters, unstable rank, or nonvanishing leverage.

## 2a. Four questions

**1. Can it work at all?** [Feasibility](feasibility.md) preceded the declaration.
On draw 5193 reaching .30 from 1.967 requires 6.56-fold reduction. Substituting
the true conditional score variance for the final observed innovation gave .01578,
the guard .03457. On 33547 main, first order, oracle and guard gave 31.3043,
.04672, .06381 and .08633. The oracle conditions on histories and generating
latent effects. Scored copies of the final event share one Bernoulli innovation,
so use $p(1-p)U^T11^TU$ with fixed loadings. Earlier pseudo-outcomes and fitted
projection residuals keep their working laws. No oracle for their joint fitted law.
See [oracle.py](probes/oracle.py) and the source locations in feasibility.

No correction lost up to .023960 coverage in the fresh comparison and the partial
oracle .049537. On used data, merely shrinking eigenvalues toward first order lost
up to .0218. Replacing the joint variance by unrelated marginal corrections would
leave no consistent contrast readout. Withholding, relabelling and refusing are
unnecessary given the results of the first choice below.

**2. Where can it act?** Test numbers refer to section 4. Every entry preserves
the upstream decision to compute a correction.

| Route | Disposition |
| --- | --- |
| Point working fits, continuous dose, conditional difference and log ratio, CDE, DR corrections, assessed scores | covered T4, T5, T8, including free pieces |
| Iterated means, survival, competing causes, hazards, SDR, IPSI and blips | covered T4–T6, T8 |
| Rows, unequal clusters, sampling and zero weights, whole and split clusters, pooled or fold-specific equations and repeats | covered T2–T6 |
| Replicate linearization, cluster jackknife and replicate refit where offered, saved copies, later contrasts and bands | covered T3, T5–T7 |
| Empty cells, silent cells, singularities, last iterate with warning | covered T2, T4, T8 where a curve exists |
| Fits already refused, skipped corrections, failed fits, unsupported compositions and percentile bootstrap | untouched T8, no new route in |
| Structural nested means, arm-only fit and its reference | untouched T1, T8 |

**3. What is hardest?** Three attacks in [feasibility](feasibility.md).

- Concentrated leverage and tiny working spread elsewhere. At feature noise .01,
  contrast (1,.5), main → guarded SE on rows 3.790 → .195, clusters 3.724 → .0647,
  crossed folds 3.740 → .0639, JK1 3.214 → .0555. Diagnostic df near one. Recoding
  and unit changes moved the normalized curve or fraction by at most 2.4e−9.
- A correct working law, eight independent signs. A disjoint, reportable coefficient
  with df 3 sees no extreme unit. Nonetheless 64/256 draws activate and its expected
  uncentred square sum rises from .250000 to .307444. Shared protection costs width.
- $B=\mathrm{diag}(1,6),F=T=I$. Recode by columns (1,0),(1,e).
  With e = 1e−4 the weight moves by 7.8e−9. At 1e−7 the second direction falls
  below the numerical rank cut, giving 1 instead of .38673. This matrix example
  marks the limit of numerical invariance. Rotations with axis rescaling over
  seven orders on 600 resolved systems moved a by at most 6.7e−16.

In six further designs 10–54% activated (1–2% in separate checks at 11 and
30 clusters). In five designs other coefficients then had median SE ratios
1.31–1.38, reaching about 1.9, with .5–1.2% misses versus 2.3–3.1%.
Outside the declared test, 5% joint Wald rejections at truth in 3,118 fits fell
from 100 to 88 for two slopes and 134 to 101 for all slopes.

**4. What stops it?** Any fresh miss ends this rule. Do not tune on the reading.
Also stop the build for an unexplained disagreement on a resolved recoding,
a newly lost ordinary interval, estimate or supported label, a required unsupported
theorem, a contradicted registered gate outside the pending repair or an open
blocker after the second challenge. Bring numbers and the least disruptive options
to the owner. No automatic downgrade.

**Frozen result.** See [declaration](confirmation-3.md), [log](progress.md) and
[full tables](results-3.md). The limits in order are at most .005 coverage loss
per term, 1% of supplied intervals lost per design, zero identity errors above
ten medians and no increase over thirty. No first-order exception needed.
Each design had 4,000 draws. Medians include diagnostic errors. Guard coverage
uses retained intervals, main coverage all supplied. Compare actual refitted
critical values, holding main's eligibility and critical values for diagnostics.

| Design number | Fits | a < 1 | Least coverage change | Lost / main | >10 main → guard | >30 main → guard | Guard max / median |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 4000 | 55 | −.000014 | 1 / 19064 | 2 → 0 | 0 → 0 | 5.857 |
| 2 | 3931 | 958 | +.001937 | 9 / 16555 | 82 → 4 | 32 → 0 | 15.278 |
| 3 | 3078 | 699 | +.000673 | 5 / 17825 | 247 → 0 | 105 → 0 | 3.610 |
| 4 | 3133 | 223 | −.000321 | 0 / 37457 | 78 → 0 | 23 → 0 | 3.422 |
| 5 | 3087 | 434 | 0 | 1 / 36266 | 140 → 0 | 29 → 0 | 5.306 |
| 6 | 3080 | 415 | −.000657 | 1 / 36361 | 102 → 0 | 28 → 0 | 5.614 |
| 7 | 4000 | 22 | 0 | 0 / 15720 | 0 → 0 | 0 → 0 | 4.715 |
| 8 | 4000 | 14 | 0 | 0 / 15676 | 0 → 0 | 0 → 0 | 4.732 |

All pass. The guard acted on 2,820 of 28,309 corrected fits in these stress
designs. Of 194,924 supplied intervals, 17 were lost. The four remaining jumps
are log-link. RMS SE / empirical SD still reaches 1.296. No new support claim.

## 3. Code

- In P:1559-1761 extract `_linear_correct` verbatim with its signature. Retain
  `correct` and all its keywords as the wrapper implementing section 2. Add private
  `_guard_fraction(B,F,T)` and `_guard_curve`. Reuse P:429,1764,2160. No new
  persistent arrays. Keep `_unit_roots` and its other caller intact.
- P:1215-1244,1263-1302 and I:7206-7245 keep passing the output through. Store the
  mean shift from the actual first-order curve in the score offset as now. At
  `effect_curves.py:2787-2889` keep the full risk-difference and calibration block.
  No per-term calls. Preserve the pieces and sharing in `longitudinal/msm.py:911-928,1209-1268,1585-1599`,
  `longitudinal/hazard.py:4788,6209`, `longitudinal/blip.py:895`.
- P:815-891,916-960 retain deciding, unread, lost and silent tests. Silent share
  uses missing / (missing + reported) with the new denominator, labels above .01
  and withholds above .10 (`inference/_silent_outcomes.py:52-53,370`). Retain
  unestimable share > .01 separately. Recompute existing curve-dependent reference
  and status (C:2518-2570, I:973-989,1047-1104,1294,3617-3696). No clipping df.
- Keep refit estimates and first-order curves via `keeping`, including guarded
  linearized diagnostics on replicate refits (P:1263-1281, `longitudinal/estimator.py:7546-7555`).
  Use Z for ordinary covariance, band scores and gradients (C:1374-1477, P:963-1009,
  `inference/results.py:1216-1264`). Joint Wald uses that covariance. The reference
  simulation still uses the original design law (`inference/_joint_reference.py:314-355`).
  Preserve split-wise combinations before existing median aggregation
  (`inference/results.py:1651-1687`). Saved results carry their existing curves.
- Keep the blocked construction. Reuse temporaries only after the linear stage
  releases them. Account for the extra first-order and mixture buffers, covariance
  and eigensolve scratch and the largest reporting workspace as a separate peak
  in `estimators/_memory.py:254-283,316-366,611-632,765-830`. No n by n matrix
  or new per-unit p by p array. Additional guard algebra O(p³) beside the existing
  curve and covariance passes. Update the docstrings at P:1-43,513-536,1559-1602.

## 4. Tests

In `tests/unit/` use deterministic fitted residuals and explicit reporting matrices.
Check activation in tests that claim to exercise it. Keep old inactive expectations.

| ID | Witness | What must fail |
| --- | --- | --- |
| T1 | Keep the impulse/residual-maker and replicate moment oracles on `_linear_correct` at 1e−10 (`test_projection_leverage.py:121-198`, `test_replicate_projection_leverage.py:190-221`). Enumerate [all 256](probes/exact.py) on final `correct`. | Reversing a root, omitting a cross term, treating the final map as linear or returning X |
| T2 | [bounds3.py](probes/bounds3.py), B all 3, F=T=I gives .3867295402 though neither diagonal triggers. Both sides of equality ±1e−7, singular T, null common range, explicit rotations and scales. | Diagonal tests, wrong sign, squared a in the inequality, no bisection or lost range |
| T3 | [attack.py](probes/attack.py), direct totals for zero-mass units, nonuniform weights, fold crossing and row permutation. Compare all columns, df, offsets and c=(1,.5). | Summing fold roots as independent clusters, factor twice, wrong n or changing a with units |
| T4 | Independent rows, BlipProjection draw 227 (two folds, split 1), and clustered draws 33547, 5193 and 33467. On 33467 actual limits [−.46266,.38504] differ from fixed-critical [−.44657,.36895]. Include two causes and a hazard block with nonzero cross-covariance. | Missing last score or a cause, stale reference, per-cause split of a joint solve, changed value |
| T5 | Nonzero fixed, free and solved terms on stacked point/dose, conditional and calibration, SDR, IPSI and blip fixtures. Hand-combine Z through a cancelling gradient, curve point, covariance, multiplier draw and Wald statistic. | Unscaled additions, wrong loading or mask, re-guarding a subset, lost score shift |
| T6 | JK1, JKn, BRR, bootstrap weights, unequal scales, zero factor and varying multipliers. Independently sum replicate deviations. Jackknife and refit preserve estimates and X, diagnostic covariance uses Z. | Omitting form weights in T, using unit means in B or F, re-matching Z, guard on a refitted variance |
| T7 | Two splits, one active. Save and load a public fit. Compute a derived contrast before pooling and after reload. Check results, support, stored curves and band. | Guard after pooling, median of coefficients first, rebuilding the guard on load |
| T8 | Empty levels, constant leading group with silent share on both sides and at .01/.10, all-one outcome, dropped directions, one positive cluster, separated last iterate, refusal and nonconvergence. Preserve status precedence and warning classes. | Stale denominator, inclusive comparisons, lost masks or manufacturing an interval |
| T9 | Check projection and blip memory forecasts with large p and small blocks. Validate seeded ordinary fits and paired active public snapshots against the frozen prototype. | Uncharged buffer, retained copy, calling only on clusters or only on panels |

Prototype results in [feasibility](feasibility.md). One of 129 leverage tests fails
on the whole map (.01516 relative error in weighted clustered folds). It applies
the residual maker *after* mapping impulses. T1 preserves that test on its actual
linear subject, plus a separate nonlinear oracle. Another 436 tests passed.
Run the full unit and design suites, including deciding outputs, silent outcomes,
replicate fits, band support, joint reference and saved results.

## 5. Studies

[Counts, missing files, dispositions and timed smoke](studies.md) are part of this
plan. Three studies moved in paired samples. The two thin studies and the point
floor study stand. No sampled change in a gated thin target, no loss or label
change in 2,618 point refits and no projected failed verdict there. Preserve all
other registered verdicts per `docs/development/method-benchmarking.md:681-690`.
Record moved evidence as predating X380. No new study, claim or support upgrade.

X310 registers its two-fold study first. Its BlipProjection cells read these
errors. Add the Recorded before row and evidence note if present at build time.

**Rerun only `few-cluster-longitudinal-msm`**, already pending in
`tests/canonical/reruns-pending.md:30`. The gate uses the very errors at issue.
Cover the union of both X54 runs, including every floor-bearing count they read,
with the unchanged registration. Reconcile the 4,738 timing entries against the
reported 4,680 actual configurations before launch. Use X54's existing exclusions.

- Panel laws and regimens as `tests/studies/clustered_panel_laws.py:60-68,331-404`
  and `few_cluster_longitudinal_msm.py:56-86,220-286` there. Equal 40 or unequal
  10–70 rows per cluster, including step keys. J = 6–20 in sample or 4–20
  cross-fitted, plus 30 and 39, restricted to registered rerun keys. Three links,
  known and estimated mechanisms where declared. Retain the 8,000-draw primary.
- Same shipped t versus paired IID t control for ignored dependence, no new
  external comparator. Keep the registered sizing, power and multiplicity
  (`tests/studies/few_cluster_sequential.py:1-28,47-67,388`). Looks 1,000, 2,000,
  3,000, 5,000, 8,000. All-draw coverage .90, standardized bias ±.25, licensed
  control ratio .80, shown ratio ceiling 1.20, lost share .01. Heavy tails wait
  for the final pass. A red count cannot support a floor. Record every miss,
  diagnose on paired draws, keep raised floors until the owning review clears
  them. Never discard a jump or rerun for a better reading.
- Two earlier runs took 390 + 291 = 681 CPU-hours with early stopping.
  Expect about 700 and reserve 850. Wait for one main with X380, X353 and X385
  and share X385's queue. The owner decides whether to run the twelve designs
  left at 40 (552 hours, versus 81 remeasured and 48 continuous).

## 6. Plots and assessment

No new result class, fitted method, engine, target, estimand, option or support key.
No `KINDS` or plot-matrix entry. Capability of every plot, refutation, validation
and sensitivity operation stays as shipped. Numeric consumers of a curve, interval,
band, p-value or status must use the new stored result. Exercise T5 and T7 plus
`test_projection_composition_operations.py` and `test_projection_refutations.py`.
No new exemption or refusal.

## 7. Docs

Update `docs/technical-reference/inference.md:804-924,1048-1096` and
`replicate-weights.md:61-66` in that directory. Distinguish linear working moments
from final robust inference, give the bound and counterexample, describe silent
shares, df, joint tests, numerical rank and possible residual jumps. In
`msm-projections.md:43-46,88-89` distinguish the estimating curve from reported
uncertainty. Keep the user responsible for choosing and checking nuisances.
Add X380 to `tests/canonical/recorded-before.md` and the Recorded before notes
of `docs/technical-reference/method-evidence/{projection-thin-cells,few-cluster-point-estimands}.md`
and any other study shown to move. X54 updates `few-cluster-longitudinal-msm.md`
on registration. No X380 entry to remove from `docs/roadmap.md`.

## 8. Order of work and dependencies

The selection record was pushed with the results. The earlier declaration
contains the complete rule and limits. Build on fcae02df with X345's silent
outcomes, where the reviewed prototype ran unchanged. Include the width and
miss rates from section 2a beside the small example in the docs. Check findings and repeat for a
changed rule. Build T1–T3 and the wrapper, then T4–T9, evidence notes and docs.
Review the finished change independently before study launch. After merge X54
reconciles keys, reruns and repeats its registration reviews under its existing
hold. Coordinate silent-status tests with X345. No change to X319's thresholds,
X336's matching equations, X337's prediction bounds or X343's precedence.

## 9. Open questions

- **Pay extra width on an orthogonal coefficient?** Yes, retain one equivariant
  joint curve. Disclose the .2500 → .3074 example and forgo exact unbiasedness.
- **Clear a count by short replay?** No. Use all pending X54 configurations.
  Keep S2 unless a supported jump is demonstrated.
