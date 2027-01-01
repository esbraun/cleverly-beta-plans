# X374 Keep a passing bounded projection update
Rev 1, 2027-01-01

## 0. Sources read

Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Source anchors below start at
`src/cleverly`. Plans c0033762af8be4a051284bddd2967cfa9b2ed17f.
X374 scope, row, progress and evidence/best_iterate.py give the array discrepancy.
Guide early-challenge and step-prompts §1 set the review and handoff, science gives the
remainder test, cautions §§2,4,5 supersede label work and studies gives sizing,
design and red-cell rules. CLAUDE.md:38-48, docs/architecture-invariants.md:139-160
and docs/roadmap.md:229,368 require independent controls and coherent residuals.
docs/technical-reference/point-treatment-tmle.md:1393-1421,1447-1450 defines
the current minimum and the two metrics. This proposal changes that contract
in one case. It needs no external theorem or claim of external parity.

## 1. Scope and priority

Ordinary priority, previously unranked. A complete five-fold TMLE.fit with a
three-column MSM, seed 937409101, n=400, bound .5 and scaled_var stops at 2 of
500. BASE best returns step 1, max_iter_reached and a ConvergenceWarning.
msm[c] is 0.278921 [0.165321, 0.392521]. The repair gives step 2, 0.270329
[0.147824, 0.392833], no warning. Both read experimental. The optional setting
can move reported inference even though the walk is unchanged.

In probes/count.py use the same 100 samples per setting within law, six arm-by-group
means, five folds, cap 20. Count BASE best failing when last passes.
Tree with risks .08/.30/.50 gives 0/100 each for searched .5 under all three
rules, fixed .02 scaled_var, fixed .01 sample_size and unbounded scaled_var.
With risks .25/.35/.15 and a transported pilot .25/.25/.015, searched .5
scaled_var gives 24/100 (75 already pass, one remains unresolved). Relative
gives 0/100 there because none finish. These are conditional frequencies.
Default last is structurally unaffected. No usage prevalence or coverage claim.

Ship only the bounded free-basis reporting change. No option, refusal, withholding,
warning policy, label or caution change. Preserve raw-column walks, ruled Newton,
one-step, linear, hazard and all existing input refusals.

## 2. Rule and theory

In fluctuation/iterative.py:1447-1451, immediately before the existing best restore,
if best is not None and submodel.free_basis and met, set reported = iterations
and retain every live variable. Make the existing best branch an elif, unchanged.
Leave everything else in the solver alone. In particular keep offering k >= 1,
strict minimum with earliest tie (fluctuation/_score.py:483-511). Do not rank
by the rule ratio, use trace as the free-basis test, or set converged directly.

Use precisely judged() at fluctuation/iterative.py:1391-1402,1433. Relative uses
state.statistic <= tol. A declared rule uses ratio <= 1 including the existing
solved-equation escape (fluctuation/_basis.py:206-262). Each test stops the
loop immediately on success, including at zero and on the cap. Hence at most
one tested iterate passes. Keeping it is equivalent to choosing a passing
iterate first, then the old minimum when none pass. The information norm
and Gram statistic order residuals differently because only the former
weights the design by initial q(1-q) (fluctuation/_basis.py:180-199).

Keep epsilon, all observed and arm predictions, carried fits, score, state,
thresholds and ratio together. Keep the full trace and count. Reuse separation,
detail, failure and warnings at fluctuation/iterative.py:1452-1512,1533-1596.
A passing score with separation still fails. No step reports 0 under best.
Last keeps a null index. Each solve now returns exactly its existing last
state on success or its existing best state otherwise. Later nodes and outer
iterations consume that state normally. Never force a whole fit to last.

