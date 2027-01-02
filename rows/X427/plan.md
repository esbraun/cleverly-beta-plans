# X427. Finish a direct retarget of one split
Rev 2, 2027-01-01

## 0. Sources read

Library f53face3e2e2b3bfe2810f4562e5e466f2764da6. Paths under src/cleverly unless qualified.
T means estimators/tmle.py, A means estimators/_arm_leverage.py, I means inference/influence.py.
T:5484,5649-5654 and 10003-10136 give the divergent paths. A:354,1058 and I:2205,2350,5056
give the existing correction. See docs/technical-reference/inference.md:676 and
docs/technical-reference/cv-tmle.md:1112 for the arm weights and single-split contract.
CLAUDE.md (Compatibility, Scientific changes), docs/architecture-invariants.md:33,302,881,
docs/roadmap.md:229,368 and docs/development/{contributing.md:152,testing-strategy.md:315,
method-benchmarking.md:680} govern tests and evidence. No external theorem needed.

Plans e347cb6f15973453338517393621f082e0dbe753. X427 scope and witness, X374 independent
review, X385 plan on later transforms, X413 plan sections 2-3 and mapping, and the planning,
science, challenge, caution and study rules. X396 plan absent at this pin. Its code is in BASE
(b825d47a0 is an ancestor), so no decision relies on the absent plan.

Amendment at plans 520be3d48, independent-plan-review.md and its prototype.patch.
Main 948ca9026 retains the cited retarget and derivative code.

## 1. Scope

Keep and correct TMLE.retarget. Census on tracked files finds zero attribute uses in production,
zero calls in guides or 28 notebooks, 114 unit, two end-to-end, one diagnostic and two estimator
study sites. The third study attribute calls a mediation helper. Three technical pages mention
the method. These counts say nothing about external usage.

Making it private fits X374's direction and needs no compatibility alias, but removes the documented
single-split operation and leaves raw intervals in research code. Documentation alone already failed
(T:10033). Correcting it keeps a useful cached calculation and shares one implementation.
S2. Ordinary fit() users see no change. Direct callers can get a wider interval, different p-value
and the fit's existing sparse-arm treatment. A completed, measured derivative C-TMLE ATE
goes from experimental to supported as its fit does. An incomplete derivative design or a
walk at its iteration cap cannot gain support. No new refusal, setting, label or threshold.

## 2. Theory and exact rule

The requested target, identification and targeting equations stay fixed. For example with consistency,
conditional exchangeability and positivity the ATE is E[Q1-Q0], Q_a=E[Y|A=a,W].
Its curve is (A/g1-(1-A)/g0)(Y-Q_A)+Q1-Q0-psi. Substitution and conditioning on W give
the plug-in error plus mean fitted curve as the signed difference of
E[(1-g_a/gHat_a)(QHat_a-Q_a)]. This product has no linear index remainder.
No new conditioning, nuisance or asymptotic claim for any target. Preserve DR-TMLE's existing
restrictions and X413's two-consistent-nuisance qualification, including its known-law exceptions.
Keep fixed-dictionary and unsolved Riesz restrictions (riesz/engine.py:707). No new interval
justified by a reduced regression or by a simulation.

1. Leave T:10046-63 intact. Only the public call passes a private keyword finish_split=True
   to _retarget_draw, default False. After replicate_estimates and before record_fit and
   _warn_outcome_tail (T:10123-35), if true, do exactly the following on that receiver.
   Build cfg=self._config(data,tuple(estimands),nuisance.scaler,nuisance.folds) (T:9744).
   Replace g_bounds, g_bounds_conditional, missingness_bound and alpha_sig independently
   from g_bounds, g_bounds_conditional, nuisance_bound and alpha_sig when non-None.
   For counting only use n=nuisance unless missingness is supplied, then
   n=replace(nuisance,missingness=missingness). A:412,720,802 read that field and bound it.
   Set estimates=self._leveraged(estimates,data,cfg,[n],classification,intermediate_value,
   fluctuations=[fluctuations],draw_reports=[estimates]). Use the classification already
   built at T:10102 with requested stems and caller conditions. Return unchanged fluctuations.
   No second classification, solve, warning pass, or change to stored inputs.
