# X314 solver correction and evidence scope

Objective correction before [bounded recovery](root-remedy.md), both owned by X314. The [hold](row.md) stays.
Anchors use library `fc4b3f216c0`, relative to `src/cleverly/` and `tests/studies/`.
The targeting and mechanism code and registered study sources agree with
`2239d9229ed`. Keep the warning disabled on both sides of the solver comparison.
Review and push this correction separately. No launch or library merge under hold.

## Endpoint and decision

1. In `fluctuation/mechanism.py:461–493,723–810` keep the unconstrained solve
   and carries untouched. Preserve an already current finite plain objective.
   Before aggregation in the reduction paths, fill a missing or NaN plain
   likelihood on a valid early return (empty or numerically zero design or zero
   total weight, `fluctuation/iterative.py:1455–1466`). Evaluate the guarded
   Bernoulli objective on the returned vector and actual rows with the solve
   weights, zero for a zero-mass component. Apply separately to every arm,
   the binary case and the observation mechanism. Never treat a missing value
   as a zero by truthiness. Preserve all other fields. Require valid endpoints
   and weights and reject nonfinite objectives outside those early returns.
   Keep this repair local to the reduction solvers.
   On **both** clipped returns (warm root including zero columns, hybrid including
   failure), set loglik to the weighted sum of Bernoulli log probabilities of
   the actual response at the returned vector. Use original solve weights, no
   normalization or carried rows. Bounds are strictly interior. Evaluate directly
   with log and log1p for clipped fits, including the observation upper bound
   nextafter(1,0). The shared `fluctuation/_score.py:181–184` imposes an additional
   1e−15 guard. Preserve that convention on the plain path. Keep score_initial
   as the raw incoming score for comparability (`validation/score.py:716–725`).
   Record the initial bounded residual separately in diagnostic checks. Leave
   epsilon SE and Hessian condition unavailable on clipped solves. Make the
   armwise maximum unavailable when any component lacks curvature. Preserve
   n_iter's budget meaning, epsilon, carried updates, residual, scale and failure.
   At lines 848–887 sum every arm's binary objective against its own indicator,
   without simplex normalization. Reject missing components instead of silently
   dropping them. A zero objective is valid.
2. In `estimators/targeting.py:2170–2419,2472–2516,3400–3515` calculate the
   outcome objective from the final **observed predictions** of each round.
   Use (10) when last under Benkeser with guard g, otherwise (8). Closing uses
   the returned single or stacked solve once, before splitting columns. Reuse
   one reduction-local evaluator including in the missing-outcome loop. Retain
   the actual last solve's blocked design, fitting weights
   (`fluctuation/submodel.py:1644–1669`), scaled response and observed mask.
   Logistic uses the existing weighted quasi-loglik convention. Identity uses
   minus half the weighted sum of squared residuals with the linear fit weights,
   including predictions outside [0,1]. Honor existing option refusals. Use the
   returned iterate for best, step-bounded, one-step and declared stopping where
   admitted. Merely switching to extra.loglik fails even on ordinary iterative
   fits. Newton detail precedes shrinkage and linear leaves loglik NaN
   (`fluctuation/iterative.py:500,733–788,1399–1419,1519–1596`). Refresh the
   local reported records at their own endpoints too. Avoid changing unrelated
   solvers. Test finiteness and fail explicitly on an invalid objective.
3. Add the current mechanism component once if guard Q is present. Use the
   identical sum in the trace and in the comparison at lines 2417–2470.
   Check tolerance first. After round one stall only if the increase over the
   preceding round is at most tol × (1 + absolute current objective) and worst
   relative score exceeds .95 times the prior best. Preserve declared rulers,
   cap, refit order, closing start and cap, final restatement, convergence and
   failure checks. Closing appends a separate endpoint without revising outer
   exit. Describe this as a progress diagnostic. Clipping, changing weights
   and one-versus-rest factors preclude a general joint likelihood ascent claim.
4. Randomized missing outcomes take the separate four-block loop
   (2063,2666–2818,2995–3017,3066–3112). Add treatment and observation terms
   to the masked stacked outcome once each. For observation use delta with
   weights times arm membership, including unobserved outcomes. Keep the
   tolerance/cap exit and no stall or closing. Composite missing treatment
   instead takes the ordinary reduction loop with armwise indicators even at
   two arms (2086–2112). Check its recording masks separately.

## Acceptance before study work

Use the [two-row witness and diagnosis](bound-analysis.md) and an independent
direct weighted endpoint calculation on every round, with a deterministic
two-round fixture where only the objective changes the stall decision. Pin
already current free-mechanism bit identity, warm and hybrid success and failure, carry-only
contact, zero weights, near-one observation, asymmetric arms, post-shrink and
linear objectives, both orders, each guard, and the final trace against returned
arrays. Preserve the rising interior fixtures in
`tests/unit/test_reduction_alternation.py:281–301` and
`test_drtmle_fit.py:270` where true. Replace universal ascent claims with
endpoint assertions and a falling clipped witness. Review shared test changes.
Include pooled and foldwise, bivariate, strata, projection, composite and MAR,
weighted, cluster, repeated and evaluation fits where admitted. Verify no
companion enters the solve. Exercise replay, bands and refits.

