# X314 bounded root remediation

Rev 2, 2026-12-24

Separate solver step after [objective repair](solver-scope.md) for both majors in
[mechanism review](mechanism-review.md). Library references use
`75d54bf86e0` under `src/cleverly/`. This is a change to the numerical solve
and evidence scope. The [hold](row.md) remains. No launch or library merge.

## When to intervene

Keep the original proposal and branch selection in
`fluctuation/mechanism.py:649–807`. Keep the objective repairs, valid plain
results, plain failures (including an explicit Newton cap), clipped warm roots
and verified hybrid roots exactly as returned. Do not polish an accepted root.
Distinct roots can give different carried predictions. Two exceptions apply.

1. On the clipped path, recover when neither warm nor hybrid proposal solves
   the bounded equation. Treat a nonfinite hybrid trial as unusable. Keep the
   last valid legacy endpoint for failure, preferring the finite hybrid result
   over the warm start. Local pinning says nothing about distant roots.
2. On the free path, intercept a reported success at the numerical-zero design
   shortcut (`fluctuation/iterative.py:1455–1466`) with an actual score above
   tolerance. Match the shortcut explicitly before filling its missing objective.
   Keep empty columns, zero mass, exact zeros and already solved tiny designs.
   For a free finite-objective success verify the returned Newton gradient
   per unit weight. A small coefficient step alone can be misleading with a
   large design. Preserve gradient-qualified results. For a false step success,
   recover locally under the two score tests below and also require the
   original gradient per unit weight to clear tol. Preserve explicit failures
   and their endpoints, clearing contradictory success on a gradient miss
   even with the singular Hessian flag. The divisors can differ. Leave shared
   Newton, linear, multinomial and IPSI code alone. Only the failed checks
   above supersede identity for the free solve.

Use the same guarded incoming logit $o$, fixed signed $H$, nonnegative solve
weights $w$, and $p=C(\operatorname{expit}(o+H\epsilon))$ throughout. With
$n$ all rows, compare the finite original
$F_j=\sum_i w_i H_{ij}(A_i-p_i)/n$ to the inner absolute `tol` in every
column. This is the clipped acceptance test and the check on the shortcut.
Do not divide by total weight or by the number of nonzero rows. Report
$s_j=\sum_i w_i |H_{ij}|/n$ unchanged
(`fluctuation/_score.py:133–172`). Track relative scores separately. The
inner equation freezes the incoming denominator. Restate (9) at the new
denominator, and again after refitting reductions. A small inner residual
does not establish final centering or an influence function at a kink.

## Recovery algorithm

Use ordinary double precision with finite checks and deterministic ordering.
Start recovery at zero to avoid extreme coordinates left by a failed hybrid.
On positive mass rows let $d_j=\max_i |H_{ij}|$. Set inactive columns
($d_j=0$) to coefficient zero, solve in $X_j=H_j/d_j$ with
$\theta_j=d_j\epsilon_j$, and restore original column order. Split only
disconnected column groups sharing no positive-weight row. Keep the full
sample divisor in each group. Positive common weight rescaling inside the
search is harmless if tracked in mapping residuals back. Target directional and coordinate residuals within tol after scaling
columns and normalizing weights to mean one, refining further where needed
to pass the original test. Never infer success from rescaled scores alone.
An original-unit tolerance translated through column and weight scales is
a refinement target. Rounding can leave the mapped dot product outside
that target at a valid root. Verify original scores directly whenever the
scaled criterion is met. Check the actual gradient per unit weight too when
recovering a false free step. Require all applicable tests. Check finite
tail knots near the plateau before expanding any genuinely unbounded bracket.

**Scalar and line solves.** From predictor $t$ in direction $v$, write
$b=Xv$. The directional score
$D(u)=\sum w_i b_i[A_i-C(\operatorname{expit}(t_i+ub_i))]/n$
is continuous and nonincreasing even for mixed signs. Its derivative off
kinks is minus a sum of weighted squares times free logistic variances.
Skip zero weights and zero slopes. For each remaining row order both
$(\operatorname{logit}(c)-t_i)/b_i$ for $c$ equal to the lower and upper
bounds. Beyond the outermost breakpoints the tails are constant. At positive
infinity use the upper probability for positive slopes and the lower for
negative slopes. Reverse at negative infinity. Thus a verified strict
same-sign pair of tails excludes a root along that line. Check cancellation
with accurate summation before making such a diagnosis.

Search from zero toward the sign of $D(0)$, crossing flat stretches. Test
breakpoint values including zero tails and kinks. Locate the first crossing
by binary search on sorted distinct breakpoints then safeguarded interpolation
with bisection inside the crossing interval. For a flat solution take the
nearest edge in the search direction. Evaluate actual probabilities at
candidates. When rounding obscures an edge try adjacent representable steps
and the plateau interior. Use finite expanding brackets if a remote breakpoint
overflows. Stop on verified residual, adjacent floats or a documented finite
budget covering the binary64 exponent range. A small step, large coefficient,
flat derivative or optimizer status alone gives no verdict.

**Coupled columns.** Minimize the convex integral in
[bound analysis](bound-analysis.md) jointly. For $L,U$ the bound logits
and $q=\operatorname{clip}(t,L,U)$, a primitive is

$$
B_i(t)=\operatorname{logaddexp}(0,q)-A_i q+
(\ell-A_i)\min(t-L,0)+(h-A_i)\max(t-U,0).
$$

Here $\ell,h$ are the probability limits. Use stable signed softplus for
the first two terms. The weighted mean gradient is $-X^T[w(A-p)]/n$.
Pinned rows still contribute. This objective is internal to recovery.
The recorded endpoint likelihood remains Bernoulli.