2. One split gets only its own variance mechanism, targeted residuals, counts and df.
   Keep the copied receiver and supplied-plan narrowing, including T:8929 exceptions.
   Never borrow combined counts, median variance, split spread, bands or bootstrap.
3. Dispatch normally, including AdaptiveIPTW._leveraged. I:5098-5124 guards withheld
   inference and duplicate correction, caps replicate or jackknife df without scaling their
   variances, and scales eligible variances once. A cached replay stays linearized even for
   a replicate-refit parent. Do not synthesize refits, score verdicts (T:1614), or training
   warnings. Keep the fit's conditions when supplied.
   In _leveraged at T:5773-81 keep every complete_design conjunct and add this one:
   (getattr(self, "strategy", None) != "derivative" or
   (nuisances[0].treatment_partner is not None and nuisances[0].folds.n == data.n and
   (not data.has_missing_outcome or nuisances[0].missingness is not None))).
   This guards completion only. Still apply leverage. CTMLE._retarget_detailed skips the
   derivative update without its partner (estimators/ctmle.py:4514-45). A:1124-1155 and
   _support.py:4935-4956 require a completed estimate for the measured procedure.
   After _leveraged inside finish_split, before record_fit, if any returned fluctuation f
   has f.failure == "max_iter_reached" or any fold in f.folds has not fold.converged and
   fold.n_iter >= self.max_iter, replace support on every supported estimate in this call
   with experimental_for(e.support, "Retargeting reached the iteration limit before convergence.").
   Use _support.py:6564 once per such estimate. Preserve existing experimental reasons,
   inference, numbers and warnings. Check folds too because pooling can mask failure
   (T:12020-62). This is a call-wide condition like T:1614, using the new solve.
4. Build entirely on main before X413. At be5b42774, estimators/tmle.py:12634,14341 _point_findings
   already uses inference/_readings.py:92,173 read_record and design. It misses the final
   thin_data/few_rows on direct replay. Reuse with_arm_leverage and label_sparse_arms
   (estimators/_arm_leverage.py:1125-1166,1347) including their rows calls. X413 owns
   all caution types, display, heavy_tail and removal of OutcomeTailWarning. No new labels.

## 2a. Early challenge

1. Can it work? probes/truth.py uses 300 equally weighted rows with balanced binary X within
   each outcome by arm, P(A=1)=.04 and risks .5 and .25 independent of X within arm.
   The ATE is .25. The residual sums of squares on the curve scale are 12*.25/.04^2=1875
   and 288*.1875/.96^2=58.59375. Divide their sum by 300*299 for .021556229.
   Equal weights within each arm give both leverage moments 1/m. With zero allowance the
   factor is (m+1)/(m-1). Multiply the two terms by 13/11 and 289/287 before summing.
   Needed and achieved variance .025361328, gain .003805099, for known and fitted g.
   Fit and prototype limits [-.056244,.554286] versus raw [-.011967,.510696].
   Bounds [.01,.99] keep the known mechanism legal. Auto correctly refused .04.
   This checks replay equivalence, not coverage.