For the identity MSM let B_a=h_a phi_a, M=E sum_a B_a phi_a', Q_a=E[Y|A=a,W].
Consistency, conditional exchangeability and positivity identify the projected
counterfactual mean coefficient beta=M^-1 E sum_a B_a Q_a for fixed columns,
known weights and invertible M. Differentiating the moment in the W law gives
sum B_a(Q_a-phi_a'beta), differentiating conditional means gives
B_A(Y-Q_A)/g_A by conditioning on W, and the beta derivative is -M.
Thus the curve is M^-1 times the sum of those two terms
(inference/influence.py:7399-7444). At fitted Q,g and true beta, conditioning
the bracket on W and subtracting its truth gives sum B_a(1-g0_a/g_a)(Q_a-Q0_a).
With bounded factors and overlap its mean is bounded by a constant times the
product of L2 errors. Require the usual negligible product, stable moments,
empirical-process control and adequate score tolerance. This adds no reduced
index or linear nuisance remainder. No H1/H2 extension. Other targets keep
their own conditions. Selection changes no estimating equation or variance
formula. Preserve residual widening at inference/influence.py:3613-3629.
Passing a numerical test alone gives no coverage guarantee.

## 2a. Early challenge

1. Before drafting, probes/check.py replayed both prefixes and independently
formed z_i=w_i H_i(Y_i-Q_i), m=mean(z), C=sample covariance. In this full-rank
unit-span iid case sqrt(n m' C^-1 m) log(n) is invariant to whitening by
cancellation of the invertible change of basis. It gives 5.298390 and 0.962971.
The oracle knows which visited state passes and retains the same root check.
Required drop 4.298390, available 4.335419. The in-memory change matches its
observed predictions, three coefficients and intervals exactly. Population
treated risks are .30 throughout. This checks selection, not smaller sample error.

2. Route inventory and build tests (anchors in §3). Covered means require the
following checks, including those still to build.
- Pooled, restricted and stitched folds, repeats and refits. Replay every local
solve against its own prefix. Compare fold indices and failures, repeat inputs,
retarget and relative bootstrap draws. Keep the declared-rule bootstrap refusal
(fluctuation/_score.py:532). No invented aggregate best index.
- Cluster units, zero weights, masks, limits, target weights and carried arms.
Recompute the rule on its own contributing rows and units. Empty updates bypass
selection. Keep the single-class cross-fit refusal and separation failure.
- MSM including continuous grids, modifier difference and alternating log ratio,
reduction first solve and stacked longitudinal MSM. Check §4 on each admitted
path. Outer shift and mechanism checks remain independent.
- Derived contrasts, saved copies and readers consume the corrected state.
Round-trip a new result only. Ordinary sequential intercepts, plain arm means,
policy-only fits, dose-response's own solver, Riesz defaults, hazard and
one-step are untouched by the predicate or use another solver.
3. Three hard cases from probes/attack.py with external settings.
- Index 2, 200 pairs. Step 3 ratio 1.117070 loses to passing 4 at 0.466768.
Without clusters the same reversal is 1.791040 to 0.810973. The f minus c
contrast moves from +0.004545 to -0.001796 and survives serialization.
- Index 2, relative, cap 500. BASE returns 31 of 32 with max_iter_reached.
The guard returns 32 converged, also with three bootstrap refits requested.
- Index 65, cap 4. Neither passes. Keep 3 at 14.194921 even though 4 has
ratio 11.420809. Always taking last or minimizing the ratio breaks this case.
Further attacks at index 2 gave 12/12 with 37 zero weights, 2/2 at alpha .9,
3 to 4 on reversal and with two repeats. Fold targeting still flagged separation.
Reversal can change folds. Compare policies within order.
4. Stop without shipping if the independent passing prefix disagrees, if any
noneligible or unsolved local state changes, if separation is cleared by fiat,
or if the owner requires unconditional minimum even for these projections.

## 3. Code and dependencies

One executable edit as in §2. Search from fluctuation/iterative.py:740-775.
Point estimators/targeting.py:436,556,613,654-695,732,800-818 marks free columns,
routes the solve and materializes lazy arms. Follow estimators/tmle.py:11514,
11723,11756-11859,11906-12051 for dispatch, fold records and aggregation.
fluctuation/submodel.py:1733,1762,1953 handles row restriction and composition.
estimators/targeting.py:1092-1127 alternates. Its :2099 carries companion fits,
:2177-2185 disables the bound on the later solve. longitudinal/msm.py:755-799
stacks live cells with tiled subjects. Check estimators/tmle.py:8795,10003,
12940 for repeats, retarget and bootstrap. Other callers include _pooled_targeting.py:258,
estimators/ctmle.py:4983 and estimators/_ctmle_derivative.py:213. Apply exactly
the same predicate wherever a submodel arrives. No caller override.
longitudinal/sequential.py:4943,5203, riesz/targeting.py:239, dose_response.py:810,
longitudinal/hazard.py:4203 and fluctuation/one_step.py:314 need no edit.

## 4. Tests

Add to tests/unit/test_projection_basis.py. Exact zero law with two equal cells,
both arms, four observations per arm-cell, one event each, g=.5, Q=.25,
identity cell design. Require beta=.25 for each cell, zero score, index 0.
Then use the nonzero public witness and §2a cases. Against capped last compare
the entire §2 tuple, diagnostics, curve, interval and warning. Assert full trace
and count. Mix columns by an invertible shear and rescale by 10, undo coding
before comparing. Permute rows with fixed folds, masks and weights together.
Test reported equality at the boundary by supplying the exact recorded statistic
as tol on a strict new Gram minimum that loses on information norm.
Use a nonzero carried block and masked sentinel. Fail mutations restoring the
old snapshot, changing only the flag, dropping carry, using strict <, ignoring
separation, always taking last or changing raw ranking. Keep the oscillation
controls at tests/unit/test_projection_basis.py:540-568 and the explicit raw
contract at tests/unit/test_best_iterate.py:215-283. Run those modules plus
test_stopping_rule_engines.py. Apply docs/development/contributing.md:152-165
and testing-strategy.md:21 at implementation handoff.

## 5. Studies

probes/studies.py reads registered() (tests/studies/evidence/registry.py:652),
430648 rows across all 253 records and 1403 source files. No best mention in
the tables. Two source hits are option fixtures, tests/canonical/option_fixtures/
parity.py:108-123,320 and stand_ins.py:319. They use ordinary arm columns.
docs/technical-reference/evidence.md:502 confirms no registered option study.
All 253 unaffected by configuration, zero moved, zero Recorded before, zero
reruns under docs/development/method-benchmarking.md:680-717. Neither fix nor
invalidation applies. The 913 absent file entries include option_stopping_point/
replicates.parquet and property-replicates.parquet, preventing direct individual
replicate counts. No new quantity, pairing, formula, default or caution threshold.
No study, calibration gate, comparator, red-cell reading or Google job. Budget
0 CPU-hours. The eight local batches took 113.93 CPU seconds including replays.

## 6. Plots and assessment

No addition to classes, methods, engines, targets, estimands, keys, KINDS or
plot matrix. All capabilities stay. Existing plots, score checks, validation,
refutation and sensitivity can display changed values or refit. Verify against
the passing prefix, including a contrast (estimators/base.py:1258) and
dumps/loads (estimators/serialize.py:322,347). No saved-result migration.

## 7. Docs

State the exception and fallback in docs/user-guide/settings.md:114,
methods-learners.md:1361, docs/technical-reference/point-treatment-tmle.md:1395,
1418,1447, longitudinal-tmle.md:468 and evidence.md:533,540. Preserve the hazard
distinction at longitudinal-tmle.md:2087. Align methods.py:901, estimators/tmle.py:2143,
estimators/targeting.py:393,728, longitudinal/msm.py:674, fluctuation/iterative.py:490,
733,1341 and fluctuation/_score.py:483. No X374 entry found in docs/roadmap.md.

## 8. Order and overlap

Independent challenge first. Then red controls, guard, integration tests and
docs, independent finished review. Recheck against X385 (b3db01331, cell
readers), X396 (b825d47a0, policy contrast variance) and X413 (1e0aa8e17,
caution counts). All share BASE's latest iterative.py commit 5d1c26c2d.
Leave their readers alone. X413 mapping.md:35 and plan.md:108 consume real
unsolved scores and separation as not_solved. Use its existing reason for each.
No new code or manual suppression. A different failure can still warn.
Keep today's classification policy (_support.py:2780) until replacement.

## 9. Questions and recommendations

Should this override every minimum? No. BASE explicitly tests the opposite
on raw columns. probes/newton.py constructs a clipped raw Newton counterexample
with sample_size ratios 1.111111 and 0.888889 by changing coordinates after
a pilot. It is a solver control, not a public free-basis fit. Retain that
contract and the ruled path (fluctuation/iterative.py:1018-1067). The tree
Newton batch found 0/100. That does not prove impossibility. Recommend the
bounded free-basis exception only and ordinary priority.