Pin the zero-design, two-unit-weight example with responses (0,1) and
probabilities (.5,.5) to twice log(.5), alongside a zero-weight case returning
zero. Include mixed zero and nonzero arms and an observation example. Check
every aggregate and stopping comparison independently. Include previously
nonfinite comparisons in the changed-path audit below.

For this objective-only commit a free mechanism alone cannot ensure unchanged stopping. Require identical
updates through first differing exit, and identical results where all decisions
agree. Explain every divergence. Resolve demonstrable feasible-root failures,
stale returned scores or curve discrepancies in X314 before proceeding. A
changed fit requires an explicit comparison of points, curves, variance,
intervals and support with the original solver. Check `docs/roadmap.md:625`.
On the **same corrected solver** enforce bitwise numerical identity for the
later warning including refits, variance and bands. Keep the historical pilot
and extension tied to their original solver.

## Registered evidence decision for the objective change

Source classification under [the rerun rule](../../guide/studies.md#when-a-study-reruns)
and `evidence/registry.py:950–1172`. This supersedes the narrower
[evidence audit](evidence-audit.md) only for the correction. **Stands** is the
current decision for each potentially moving study below. None targets this
trace or stall statistic as its verdict. A change requires a different exit
that survives closing and affects the measured reading. The S witness and
bound-policy comparison give no estimate of such an effect on these gates.
No current registration is a requested fix or has demonstrated invalidation.

| Standing studies | Routes and readings to check |
|---|---|
| canonical-drtmle, canonical-multi-arm-drtmle, canonical-stratified-drtmle | Pooled binary, armwise and blocked fits. Check primary and comparator differences, solved scores, bias, coverage and failure counts. |
| drtmle-foldwise, drtmle-foldwise-n1500, multi-arm-drtmle-foldwise, stratified-drtmle-foldwise | Both sides of displacement comparisons, including pooled controls, slabs and bivariate cells. Inspect `drtmle_foldwise_properties.py:319,662` first. Benkeser can change even without clipping. |
| known-treatment-mechanism-drtmle, drtmle-one-wrong | Declared treatment still permits guarded targeting (`canonical_known_mechanism_drtmle.py:77–87,179–201`). Include single guards, complete known and estimated fits, projected SE and paired readings. |
| composite-missing-drtmle, composite-tmle-targets | Guarded binary and multi-arm composite fits and the guarded low versus mid pair, including wrong nuisance controls (`canonical_composite_drtmle.py:239–269`, `_composite_targets_law.py:244–268`). Check corrected coverage and pairing. |
| projection-methods | Guarded difference projections including known and estimated mechanisms, coefficient calibration and controls (`projection_methods.py:523–552`, `estimators/targeting.py:1466–1483`, `estimators/tmle.py:9318–9335`). |
| clustered-unequal-cvtmle, clustered-few-cluster-tmle, few-cluster-floor-tmle, few-cluster-arm-means, few-cluster-point-estimands | DR fits including known, strata and multi-arm, iid and cluster readings from the same fit. Check coverage, refusal, floor and reference decisions (`clustered_unequal_properties.py:248–263`, `clustered_few_cluster_properties.py:229–241`, `few_cluster_floor_tmle.py:541–583`). |
| small-sample-wald, default-simultaneous-bands, refuter-calibration-point | Include composite, stratified and L fits (`small_sample_wald.py:487–506`), binary and multi-arm band members, D1 and D2 originals and refits. Check scale, membership, misses, configuration uniqueness, p-values and denominators as in the evidence audit. |

**Unaffected numerical evidence for objectives alone.** mar-drtmle and multi-arm-mar-drtmle,
and the randomized missing-outcome portions of mixed studies above, only
change trace diagnostics. adaptive-iptw, adaptive-iptw-pairing,
adaptive-iptw-regime-missing-crossfit and adaptive-iptw-repeats consume
propensity, epsilon and failure, with their own score exit
(`estimators/iptw.py:1633–1671`). Empty guards, ordinary TMLE, IPSI
(1078–1089 in targeting), survival, comparator-only references, both
band-t-reference registrations and remaining unrelated registrations bypass
the change. Keep sparse-arm-support's historical DRTMLE_scale exception.

**Root recovery.** The six MAR and AdaptiveIPTW registrations and randomized missing-outcome components below the objective-only table join provisional stands for this second correction, subject to the [additional audit](root-remedy.md#evidence-affected). A failed solve can change the fitted result itself. Check affected verdicts and eligibility before accepting any standing classification.

**Reassess before sign-off.** Reconcile actual diff and current registry,
including combinations with the warning. Audit every changed reading against
its original gate margin, red owner, status and support claim. A verdict that
depends on a defective measurement, a theoretically comparable shift to its
margin, or a paired base/head probe projecting failure means **rerun** for
invalidation. A targeted repair of a study verdict or evidence to lift a
withheld label means **rerun** for fix. Where needed after clearance and design
review, pair a few hundred draws at most within about two core-hours, matching
data, folds and randomness, retaining all failures. Investigate changed
eligibility and configurations before accepting a comparison. Apply the rule
to each affected cell, preserving sizes, gates and seeds. Only rerun-pending
entries enter reviewed runner briefs. Drop claims for refused routes. Record
standing manifest digests and linked Recorded before notes without rewriting
history, and list all final judgments in the PR and implementation review.
