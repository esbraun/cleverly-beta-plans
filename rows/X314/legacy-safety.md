# X314 outcome failures on shared routes
Rev 2, 2026-12-24

[B2](route-audit.md#b2-an-exhausted-outcome-solve-can-disappear-in-the-next-round)
at library `066b8519f64`. Paths below start in `src/cleverly/` unless specified.
This is a static analysis and a prospective repair. No launch or verdict follows.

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