2. Routes. Run probes/check.py, replay.py, truth.py, routes.py, edges.py and census.py
   on BASE with the library and tests importable. Use probes/amend.py --check on the build.
   X413 owns caution checks. These are deterministic probes, no registered draws.
   In 12 pairs per design at n=300, median raw/fit widths for 3% treated in sample and five
   folds were .817 and .831, balanced .984 and .985, balanced eight clusters .9982.
   The original witness yielded nine clusters and 0/12 changes. With the grouping fixed, all 60 CIs
   moved, 36 labels flipped to supported, no points moved. Both calls warned about tails.
   Only the 24 thin fits also warned about positivity. The scope's default uses ten folds
   (T:2425), so five was set explicitly. These are conditional rates, not usage estimates.

   routes.py plus the two-tilt call in edges.py cover 201 estimates, 74 fixtures, all 28
   stems (targets/builtin.py:1152-1487). Each line compares fit to raw then to prototype.
   V point, I interval, L support label, S inference status, C caution. A dash means equal.
   Differences below are unions by fixture. Warning comparisons use category sequences.

   - I on ordinary, binary, weighted, clustered, few_clusters, stratified, two-phase and
     case-control arm means and differences, ATT and ATC where present, multi-arm ey/ate,
     known_score, rr, or, par and paf with missing outcomes, joint ey0, constant-arm ey0,
     derivative and stacked OAT CTMLE, both DRTMLE examples, known AdaptiveIPTW arms and
     ratios, analytic Riesz ATE including weights, missingness and clusters, and BRR refit.
   - L on binary arms and contrasts, rr, or, par, paf, joint ey0, constant-arm ey0 and
     stacked OAT. Separately the measured derivative ATE in probes/amend.py gains supported
     with its partner. V and I on both repeated examples versus their aggregates, also L on
     fold_targeted_repeated. No single-split V. No remaining I after correction except
     repeats and BRR refit. No remaining single-split L.
   - Status alone can differ on RR tilts, dose MSM, stratified projections, intermediate
     levels, missing treatment, linearized BRR and JKn, and direct Riesz. Plain MSM, regime,
     learned and optimal values and contrasts, natural course, policy and incremental
     examples agree in V/I/L. Selector and unstacked OAT CTMLE and estimated AdaptiveIPTW
     keep their withholding. A:1335,1379 check deciding rows. No blanket sparse rule.
   - Additional warning differences in routes.py are fit positivity for multi_arm, shift,
     vector_policy, derivative and lasso (last two also UserWarning), replay tail for BRR,
     BRR refit and JKn, replay convergence and tail for constant_arm_cell. Refitting the
     weighted example also omits the outer fit tail warning. No warning parity promise.
   - Eight builders refused before replay at two to four folds (analytic MTP, both original
     projections, Fay, split_plan, both constant folds and stacked jackknife). Alternate
     projections ran. All-one Y refused at fit. Preserve empty-cell, zero-mass and fold
     checks, withheld constant-arm and unconverged statuses. No change to refits or sweeps.

   Cache attacks on the review patch and amendment (probes/amend.py).
   - Stacked derivative fit and intact replay [.08437,.17736]. Removing partner and
     targeting_outcome gives plain TMLE [.08398,.17682], experimental with correction.
     UnfittedPropensity raises ValueError (estimators/_nuisance.py:403). Removing the
     response mechanism on missing_outcome moved ATE .1346674 to .1394982 yet the patch
     said supported. Now experimental. Passing the saved response explicitly restores both.
   - Shortening the assignment to 1999 rows with five folds also read supported. Now
     experimental. Four folds raise DataError. Reversing assignments or renaming folds
     retained supported ATE .1312874. The pooled calculation reads unchanged predictions.
     Same-size substitutions remain undetected under T:10038-40, no provenance guarantee.
   - ATE alone or reversed ALL retains supported ATE only. RR alone and ATE with ATT
     are experimental throughout. Adding MSM raises CapabilityError (T:10255).

3. Hardest witnesses.
   - Saved five-fold triple. Split points .305929, .309456, .301863, median .305929.
     Counts 8 each, second CI [-.238697,.517745]. Compare to that split, never the median.
   - BRR refit ATE 1.648873, fit [1.398062,1.899684], replay [1.403178,1.894568].
     A refit requires new nuisance fits. Keep the documented linearization (T:10032).
   - X413 in sample, 3% treated. Raw keeps poor_overlap about 4 and few_events 2 but loses
     few_rows 8. Variance .022040 becomes .028104. Balanced raw loses its only caution,
     few_rows 142.771. Both restored by the same call. Collection observed, display off.

