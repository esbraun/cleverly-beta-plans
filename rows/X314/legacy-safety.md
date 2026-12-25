# X314 outcome failures on shared routes
Rev 3, 2026-12-24

[B2](route-audit.md#b2-an-exhausted-outcome-solve-can-disappear-in-the-next-round)
at library `066b8519f64`. Paths below start in `src/cleverly/` unless specified.
This is a static analysis and a prospective repair. No launch or verdict follows.

## Match the inner outcome solve to the returned score

[Fourth review](independent-plan-review-4.md), findings 2 and 4, at library
`68579f9b8f07`. Repair the stopping mismatch before acceptance. In ordinary
key 165 at n = 2,000, (10) stops at about 9.66e−13 against a column limit
of 9.52e−13. Repeating with the same absolute threshold accepts zero again.
The review's fixed 1e−15 probe was diagnostic only.

**Scope.** Thread a private opt-in through `estimators/targeting.py`
`solve_submodel`, `_solve_submodel` and `_solve_submodel_ruled` to the two
Newton calls in `fluctuation/iterative.py:743,896`. Set it for these outcome
calls only, independent of warnings, transaction presence and treatment policy.

* `_solve_reduction_outcome` (1999), including prime, both orders, either
  single guard, composite and separate missing outcomes and single or joint
  closing (2497, 2552, 2579, 2627, 2653, 3092, 3981, 4047).
* Initial and subsequent solves of `solve_with_mechanism` (1182, 1198)
  and `solve_with_projection` (1009, 1027).

Activate only for iterative logistic, no step bound, relative stopping,
last or best. Preserve the public default and the plain single solve including
empty guard and known tilt. Leave declared stopping rules, bounded walks,
one-step and linear fits, other users of the Newton kernel, CTMLE, pooled,
Riesz, longitudinal and the specialized `fluctuation/_stacked.py` solver
unchanged. Joint DR closing stacks columns in the ordinary outcome solver.
The [missing mechanism repair](missing-safety.md) has its own certificate.

**Units.** For each design and fitting split use the existing `score_scale`
on scoring columns H and original weights w. Thus s_j is the sum of
|w_i H_ij| on observed rows divided by full split size n. Let M be
`fit_weights[mask].sum()` after `fitting_form`, including any attached
scale or target weighting. The two forms have the same weighted columns
(`fluctuation/submodel.py:201–210,1673–1677`). Newton divides its gradient
by M, so its column scales are s_j n/M. Carries contribute neither rows
nor mass. For positive M and positive scales use

```
inner_tol = min(1e-12, tol, tol * min(s_j for s_j > 0) * n / M)
```

This keeps any tighter original cap and in the usual M = n case gives
the review's rule at default tol. In exact arithmetic at the Newton
prediction, |gradient_j|/M ≤ inner_tol implies |score_j| ≤ tol s_j for
each active column. Compute the product and ratio with safe scaling.
Never round an underflowed threshold up to a positive floor. Preserve
the actual post-update score check including shrinkage and the existing
denominator floor. It alone judges relative convergence.

Exclude exact zero columns from the minimum and keep their zero updates.
Allow identity for empty support only after verifying exact zero weighted
design, zero scores and valid inputs, including the existing objective
handling for a skipped solve. Never divide by zero. Reject invalid mass,
nonfinite scales or inconsistent zero support. A nonzero weighted column
whose scale underflows needs a zero absolute bar or explicit failure.
Replace the approximate `allclose` zero-design shortcuts for opted-in
Newton and its skipped-objective check (iterative.py:1461 and
targeting.py:2005–2014) with exact checks.

**Retries.** Apply the same tighter bound at entry and on every internal
restart at the current offset. In opted-in Newton a small coefficient
step alone cannot certify a root (1507). Recheck the gradient and continue
if needed within the existing budget. After applying the accepted step,
recompute the actual score before any small-step exit (758, 922). If it
misses and predictions changed, continue within the original fluctuation
budget even for a tiny step. An unchanged state with the same failed score
can stop as a failure. Preserve backtracking, failure detail, best-iterate
selection, carry alignment and all returned checks. No second call from
the coupled driver after a rejected return.

## Availability before further fixtures

Pair each route's first 40 registered draws (0–39) against `e8935ffeb594`
on identical data, folds and settings. Require **zero newly lost fits per
route**, including dependent outputs and inference previously available.
Record paired keys, exits, first rejected component and reasons. Gains
cannot offset losses. Stop on any loss before expanding that route's
fixtures. For the narrow repeat use all nine [route probe](route_probe.py)
kinds separately and ordinary automatic keys 15 (1,000) and 165 (2,000)
from [fit probe](fit_probe.py). Inspect actual availability beyond the
probe's first point. Apply the same gate to incremental and log-ratio
registrations before their own fixtures. Missing coverage stays pending.
These are diagnostic checks, separate from frozen acceptance and studies.

Pin both ordinary keys, especially the failing (10) column at 165. Require
an actual passing returned score and preserved fit. Test mixed and all-zero
columns, tiny nonzero designs, masked and rescaled weights with M above
and below n, attached fitting forms, target weighting, a tiny Newton step
with outstanding gradient, a zero restart, last/best and exhausted budgets.
Spy on the opt-in and tolerance at every restart and on unchanged controls.

## Two reproducible designs

Use equal weights, complete balanced binary arms, no strata, constant primary
predictions .5 for outcome and estimated treatment, pooled iterative logistic
targeting, `target_weights=False`, relative `tol=1e-10`, `max_iter=1`,
`step_search=True`. Repeat blocks of four per arm with both labels present,
preserving balance within every fitting split. Supply constant primary learners
explicitly. Disable plain propensity calibration for the empty-guard comparison.

* For the two arm means take response fractions .5 and .75, `step_bound=.35`.
  The only active coordinate has observed covariate 2 on arm one. With
  `guard=("g",)` and univariate intercept-mean reductions, gr1 is .5 and
  the all-row mean of the signed gr2 response is zero for each arm. Thus
  (10) cannot undo a failed prime. Use the default drtmle order.
* For a single incremental identity tilt use .75 in both arms and
  `step_bound=.7`. The outcome column is one. The updated arm predictions
  agree, so the binary blip column is zero (`fluctuation/submodel.py:733–791`).
  A declared mechanism bypasses this alternation. Use an estimated one.

In both cases the loss is still decreasing at the first step limit.
The updated active probability is expit(.7) = .66818777… and the remaining
logit increment log(3) − .7 lies strictly inside the next step's reach
(`fluctuation/iterative.py:1026–1066,1137–1150,1236–1302`). Pin the failed
first return and demonstrate recovery in an isolated second low-level solve.
The production test must never reach that second solve. Neither example
requires that every later outer or closing check would pass.

## Decide at the caller

Use the dispatch at `estimators/tmle.py:9417–9490`. Keep the low-level
warning and return API. Apply the veto to **required inner returns of a
coupled solve**, including its last call. Never infer the role from the
estimator name, presence of a treatment policy or warning settings.

1. Inspect the solver's reported iterate on its own design before any
   refit, projection, retilt, objective replacement, restatement, split or
   carry adoption. Require `converged`, no failure marker, finite coefficients,
   scores, applicable scales, required predictions and applicable objective
   and rule values. Preserve relative, declared-rule and best-iterate
   decisions and existing stricter guards. Check the required rows of each
   carry separately. Internal trials, transient Newton diagnostics and an
   unsuccessful trial preceding a valid solver recovery are distinct from
   the returned decision. A later zero score cannot cure a failed return.
2. Stage on copies. Commit the prime, each complete outer round and each
   closing step separately. On failure discard that unit, stop the joint
   fit, retain the prior coherent snapshot for diagnosis only and record
   the first rejected component, reason, iterate, equation, round, group,
   arm or block, fold and repeat as applicable. No reconstructed point,
   successful trace entry or invented outer exit. Retain genuine outer
   stalls, caps and final-score decisions when the inner solves passed.
3. In `estimators/_treatment_transaction.py:101–202` separate outcome
   validation, snapshot and rollback from the optional treatment policy.
   Cover complete g-only with fixed g, both orders and reductions, (8)
   prime and repeats, (10) and stacked closing **before** column splitting
   (`estimators/targeting.py:1982–2002,2404–2571,3813–3842`). Apply the same
   rule to the composite loop and separate missing-data outcome calls
   (2184–2202, 2874–2950), with B1's own mechanism rules. Preserve
   [training and evaluation isolation](targeting-repair.md#cumulative-gate-and-transaction)
   including slab failures, companion-only discard and closing. Keep
   `drtmle_targeting_unsafe` and its component-specific reason.
4. In `estimators/targeting.py:1081–1093,1181–1245` check the first outcome
   before building mechanism columns. Stage the binary logistic or
   multinomial softmax return and require its own success and finite valid
   law **before** retilting. Check the new outcome before rebuilding the
   mechanism score. Commit the pair together. Keep the original density
   ratios, masks, stratum blocks, weights and fixed-point rule. Introduce
   no treatment clipping, complement rule for softmax or DR displacement test.
5. The same dispatcher has a log-ratio projection loop (1009–1035).
   Check each outcome immediately, including the call at the bottom of
   the last allowed round. No projection from a failed outcome, no new
   design from its beta and no stitching or pooled reprojection of a
   failed fold (`estimators/tmle.py:10586–10653`). Keep successful restarts
   from the initial regression, including supported stratified and direct
   effect paths. Require the [coefficient checks](#coupled-log-ratio-coefficients) through reporting.

For 4–5 propagate the structured targeting exception before point construction.
Use `targeting_unsafe` on its record and name the method, failed component
and stage. Retain the low-level warning. Use the same code for an affected
dependent output on a surviving fit, with the original cause attached. For all aborted transactions use the
[dependent-output rules](targeting-repair.md#cumulative-gate-and-transaction).
Withhold affected points, curves for inference, intervals, bands, contrasts
and dependent aggregates. Preserve unrelated groups, stronger restrictions
and all reasons. Save and replay the failure. Neither a score check, a
resample, a sensitivity reader nor a post-fit reconstruction may turn a
rejected update into a usable fit. Retain failed sweep rows with reasons.

## Coupled log-ratio coefficients

Only for item 5, carry the coupled dispatch explicitly into the reporting
reader (`targets/base.py:644–655`). Keep single-solve diagnostics, closed-form
differences, ordinary working models and existing domain refusals unchanged.

Check the full `ProjectionFit` before extracting beta. Require convergence,
finite coefficients and a finite nonnegative relative score meeting the
existing returned criterion (≤ 1e−10, `effect_modification.py:784–824`).
Require a finite square Jacobian of the coefficient dimension and successful
nonsingular factorization with finite factors. Preserve the Newton search
and its internal trial rules. A small outer shift cannot certify the inner
coefficient equation.

* Check initial and updated fits separately in every stratum and fold
  before stacking, building columns or testing shifts
  (`estimators/targeting.py:979–1036`). Check the projection of the stitched
  predictions in `reported_beta` (879–892, `estimators/tmle.py:10637`).
* Independently check each final projection at the actual reporting rows
  and weights (`inference/influence.py:5938–5986`), even after successful
  stitching. Reuse the checked LU factors for the curve and verify each
  block solve's return code and finiteness before publishing any coefficient
  or curve. Apply item 5's structured exception and dependent-output rules
  at every boundary. Record projection stage, iterations, score, verdict,
  coefficient and factorization or solve failure as available. A reporting
  failure invalidates the dependent report even with a clean iteration trace.

Use a pooled complete binary intercept log-ratio control
(`tests/unit/test_effect_modification_exact.py:285–286`), balanced arms,
both labels equally frequent per arm and .5 starting means. With all
outcomes solving successfully, wrap the real projection at one boundary at
a time, returning `replace(fit, converged=False, score=1e-3)` with the same
beta and nonsingular Jacobian. Include stratified and folded variants,
a stitched-only failure and a final-reader-only failure. Assert no further
dependent call, false zero-shift success, point or inference. Separately
inject invalid scores, coefficients, singular factors and failed curve
solves. Pin successful beta, curve and eligibility and include success and
reporting-only failure in the paired registration review below.

## Terminal diagnostics and verification

Plain single-solve TMLE and the corresponding empty guard
(`estimators/drtmle.py:1176–1194`) deliberately expose a finite last or
selected iterate. So does a known incremental tilt on the ordinary branch.
Keep the point, existing numerical inference and eligibility rules, including
every existing withholding. These describe the returned iterate and have
no new coverage guarantee. There is no missing intermediate equation here.
Warn and visibly qualify dependent outputs as unconverged in summaries,
frames, diagnostics, saved results and sweeps. Keep the original failure,
score and fold verdicts. Relative pooled convergence can coexist with
failed folds, whereas declared rules use all folds
(`estimators/tmle.py:10790–10828`). Show both. Keep the independent
`score_check()` criterion (`validation/score.py:646–694`). Passing a pooled
check never certifies all folds or clears a solver warning.

Pin plain and empty parity for both success and failure, including existing
SE, interval and refusal behavior. Exercise the capped witness, cancelling
fold errors, declared rules and a successful larger budget. Extend
`tests/unit/test_targeting_failures.py:1–14,138–152,216–251` and
`test_step_bound.py:261–269`. For each coupled path inject finite failed
returns with zero scores, false convergence without a reason, explicit
failure despite convergence, and nonfinite required values. Spy on all
downstream calls and compare snapshots, including failures after an
accepted round. Test successful zero columns, either order where applicable,
fold, repeat, replicate, refit and evaluation propagation and unchanged
successful equations and eligibility. Keep unsupported combinations refused.

Update `docs/technical-reference/point-treatment-tmle.md:1256–1269,3664–3668`,
projection, DR targeting and inference pages and sweep documentation.
Extend the [registration review](targeting-evidence.md) by actual dispatch,
including g-only and known-mechanism controls, incremental binary,
stratified and categorical fits, projection compositions, stopping options
and their refits. Check paired availability, warnings, failed draws,
estimates, inference and gate margins. A historical final score cannot
exclude an earlier erased failure. Mark unresolved exposures pending
verification under plan §5. Retain all denominators and require a reviewed
decision for changed evidence. No blanket rerun.