Use a positive definite inverse BFGS approximation starting at identity
with the directional solve above along descent directions. Reset to steepest
descent on lost descent or unreliable curvature, skipping unstable updates.
Normalize directions before bracketing. A strictly positive right tail in
a descent direction separates the target moment from the probability box
and rules out a joint root. A zero tail allows a finite plateau step.
Recheck the whole vector after each step. On stagnation use cyclic coordinate
line minimizations and restart, then polish on free rows with a rank-aware
least-squares Newton direction only if descending, again with line search.
Use bounded work, initially 100 BFGS iterations per active dimension and
20 restart sweeps with at most one polish per sweep. Keep these internal
limits separate from the existing Newton budget and outer caps. Verify
cost on infeasible cases. Do not drop dependent equations or invert a
singular free Hessian outright. No assumption of full rank, unique epsilon
or guaranteed numerical success is needed.

For a persistent miss independently check the weighted box moment by linear
feasibility with the original signed columns and verify any separating
direction against analytic tails. Independently minimize the primitive
from a different start using a trust region with the free-row Hessian and
analytic gradient. Check any candidate in the original equation. Box
membership alone is insufficient evidence of a numerical solution. Treat
uncertain cases as unresolved. A reproducible verified root missed by the
production path requires a regression and repair here before study work.

## Return and checks

Map back once. Recompute from original arrays, including zero-weight rows.
Require finite coefficients, valid predictions, scores and objective.
Reject a numerically invalid candidate. Keep the original clipped branch
bounded throughout, even if recovery finishes inside. For shortcut recovery
use free semantics if the new raw fit stays within bounds, bounded semantics
if any fitting row clips. Reapply the same epsilon to each carry on its own
guarded offset and design with that branch's clipping convention. Carry-only
contact never selects clipping. Carries never enter the solve or likelihood.

On verified recovery clear failure, refresh score and objective under the
branch convention and leave proposal curvature and coefficient SE unavailable.
Keep raw initial score, original scales and `n_iter` budget. Otherwise return
the retained valid endpoint with its actual score and likelihood and explicit
nonconvergence. Preserve the clipped pinned-share classifier (strictly above
1 percent), using `max_iter_reached` otherwise and for unsuccessful free
recovery. Refuse invalid endpoints as before. Correct global impossibility
and centering claims in mechanism documentation and tests. The failure name
describes the endpoint.

- First pin both exact review examples with bounds [.2,.8] and tol 1e-12.
  Assert (.8,.4) and (.5,.5) respectively, mapped epsilon, actual weighted
  residual, scale, failure, objective and a distinct carried design. Force
  hybrid to return the unchanged plateau in a separate regression so the
  test detects missing recovery across solver versions. Keep a real hybrid
  integration test without requiring a particular legacy exit.
- Make a joint witness from two independent copies of the plateau pair
  in separate columns. Complement response and propensity on copy two,
  multiply its two weights equally by three and mix columns by the invertible
  matrix with rows (1,2) and (1,-1). Expect (.8,.4,.2,.6). Scale one mixed
  column by 1e-9. Force hybrid to return the original plateau for this
  regression too. Verify entry into recovery before checking the four
  probabilities. For the real hybrid check its residual and preserve any
  already accepted iterate, which may differ in a weak direction. Check both original equations independently. Add duplicate
  and zero columns, sign reversal, zero-weight outliers, a plateau root,
  carry-only contact, an observation ceiling and a tiny free start whose
  solution clips. Include infeasible constant frequency below floor, a joint
  separating direction, nonfinite trials and forced exhaustion.
- Pin the [large-design failure](mechanism-review-2.md), with a constant
  column 1e12, unit weights, starting probabilities .3 and A = (0,1). A
  step below 1e-12 leaves a relative residual about .0263. Require a
  gradient-qualified root or explicit failure. Test the [rounded mapped
  score](numeric-review.md) on a finite plateau and a separating direction
  with no separating coordinate. Preserve tolerances in the original units.
- Pin bit identity and absence of recovery on accepted plain, warm and hybrid
  roots and unchanged explicit free failures. Keep existing failure controls.
  Verify armwise stride, concatenation and first failure, masked observation
  solves and fold replay. Record before and after targeted checks and commits
  in the review disposition. Repeat review in fresh context.

## Evidence affected

The objective-only exclusions for MAR and AdaptiveIPTW do not apply here. Reassess every
listed bounded consumer, including randomized missing portions of mixed
studies, mar-drtmle, multi-arm-mar-drtmle, adaptive-iptw, adaptive-iptw-pairing,
adaptive-iptw-regime-missing-crossfit and adaptive-iptw-repeats.
Treatment and observation routes in `estimators/targeting.py:1841–1852,
3018–3026,3091–3119` can change the next fit. Check delta including misses
with arm-specific weights. In `estimators/iptw.py:1633–1671` check the
production mechanism, epsilon sequence, bounded fold slabs, subsequent
regression, relative exit, failure and retargeting. Reconcile current registry
and indirect consumers before sign-off.

Separate objective-only movement from first root replacement and downstream
stopping changes. With warning disabled compare original, objective-only and
corrected paths on identical inputs through first divergence. Record changed
points, curves, inference, failures, eligibility, support, pairing and gate
margins. Require warning identity on the same corrected solver. Preserve
historical pilot and extension attribution. A counterexample alone establishes
no registered impact. Apply the linked rerun rule per affected cell including
false successes that could invalidate a verdict. Record standing movements in
Recorded before. Any needed probes or reruns await clearance and design review.