4. Stop if the merged path already finishes once, if the exact identity fails, if a raw
   sweep changes, or if an ordinary number or interval would disappear. Return the conflict
   for decision. Do not add a second formula or compensate by changing a threshold.

## 3. Code

Production edits are T:5773-81 and T:10003-10136. T:5729,5836,5852 consume the returned fluctuations,
including stored variance propensities. Preserve T:6085 for combined draws. Leave
sensitivity/positivity.py:1770,1785 and sensitivity/_derived.py:54,71 on their existing
combine-then-correct path, sensitivity/omitted_variable.py:1537 on raw draws and
T:12986 on detailed bootstrap solves. Keep estimators/two_phase.py:1916, ctmle.py:4505,
drtmle.py:1120,1843, iptw.py:1713,2381 and riesz/engine.py:572,707 dispatch.
X385 b3db01331 T:9998,10071,12090,13159 still separates replay and component assembly.
Leave its constant-cell and downstream transform checks and X396 inference/_hidden.py:309
adaptive_variance intact. Never rederive contrasts from public component intervals.

## 4. Tests

Extend tests/unit/test_arm_leverage.py:83 with the exact fixture and a missing-correction
mutation. Assert psi, curve, variance, df, both limits, p-value, leverage record and unchanged
input arrays. Use absolute and relative tolerances 1e-10 for like computations, 1e-7 for
fitted truth. A second application must raise. Spy on _leveraged for once per public call,
zero per raw draw and once after sweep combination, including derived RR and repeated clusters.
Check no extra record_fit. Compare changed bounds to fresh fits at .01 and .20 (upper 1-lower),
lower endpoints -.182371 and .183332. Change conditional limits alone on ATT/ATC.
Use edges.py's response override, lower .15, alpha .1, CI [.593718,1.410377] matching a
replaced nuisance. Mutate back to cached response and require a count difference.
Check weights with 75 zeros, reverse order (ATE -.257606), 100Y+7 (ATE -25.760618),
one extreme cost, same-version round trip and refit. Add unequal split counts by varying
propensities and compare each to its own single-plan refit. Test refused short folds too.
Pin section 2a differences against full fits, including withheld access, convergence,
and shifted bounds after loading. For BRR compare to linearization.

Change four tests under tests/unit. The first three read a completed public report.
- test_oat_per_arm_support.py:499 test_a_retarget_at_binding_bounds_withholds_the_interval
  compares same["ate"].std_error to fit["ate"].std_error at rel=1e-9. Keep the [.2,.8]
  stack_failure_plugin check. The fit's original bounds still admit the stack.
- Same file:540 test_a_retarget_to_the_population_targets_reads_the_stack compares
  out["ate"] to the same corrected SE at rel=1e-9. Keep influence_curve on ate, ey_obs
  and par. Adding population targets leaves the ATE stack intact.
- test_oat_per_arm_crossfit_support.py:506 test_a_retarget_rereads_its_own_fold_record
  requires non-None leverage, the fit's multiplier and SE at rel=1e-12 without rescaling.
  Keep influence_curve. The same folds supply the same correction.
- test_ctmle_derivative_support.py:295 test_only_the_completed_headline_and_equivalent_sweep_qualify
  obtains raw and fluctuations at line 305 from _retarget_draw with identical arguments.
  Preserve all provisional, incomplete, skipped, unsolved and repeated controls. Only
  this private report can be fed to _retarget_leverage without correcting twice.

