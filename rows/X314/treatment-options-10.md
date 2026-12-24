# X314 treatment options after the third independent review

Static proposal for findings 1 and 3, including the interaction with 2. This is an
estimator change for complete discrete DR-TMLE with the Q guard only. The
[hold](row.md) stays. No launches, replays, new fit readings or shared-route changes.
The review and its probe at plans `97d9c1a6c03d:rows/X314/` are the source of the
diagnostic observations below. The library anchors are under `src/cleverly/` at
`codex/x314-treatment` @ a0e7ec11fe2.

## Decision to test

Keep the current free logistic fit as the **proposal**. Restrict each row's
cumulative odds relative to its own entry, intersect with any explicit bounds,
then maximize the actual treatment likelihood on the segment to the projected
proposal. Use the same recipe in closing and on every carry. A segment optimum
is a legitimate partial update. Only the original equations decide final
convergence. Keep a separate failure for an invalid solver result.

### Why two kinds of bounds matter

* The [traces](frozen-traces.md) show a failure of the clipped equation. At
  8,000 the old .00622 floor is close to the true .0065 in 70% of S. At
  4,000 the old floor is about .00953, above that truth. A fitted entry can be
  clipped before even the first tilt. A pinned deficit can force the score to
  balance on other rows. On 7 and 44 exact roots displaced whole blocks.
  On 35 an unsuccessful endpoint came first. A more accurate clipped solver
  cannot change the fitted values at an exact root, and vetoing only failures
  misses 44. Loose bounds and the free proposal remove this particular obstacle
  on the selected examples. They give no general safeguard.
* In the third review the free route lost 69/200 ordinary M2000 fits and
  102/200 M1000 fits. The M2000 loose comparator returned all fits but had
  12 unusually large ATE SEs. With a negative contribution to a logit tilt
  proportional to 1/g, lowering g increases the next feedback, even on a
  training row absent from the solve. A one-time floor or a maximum per-step
  change leaves repeated movement uncontrolled. A veto after an extreme
  prediction has already formed is costly.

## Fixed cumulative envelope