In the derivative module add the stacked and missing_outcome cases of probes/amend.py
using _fit and ALL. Require public intact ATE support and limits equal to fit, RR still
experimental. Remove both fields as in tests/studies/canonical_ctmle_derivative.py:345.
Require leverage, experimental, PROCEDURE in reason, SLUG absent from evidence, limits
[.08398,.17682] within .0000051. Assert the other cache outcomes in 2a. Remove each
new completion conjunct in turn and its matching negative must fail.

In test_arm_leverage.py reproduce probes/amend.py's final loop using probes/check.py's
generator in the test. Use the five-fold fit's conditions, move [.49,.51] to [.01,.99].
At cap 6 the fit converges but mean replay takes six steps with max_iter_reached.
Main and review patch both said supported. Require experimental and a retained interval.
At cap 10 require convergence in nine and supported. Do not infer success from similar
limits. Even at unchanged bounds a capped replay can differ from the fit's score verdict.

Run direct callers, leverage, repeated, replicate and sensitivity tests plus
tests/unit/test_estimator_invariances.py when X415 lands (absent here, allow 90 seconds).
Run static tier, lint, types, docs impact and docs build. Full fast suite in full CI.

## 5. Studies

probes/census.py finds 253 registrations. Seven share a caller module. Only ctmle-derivative
can move numbers. tests/studies/canonical_ctmle_derivative.py:328,401-418,473-482,493
uses paired_tmle without the partner. Its SE and coverage can move, not its point or the
parity SD. Smoke SE .148209 to .163065 in .109 CPU seconds. Committed summaries give
3 Python rows (2400 draws), 13 paired property cells (23400 draws), 3 paired summaries
and 8 pilot rows. These count exposures, not flips. Missing replicates.parquet,
property-replicates.parquet and dr-pilot-replicates.csv prevent individual row audits.
ctmle_derivative_properties.py:40-48,412-417 uses paired numbers descriptively and to
diagnose reds. All 21 passed (tests/canonical/ctmle_derivative/README.md:33-38).
ctmle_derivative_dr_pilot.py:134,234 uses SE for design, no reselection of a frozen law.
No fix to a study or invalidated verdict. Add X427 to tests/canonical/recorded-before.md
with current manifest digest and paired SE, coverage and pilot scale as movable.

canonical_shift_policies.py:266 feeds shift_policy_properties.py:174 on continuous doses,
no arm multiplier (T:5749). Other module hits only share code. No rerun or new study,
0 CPU-hours. The 60-pair check took 2.74 CPU seconds. No changed formula, deciding rows,
default or new quantity under cautions section 4. No calibration, power or screen claim.

## 6. Plots and assessment

No new class, method, engine, family, target, key, KINDS or matrix entry. Every plot,
refutation, validation and sensitivity operation is unchanged. They read results or private
paths, never this returned tuple. Keep capability and plot matrix tests.

## 7. Docs

Update T:10003 and docs/technical-reference/{cv-tmle.md:1112,inference.md:676} for single
split, caller conditions, corrected bounds, linearization and sweep timing. Add Recorded
before at docs/technical-reference/method-evidence/ctmle-derivative.md:158 linked to the
ledger. No X427 entry in docs/roadmap.md to remove.

## 8. Order

Have the reviewer read this amendment before implementation. Build the whole row on main
before X413. X385 does not block it. Failing tests, public finish and guards, docs and
ledger, checks, independent finished review. Rechallenge a changed rule. No compatibility shims.

Handoff to X413's test list (plan sections 3.3 and 4). Port probes/caution.py and the
caution comparisons in routes.py to call public retarget directly, without replay.py's
extra correction. Compare thin_data/few_rows 8 and 142.771, few_events 2 and poor_overlap
against the fit, once per place. Require not_solved on the capped replay and absent on its
converged control when labels retire. X413 owns that replacement and its tests.

## 9. Open questions

Keep the public operation? Yes, preserve corrected cached inference. Promise equality to
all parent intervals? No, specify the single-split linearized comparison. Wait for X413?
No. Main already has _leveraged. X413 inherits the call.