Use [the entry rule](targeting-repair.md#resolve-the-rule-before-the-first-reduction).
Freeze a separate effective entry b on each required row of each population
before the prime. Automatic treatment starts at the valid raw interior value.
Explicit treatment starts at the projection to the requested pair. Keep the
separate gr1 rule and reference auto pair. Preserve raw predictions, declaration
checks, repeat and fold isolation and the distinction between projection and
targeting. Do not silently rescue unsafe entry.

For a scalar carrier (upper arm in the binary complement case, each individual
indicator otherwise) fix the interval

$$
 B_i = [ b_i/(3-2 b_i),\ 3 b_i/(1+2 b_i) ] \cap E ,
$$

where E is the requested explicit pair, or the full probability interval for
auto. This is the intersection of the contract with entry log odds plus or
minus log 3. It contains b. Use it through all refits and closing. Enforce the
existing numerical zone independently. Round interval endpoints inward, checking
the stored carrier and its actually formed complement against their respective
entries. Preserve identity exactly. Do not nudge the input of a later score.
Use directed enclosures with exact dyadic cross-products near a boundary.

The factor three comes directly from the existing gross-displacement witness.
It is an engineering restriction, with no calibration interpretation. For odds
ratio c in [1/3,3], the probability ratio is c/(1-b+cb), and the complement
ratio is 1/(1-b+cb). Both lie in [1/3,3], as do their reciprocals. Thus

* every working inverse is at most three times its entry inverse, even on a
  single held-out row. For b=.041 the admissible lower endpoint is about .0141.
  For b=.0065 it is about .00218. These are consequences of the same rule.
* Every positive-mass weighted group, including an unknown region, has R in
  [1/3,3]. For fixed nonnegative weights K stays within those factors of its
  own entry K, with zero preserved. This does **not** imply K near one or
  control an already bad entry. A group R failure now signals an implementation
  inconsistency. Retain the path and exact checks as invariants, including tiny
  groups. No testing of a noisy subgroup ratio, count minimum or lead-in study
  to choose one is needed. The R gate in the frozen study consequently checks
  implementation. K, scores, boundary activity, movement within the envelope,
  SE tails, paired availability and calibration still need empirical checks.

Record raw proposed increments, projection distances, which wall was active,
the realized step and cumulative extrema. Drop the veto on a large **proposed**
increment on a clipped row. No extrapolated logit, including one on a carry,
is ever stored for a later offset. Actual cumulative log odds remain within
log 3 of entry and consecutive log odds within twice that. Treat a nonfinite
coefficient, increment or required endpoint as a hard error. Neither a huge
finite raw overshoot nor contact alone determines failure.

## One update on production

Work per positive-weight indicator and stratum block. Let p be the current
carrier, x its logit and H the usual current fixed design. For binary treatment
use the original signed columns $(-r_0/(1-p),r_1/p)$, with the usual basis and
stratum multipliers. Keep zero-mass blocks unchanged.

1. Obtain the free logistic coefficient e with the current certified free
   solver on **both** routes. Keep exact-span and conditioning checks,
   original-unit minimum norm, independent mapped gradient and projected
   residual checks, strict margin against separation and the original full
   layout score check on the free proposal. Use the free solver's continuing
   Newton iterations through its joint convergence test. This also bypasses
   the premature numeric root exit in finding 2. A failed free solve or a
   free production root in the numerical exclusion zone aborts the transaction.
   A carry needs only a finite raw logit before projection and an admissible
   stored result. This design still depends on existence and numerical
   resolution of a free root. Check these losses in the early probe.
2. If the free proposal equals p on the whole block, take scale 0, including
   for a bitwise tie after rounding. Otherwise if it is inside every production
   interval, take it unchanged with scale 1. In all other cases set z to the
   componentwise projection of x+He on
   logit(B), and d=z-x. Maximize over $0\le t\le1$ the weighted Bernoulli
   log likelihood for logits x+td. This direction is fixed **after** projection.
   There is no second solution of the clipped equation. In particular
   $\operatorname{clip}(x+tHe)$ generally defines a different path.
3. Write $s(t)=\operatorname{expit}(x+td)$ and
   $D(t)=\sum_i w_i d_i(A_i-s_i(t))$. Its derivative is
   $-\sum_i w_i d_i^2 s_i(t)(1-s_i(t))$. Choose t=0 if d vanishes or
   D(0) is nonpositive, t=1 if D(0)>0 and D(1) is nonnegative, otherwise
   bisect the unique interior zero. A zero step is an explicit segment stop.
   Use p and the stored projected endpoint exactly at 0 and 1. Preserve
   unchanged rows at all t. For the interior, use stable logits and enforce
   the segment endpoints against roundoff. Resolve signs using the stored
   predictions and compensated sums with exact fallback. Recheck the scalar
   optimality condition at the stored result, using the one-sided inequality
   at each endpoint and $|D|\le128\epsilon\sum_i w_i|d_i|$ for an interior
   root with binary64 machine epsilon. Allow at most 64 bisections, failing
   on an unresolved check.
4. Recheck the actual objective and identity with the [existing numerical
   slack](targeting-repair.md#search-and-acceptance) per block. In exact
   arithmetic the segment gain is
   $\sum_i w_i\mathrm{KL}(s_i(t)\Vert p_i)+tD(t)$,
   nonnegative in all three cases. Use actual stored changes in log odds for
   the numerical identity. Rebuild the full fixed-design residual on the
   **actual** endpoint regardless of step type. A segment check proves
   optimality only along this segment. It does not imply a full score root,
   full-box stationarity or convergence of the alternation.
5. Apply the production pair (e,t) by block on each carry's own current x,
   H and frozen B. Project on that row first, then interpolate by production t,
   including when production used t=1 with no projection. No production choice
   sees carried endpoints, labels or likelihoods. No training slab moves
   in closing. Keep the existing evaluation-only failure isolation.

The [two-group examples](targeting-options.md) illustrate the boundary
decision. With the explicit .01 floor both free coefficients on the single
active column are negative, since the score at zero is proportional to
$-.005+.006c/.011<0$ for either specified c. Projection fixes the first
group and raises the second. Thus D(0) is negative, the accepted step is
identity and the original treatment score remains unsolved. No subsequent
frozen repetition can make that identity a root. Under auto the first
group's free result is between .005 and .01, and the second group's logit
increase is below $(c/.011)\log( .01\cdot.995/(.005\cdot.99))<\log3$.
The first automatic step is unchanged from the free solution.

## Reporting and scope of inference

Preserve [transactions](targeting-repair.md#cumulative-gate-and-transaction)
and the outer order and cap. Distinguish a certified proposal, an accepted
segment, a fixed-score root, the restated scores after moving g and after
refitting, and final convergence. Report segment stops, including t=0,
separately. A valid partial step may proceed through the usual next refit or
closing. Keep tolerance precedence and the joint objective plus worst-score
stall rule. Keep the closing relative test and cap and original final relative
or absolute rulers, declared stopping options and failure/warning logic.
When the full equation misses, return the guarded fit with those diagnostics
and existing restrictions. Never upgrade its status using a projected
gradient, a small step, or the free proposal's score. Track nonconvergence
and unsolved scores on all keys, separately from hard losses. Any actual
failed solve, invalid state or failed objective check still aborts with the
existing structured withholding.

Use the single current g throughout prime and later (8), (9), reductions and
the final uncentered correction. Keep the observed-arm qr regression on g,
signed gr2 target I/g−1, the bivariate (q,g) index and separately bounded
u=gr1. With the appropriate active guards the complete equal-weight arm
curve before empirical recentering is

$$
 q-P_n q + I(1/g-J_g b_g)(Y-q)-J_Q r(I/g-1).
$$

Here $b_g=\widehat{gr2}/u$ or $1/g-1/u$ respectively. Keep fit-time targets
for fitted regressions frozen in closing while rebuilding terms that depend
directly on g. Preserve the actual joint arm covariance, existing projection,
weighting, contrasts and stronger restrictions. No replacement by the segment
direction in the reported curve. Any residual mean is still there before
centering. A bound on inverse growth relative to entry gives neither absolute
overlap nor the remainder, fitted moment, empirical process or solve conditions
of [plan §2](plan.md#2-derivation-and-choice). No new interval guarantee.

## Early implementation and alternatives

* In `estimators/_treatment_policy.py:27–74` version the recipe, and in
  `estimators/_treatment_dispatch.py:38–218` freeze the per-population
  intervals alongside each path. Pass them through
  `fluctuation/_treatment_fit.py:50–245`. Reuse the full space and free
  certificate in `fluctuation/_treatment_step.py:152–280`. Validate the
  proposal separately from the realized step. Move the old assembly test to
  the free proposal, retaining independent actual score reconstruction and
  finiteness checks. Keep a separate typed segment-valid result, including
  block scales, for local dispatch and `estimators/_treatment_transaction.py:169–208,247–257`.
  Avoid a global relaxation of `decision` or a fabricated converged bit.
  Replay requires e **and** t and the entry vintage. Audit the outer and
  closing reads at `estimators/targeting.py:2453–2483,2804–2832,2928–2978,3836–3967`.
* Pin the two groups, an interior scalar segment optimum, a zero step with
  nonzero score, carry-only projection, different block scales, moving back
  from a wall, tiny groups, entry near the numerical zone, saturation of an
  unused carry proposal, and rank, separator and objective failures. Validate
  independently on the reviewer's ordinary and canonical pairs and both S
  panels only after authorization. No switching methods by panel or result.
* A single free direction with a **global** step limited by the first row
  hitting a wall lets one high-leverage row stop the entire block. Optimizing
  coefficients subject to all row inequalities can likewise lose all motion
  when one scalar column is pinned. The projected segment allows other rows
  to move, at the price of departing from the original linear logit submodel.
  Its boundary stop can still leave substantial residuals. A Newton direction
  alone would remove dependence on a finite free MLE but changes the interior
  iteration and would need its own separation and accuracy decisions.
* Flooring only H, only the reported inverse or only the outcome weight
  disconnects the equations. Flooring g throughout with the old automatic
  level reintroduces the S entry problem. Making ratio vetoes conditional on
  a count does nothing to bound the individual inverse. The envelope addresses
  both failure mechanisms directly, while deliberately restricting corrections
  of badly misspecified entries. Even a constant .1 entry with empirical .5
  cannot reach that intercept root. Measure that cost through actual scores
  and paired performance before deciding whether this choice is usable.
