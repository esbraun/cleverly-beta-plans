# Batch N on codex/batch-n at 7a2fd5a9

## Decision before the build, 2026-12-29

- **Rows built:** X363, X365 (tests only), X368 and X377 as written below, and X378 narrowed.
- **X378 covers the longitudinal fits only.** There a clash of final names drops an estimate without a word. The point fits and the stratified working models already refuse the same clash, only later and after some policy calls, so no result is wrong there. The planned second check for them must wait for the realized draws and moves parts of the preflight, which is more risk than the gain. So build the check in `longitudinal/regimen.py` (`_check_tuned_declarations`), its tests on `LTMLE` and SDR, and the page `longitudinal-plans.md`. Leave `estimators/tmle.py`, the fold names of point fits and `_claim_names` as they are.
- The narrowed check still covers every suffix that a longitudinal declaration can receive, in both orders, in the preview and in the fit, with no policy, tuner or learner called first.
- **X368:** the fifth writer, for continuous survival, is included. No committed artifact changes.
- X366, X373 and X379 are rows of their own again, with their evidence in their folders.

## Decisions and open questions

Build X363, X365 (tests only), X368, X377 and X378. X366, X373 and X379 leave because a successful fit is affected.
X368 covers the four named writers, the additional continuous-survival writer and their shared encoder. Study designs, seeds, thresholds, rows and committed artifacts stay fixed.
No question blocks N. The fold estimand, thread restoration and numerical recovery questions belong to the separate rows below.

Paths start at src/cleverly unless stated. The probes used env/Scripts/python.exe with absolute tmle/src and tmle first on PYTHONPATH. Scratch names refer to tmp.
Keep public options, thresholds, seeds, support categories, artifacts and registries fixed. Run no studies. LongitudinalData has no baseline strata. Survey design strata govern PSU splits and are a separate case.

## X363 · S4 · The level stored in a contrast

Confirmed. n363.py ran the G13.in_sample case from common.py. Eight of 16 copies differed, including in the retained draw.
For always, relapse, t=2 the level was experimental (sparse_arm_plugin, about 10 effective rows against 20). The copy was supported (influence_curve), psi 0.5301396244582591.
The public components tuple exposes it. The copy's own to_frame() prints supported. Its repr, HTML and short and full summary omit the experimental warning.
Changing only that support in memory changed all five copy outputs. None of those five outputs on the containing contrast or result changed. A user must select the copy to see it.
This is stale metadata on a nested object. The ordinary report and the interval it computes are right. The few-event recursion in _with_score_verdict already visits components.

In longitudinal/estimator.py add one local pass over named components after sparse_history_labels and the single-repeat replay labels. Run it after the fitted-bound support override in _refit_bound.
Compare each level before and after labelling. For a copy matching the prior record, take that level's completed support, including a sparse note added to an already experimental record.
Preserve independent reasons on a differing copy. Apply only the same sparse addition to its own record where needed. Keep absent names, order, inference, design_status, widths, curves and MOVER inputs intact.
In _following_report sync copies to the draw levels that actually take report support. In _own_estimates undo only that carry before _with_support_of runs. Retain original nested records by contrast and position where the level alone cannot restore them.
Keep carry_support global behavior unchanged. It alone misses an experimental copy whose level gains evidence.

In test_arm_leverage_compositions.py compare every named copy's label with its level on the two-cause fit and retained draws. Include a contrast with just one sparse side and a dense control.
Suppress the component pass, then use the parent's support on both sides. The sparse and dense assertions respectively must fail. Check copy.to_frame and unchanged parent output.
In test_longitudinal_truncation_refit.py extend test_a_replay_takes_the_sparse_history_label_of_its_own_bound. Use make_longitudinal(n=140, seed=17), SETTINGS and COLUMNS, default bounds and (0.25, 1).
On this checkout ate_regimen[always vs never] has two components with one repeat. At default bounds the never level has F44 and the copy lacks it despite both being experimental for few events.
Require two named sides in order on the bounded contrast at fit and in _refit_bound. Compare nested support records directly to their levels at both fitted bounds and across both directions of the 19/27 crossing, also after save/load.
Check the sparse evidence appears and disappears with the count. Suppress replay propagation and separately retain the fitted stamp. Each must fail. _fitted_replay_matches strips components.
For a nonempty carry, use the same settings with two repeats on make_longitudinal(n=500, seed=0). In the test only, monkeypatch _arm_leverage.ARM_SUPPORT_FLOOR from 20 to 100.
Here both draws then carry the never level from supported to experimental while its copy stays supported. Always stays supported. Require a change on never and none on always. Keep the unpatched control.
With two repeats require two copies per retained contrast in each draw. Capture their records before _following_report, verify actual carry on a supported sparse witness and compare _own_estimates with the originals, also after load. Disable restoration to break this.
Check the fitted median and _curve_estimates median have no components. Check their support and the minimum contributing count separately. Individual repeated replays skip _replayed_history_labels. Never synthesize median copies.

In test_bootstrap_fast_path.py compare an eligible one-fold categorical frequency draw with known mechanisms against full resampling. Check parent copies after attachment in test_ltmle_bootstrap.py. Fast draws return numbers only and cannot run G13.
In test_cluster_jackknife.py and test_replicate_weights_longitudinal.py check retained levels and copies after refits, including weighted clusters, censored follow-up and stratified PSUs where admitted. Keep withheld statuses and failed draws. Check a dense SDR control and an initially experimental copy. A blanket support replacement must fail.
Compare all fit and replay fields to base except the identified copy support, including top-level support and contrast CIs. Document components in inference/influence.py and the sparse-history docstrings.

## X365 · Derived diagnostics

matrix.py ran six LTMLE fits here. All statuses arose naturally. J means cluster_variance="jackknife" on id = row modulo 25. R means replicate_variance="refit" on unit weights with 25 JK1 columns, zero in group and 25/24 elsewhere.
Use one fold, random_state=0 and simultaneous=False. Read the restricted mean from the fit and call contrast(lambda p: p[0] - p[1], pair) on the withheld then shown risk. Withheld means .ci raised CapabilityError.
For truncation use test_cumulative_bound_omission.py's group_law(1500), always and never, reference never, logistic outcome and treatment, linear pseudo learner and g_bounds=(0.2, 1).
Read never at restricted_horizons=[2] and contrast always at 2 against always at 1. The scope probe's original pair misses its truncated terminal risk.
For both other statuses use test_event_free_node.py's _data frame (600, seed 1, grid 1 through 4, no control events through 2) with those design columns and _estimator.
Set isotonic=True for constant nodes, outside the boundary supplement's reach. With isotonic=False the supplemented zero risk takes out_of_range_plugin.
Read control at restricted_horizons=[4], which weights withheld and shown risks, and contrast control against treated at 1.

| Route | Status | Call | Result | Interval | plugin_std_error | Existing test |
| --- | --- | --- | --- | --- | --- | --- |
| J | truncated_cumulative_plugin | restricted_horizons | returns | withheld | 0.004738334844304336 | partial J |
| J | truncated_cumulative_plugin | contrast | returns | withheld | 0.017790310452041266 | J |
| R | truncated_cumulative_plugin | restricted_horizons | returns | withheld | 0.004738334844304339 | partial R |
| R | truncated_cumulative_plugin | contrast | returns | withheld | 0.01779031045204128 | R |
| J | constant_node_plugin | restricted_horizons | returns | withheld | 0.02636570273506867 | none |
| J | constant_node_plugin | contrast | returns | withheld | 0.023703106439466312 | none |
| R | constant_node_plugin | restricted_horizons | returns | withheld | 0.026365702735068667 | none |
| R | constant_node_plugin | contrast | returns | withheld | 0.023703106439466312 | none |
| J | out_of_range_plugin | restricted_horizons | returns | withheld | 0.21159605298241096 | none |
| J | out_of_range_plugin | contrast | returns | withheld | 0.07411671038242787 | none |
| R | out_of_range_plugin | restricted_horizons | returns | withheld | 0.21159605298241096 | none |
| R | out_of_range_plugin | contrast | returns | withheld | 0.07411671038242787 | none |

J and R in the last column mean test_cumulative_bound_omission.py::test_a_function_of_a_withheld_and_a_shown_risk_keeps_a_diagnostic[jackknife] and [refit].
They assert status and finite positive error on difference and ratio. They request the horizon but never inspect the mean. Only one risk is shown there, so the conditional joint-record assertion never runs.
The repair is X340, dd90e3d4ada0c9b2e16354365b9bde5010697095, an ancestor of HEAD. Its subject is “Keep a diagnostic for a function of a withheld and a shown estimate”.
From tmle run git log -1 --format=%s%n%b dd90e3d4a -- src/cleverly/inference/results.py. It says “Its function is withheld too, so its variance now comes from the curves.” The old source blobs are absent locally, so the before and after bodies cannot be compared here.
The path record from git diff-tree -r dd90e3d4a -- src/cleverly/inference/results.py shows M, from 1d15f09d5 to 3615f919e.
Today inference/results.py:629–651,1173,2214 routes smooth and ratio contrasts through _derived_refits. If an input outside reads_refits lacks a jackknife record the helper returns no joint jackknife. A partial survey covariance is cleared on local copies. Both leave the curves for diagnostics.
Tests only. Keep reads_refits and design_status. Adding records could move the diagnostic. Preserve refit_withheld including its out-of-range exception.

Extend that test for both means and add the four boundary fits there. Require the exact input statuses, a shown partner, positive weight on a withheld risk, returned status, false supplies_inference, refused .ci and finite plugin_std_error for every cell.
Check the mixed restricted difference too. Use two shown treated risks on the boundary fixtures to require joint jackknife or replicate covariance unconditionally. Keep unrelated-fit refusals.
Bypass _derived_refits with shared_jackknife and shared_replicates to recreate the false refusal. Also patch only after fitting to isolate contrast. Dropping all records must break the shown pair. Restoring reads_refits changes nothing.
Compare all shown estimates, curves, joint covariance, failed sets and intervals bitwise to base on both routes. Include current round trips and supported restricted-mean replay. No production or documentation edit.

## X366 · S2 · Leaves the batch

n366.py uses test_projection_fold_rank.py. Set d=frame([1]).assign(wt=1.0) and d.loc[FOLDS[1],"wt"]=0. The fixture has 300 rows, seed 0, five folds and V=1 only on row 1.
For cv in False, True and a in ate, att, atc call fit(d, columns=dict(weights="wt"), targeting_scheme="fold", cv_evaluation=cv, estimands=(a,)).single() without a working model.
Read estimates[a] and cv_targeting.fold_evaluated[a]. For the interval check print x.ci in place of the attribute list in n366.py. With evaluation off the pooled ATE is 1.2053125583322495, SE 0.12782800282888748, CI (0.9519555581236433, 1.4617793774500716). The side ATE is NaN.
With evaluation on both ATEs are NaN, headline SE is NaN and .ci returns (NaN, NaN). ATT and ATC each raise ZeroDivisionError for zero total weight in both modes.
estimators/tmle.py:11448–11478 skips the solve but keeps the fold. Ordinary evaluation still reads it and _average_over_folds accepts a present NaN. Line 10368 selects the fold average only with cv_evaluation=True.
inference/influence.py:3576–3582,3675–3691 supplies inference under influence_curve even with experimental support. Baseline strata already refuse fold targeting. Skipping a fold changes the equal 1/V estimand. That decision remains open outside N.

## X368 · S4 · Configuration JSON

Confirmed. n368.py called _draw and _replicate once at trial 0 for point T1, longitudinal L1, band PJ1 and sampled I2-F (smoke stream for sampled).
All four raised TypeError because JSON cannot serialize frozenset. n368b.py passed the continuous-survival design test's small fit through trial_configuration and _configuration and got the same error.
The offending field is FitConfiguration.uncounted_models. Keep the library's immutable set and its meaning. No run or study design needs changing.

In tests/studies/evidence/replication.py add configuration_json(payload) with json.dumps(payload, sort_keys=True, default=...). Convert only set and frozenset to sorted lists, including nested values. Raise TypeError otherwise.
All five writers already import that module. Replace only the fit configuration dumps. Leave comparison dumps on decoded objects alone. Keep the library type, other JSON defaults and every other field.
Under tests/studies change _replicate in refuter_calibration_point_properties.py, refuter_calibration_longitudinal_properties.py and refuter_calibration_band_properties.py, plus trial_rows in refuter_sampled_properties.py.
One additional writer beyond scope is refuter_calibration_continuous_survival_properties.py. Encode the entire _configuration payload with its law intact.
Document the representation and one run per cell_configurations call. Keep fresh outputs and checkpoint roots per generation. replication.py:282–296,618–635 keys reuse by implementation, label, cell and replicate without schema.
Read each committed generation independently. Never append new rows to an old batch, resume across the change or compare generations' strings. No migration, rerun or artifact update.

Use the five existing fast design modules below. In the first four call _replicate(*args, _draw(*args)) once with args=(cell, 0) as above and append "smoke" for sampled. Require nonempty readings and decode the configuration.
In the fifth run _replicate("size", 0, _draw("size", 0)) once. Check each reading against its own estimand and law. Keep the cheap _small_fit() through trial_configuration for RD.format(cause=1,t=2.0) and _configuration as the isolated mutation witness.
Capture the pre-encoding mapping and readings. Compare each field and value independently, allowing only sorted set representation. Cover empty and nonempty immutable and mutable sets, insertion permutations, nested keys and an unsupported object.
Restore plain dumps at each writer in turn. Every trial must fail. A string fallback or discarded field must fail the decoded comparison.
Feed cell_configurations separate complete synthetic batches with and without the set field. Cover all required cell keys, event extrema, survival shares per law, sampled partners and permitted sparse-arm variation.
Both reads must succeed. Mix generations in one cell or vary a fixed axis within a run and require RuntimeError. Ignoring the axis or pooling runs must break these controls.
Weights, clusters, strata, missingness, resampling and policy settings pass through unchanged. No fit, bootstrap, replay or saved-result reader changes. Check provenance module lists and unchanged committed bytes.

## X373 · S3 · Leaves the batch because a fitted result moves

The ordered dose-response then threads-per-fit run in one process passed 158 tests with nine worker-dependent or parallel cases deselected for the process cap (order3.txt). Disabling joblib multiprocessing in an earlier run distorted the memory test. It passed with normal joblib.
In a fresh interpreter n373b.py imports test_threads_per_fit as t, primes learners._threads._controller() before importing torch, sets torch to 4 and replaces t._openmp with a spy returning torch.get_num_threads() and recording every OpenMP pool.
t._frame() uses default_rng(0), 300 standard normal pairs, A drawn with probability expit(W1) and Y = 0.5 W1 - 0.3 W2 + 0.5 A + standard normal noise.
Set log_path to the Path of nlog in tmp. Call t._fit(t._tmle(log_path, shift=.04, threads_per_fit=2, n_jobs=1)).single() with three folds, seed 0 and bounds (-30,30). The regression adds .04 times the thread count observed during fit to predictions.
Stale vcomp/libiomp counts were 2/4 and ATE 0.3897207026163596. Assigning _CONTROLLER = _ThreadpoolController() after import gave 2/2 and 0.4369222891989777. Calling refresh_thread_pools() gave 2/2 and 0.4369222891989777.
Torch returned to 4 on this calling thread each time. Reading only the first pool hides the defect. A count-dependent learner can move on fit, prediction or refit. The built-in wrapper sets its own count. Loading stored numbers does no fitting.

The remaining evidence concerns two distinct issues. _controller returns before _acquire locks state. With controllers over A and A+B, pause one entrant after selecting A. Another can refresh before the first installs its root.
If the second then applies A+B while the A root survives, its B limit can outlive both. Events and a lock probe distinguish blocked selection from that gap without sleeps.
_before_fork orders _CONTROLLER_LOCK before _STATE_LOCK. Atomic selection, application under _claimed, root installation and stack append require that order without recursive locking.
A completed torch identity is visible in sys.modules without an import. Partial imports and explicit refresh during an active stack cannot safely replace the controller. The next empty-stack entry is the safe boundary.
Even a fixed controller has a separate restoration issue. _release reapplies the survivor on the departing thread and the last exit restores the first root on the last thread.
For a witness with shared and thread-local fake pools, let two live threads start at local counts 4 and 6 and enter limits 2 then 3. On first-in first-out exits the code predicts local 3 and 4 instead of 4 and 6.
Only each entrant's own read after exit distinguishes those outcomes, including on exceptions. A shared pool can restore perfectly. This schedule is source reasoning, separate from the measured single-thread runs.

## X377 · S3 · Mixed visits in balance checks

Confirmed. n377b.py used mixed_frame(600,3), a dose shift at visit 2 and zero weight on the last flag level. LTMLE and SDR each gave 0.9307903839206969 instead of 0.9308670894706669 on the first positive row.
With a third flag level on rows 0 through 70, balance_components and longitudinal_members both raised AssertionError on both engines, two cells for three fitted columns.

In validation/_learner_longitudinal.py change only _mixed_factor's codes[rows] cell enumeration. Use the unweighted risk mask from data.regimen_masks(data.treatment), uncensored and event_free at time minus one, as in longitudinal/sequential.py's fit_mechanism.
Keep the same categorical component order, zero fill, integer codes, sorted tuples and lookup as _mixed_node_inputs and NodeLayout.cells. Do not build branches or reevaluate policies. Keep the column assertion.
Retain the passed positive-weight rows in NodeModel, node_ratio and the moment calculations. Keep classifier and genuine single-cell omissions. Do not change _at_risk globally or alter a fitted numerator.
Correct balance_components' positive-cell requirement and _mixed_factor's docstring. Explain the two row sets in docs/technical-reference/validation-methods.md.

Extend test_learner_assessment_longitudinal.py's mixed_fit for both engines and 2 and 3 cells. Independently index the fitted column by observed flag and divide the stored numerator on every positive row. Check natural ratio one and a nontrivial shifted ratio.
Restore the weight filter to drop the factor or trigger the assertion. Make the middle cell weightless and permute columns to break the rowwise check. Include multiple categorical parts and a code seen only outside risk.
In test_weight_calibration_longitudinal.py inspect _mixed_members through longitudinal_members, indicators, probabilities, included rows and expected counts. Admit zero-weight rows into moments as the mutation. Preserve any public weighted-history refusal.
Use clustered nonuniform weights and censoring before visit two to distinguish all rows from at-risk rows. Compare after save/load and supported bound replay. Check a full bootstrap, jackknife and survey refit parent where admitted, and the existing unsupported SDR refit refusal.
These paths do not estimate cells anew in the reader. A refitted panel supplies its own risk mask. The fast bootstrap excludes mixed nodes. No baseline-stratum branch.
Require identical fit bytes for all numerical fields, support, mechanism and draws. Compare every other balance table to base, including unaffected visits in the witness, ordinary mixed density, classifier, one cell, discrete, dose, held, point and over-time cases.
Use the frozen table fixtures plus the paired comparison below, including column order, member keys, omissions, masks, effective counts, bands and flags. Allow differences only for the affected factor and its dependent diagnostics.

## X378 · S3 · Names after suffixes

Confirmed. n378.py ran test_fitted_policy.py's fitted regimen and a zero shift named "fitted, fold average" on lawq.sample(600,11). Only one key survived.
In forward and reverse order the printed LTMLE estimates were 0.639 and 0.733. SDR gave 0.639 and 0.730. Reject the ambiguous declaration. Never pick a winner, rename a target or change a successful unambiguous fit.
n378b.py found both previews accepted. Point TMLE raised ValueError only after three fitted-policy calls of 400 rows. With terms x and x][S=0 the stratified MSM hit _claim_names at msm[x][S=0] after fitting. Four ordinary terms gave twelve keys.

Check final names once per declaration list, before fitting. Map each final name to its first position and raw label. Raise DataError naming both declarations and the common final name. Retain existing raw duplicate and invalid-target checks.
In longitudinal/regimen.py use _check_tuned_declarations before any source fits. Include ordinary Regimen entries before their continue. Apply FOLD_AVERAGE_SUFFIX exactly when _regimen_target says fold_average, as _resolve_tuned_plan does.
Both _preflight and _preflight_policies call this gate. Compare outside the loop's progressively rewritten labels, including a later ordinary entry. No change to reference lookup, assignment or plan keys.
Point TMLE has two name sets. Substituting "fitted [fold 1]" in n378b.py let preview pass, then fit raised DataError after three calls of 400 rows. The expanded list contained fold 1 twice.
In estimators/tmle.py run the report check in _check_policies for every declaration list, outside the data-dependent branch and before vector or deferred returns. Keep refuse_tuned_compositions first where applicable.
Share spelling with estimators/_tuned_policies.py's resolve_point_policies. FittedPolicy takes only FOLD_AVERAGE_SUFFIX. A tuned map adds STRATUM_SUFFIX with baseline strata, then the fold suffix for _policy_target == "fold_average". Include joint tuned components. Ordinary maps keep their names.
Check marginal and stratum keys for each reportable level with parameter_name and stratum_alias. Ordinary x and x][S=0 both produce ey_policy[x][S=0] when S=0 is reported.
Separately check the expanded list per realized draw. For fitted and fold-average tuned policies expand the raw name to "x [fold k]" for k=1 through folds.n_folds, exactly as interventions/fitted.py and resolve_point_policies do. Keep ordinary and population names as expanded there.
Use separate owner maps for report and expansion. Never compare across stages or generate absent folds. Include supplied, capped and frozen splits. Keep check_point_tunings outcome, one-fold and validation mass checks including each stratum.
_check_policies runs before _repeat_draws and in_sample_policies already fits tuners. For a list containing any fold target, split out the map-dependent checks for the whole list and defer them until every realized draw passes expansion in _repeat_draws. Keep fixed checks and configuration-only refusals.
Run deferred checks once per original preflight before _plan_policies or nuisance fitting, preserving preview deferral of learner-backed tuners. Cover scalar and vector branches. Reuse the realized draws without drawing seeds twice.
Keep memory and composition gates, refit preflight and existing validation of returned maps. A check only in resolve_point_policies misses previews and runs too late.
For stratified MSM and effect modification use _preflight_projection_rank rows.terms. Compare every marginal coefficient with every stratum key and check across strata.

Use the actual stem and data.stratum_label. Stream keys through the owner map, without building design matrices or new per-row data. Keep memory guard order. Check only names produced, without forbidding punctuation. Keep _claim_names as a backstop. Longitudinal MSM appends the cause to distinct terms. _preflight already excludes CAUSE_INFIX inside causes, and _refuse_fold_average_compositions excludes a fold-average MSM.

In test_fitted_policy.py try both declaration orders in preview and fit on LTMLE, SDR and point TMLE. Spies on policy calls, learner-backed tuners and nuisance fits must stay at zero. Remove the gate or move it after tuning to break these checks.
In test_fitted_policy.py and test_point_tuned_caps.py try x beside x [fold 1] both ways for fitted policies and fold-average caps. Require preview and fit refusal with zero policy, tuner and learner calls. Include a learner-backed cap.
Accept x [fold 4] on three realized folds. Include a supplied split and a capped count. Replace realized with nominal count or skip expansion to break these tests.
In test_policy_map_label.py try both orders of the ordinary S=0 collision and a valid near miss. Restrict the check to data-dependent policies to break it.
In test_point_tuned_caps.py and test_point_tuned_components.py try each suffix and both together with baseline strata, weights, clusters and missing outcomes on admitted paths. Drop or reverse one suffix as the fault. Include near misses with the same punctuation.
In test_projection_fold_rank.py use the bracket collision, a clean stratified MSM and conditional contrast, with zero-weight rows and recorded-outcome masks. Bypass preview only and require parity to fail. Keep cause and working-model refusals in test_longitudinal_msm.py.
Check valid censored panels and explicit reference labels in test_fitted_policy.py. Exercise a weighted stratum whose training rows lose a level in test_point_tuned_caps.py. Keep the existing mass refusal distinct from a name collision. Compare names in estimates, mechanisms, plans and balance rows, tuner calls, seeds and full numerical results with base. Test current save/load and replay of accepted maps without refitting the policy on load.
Fold targets refuse bootstrap and repeats. The longitudinal frequency path excludes these policies. For admitted population and projection fits check point bootstrap, jackknife and survey refit on the valid controls and invalid parent before resampling. Preserve unsupported compositions.
Update docs/user-guide/policies.md and longitudinal-plans.md and the working-model name docs with a collision and a distinct example. Do not change the public naming convention.

## X379 · S3 · Leaves because recovery changes successful fits

n379.py used default_rng(0), 400 standard normal w, q=expit(-4+.1*w) and Bernoulli(expit(w)) treatment. ParametricMechanism().fit(q[:,None], a) exhausted 100 steps. The 157 sorted treatment changes exclude a separating cubic.
The centred cubic converged in 8 steps with centred score norm 9.992007221626408e-18. Treatment 1[w>0] failed the singularity check at reciprocal condition 6.11e-13 against 1e-12.
parents.py patches only learners.parametric.logistic_newton in memory. For default_rng(0) draw 400 standard normal x, Q=expit(x), A Bernoulli(Q), Y Bernoulli(expit(x+A)).
Force DataError on one call. In the recovery run only, solve that call on powers of the weighted-mean-centred logit and translate the polynomial back. Every other call uses the original solver. These are forced failures, separate from the natural stall.
Fit a discrete classification SuperLearner to Q and A with DummyClassifier and ParametricMechanism, three folds and seed 0. Call 1 fails on fold 0. _cross_validate drops poly, leaving null with first prediction 0.4525. Recovery keeps both, selects poly and gives 0.469098318187478.
Fit TMLE for ATE with Q as covariate, logistic outcome, ParametricMechanism treatment, cross_fit=False, simultaneous=False, seed 0, one job and ten bootstrap draws. Call 2 fails on the first resample.
inference/bootstrap.py:_run_draws drops it. Both fits return ATE 0.18972393843367058. Recovery changes failures from 1 to 0 and the attached percentile interval from (0.13336249043161316, 0.24065980913148943) to (0.11943020201887228, 0.24059751172539362).
A failure-only retry thus violates bitwise neutrality. Even a failed retry exposing a private subtype changes the warning because super_learner.py records type(error).__name__. The public failure is DataError.
For separate numerical review, the candidate idea is centring only on exhaustion after singularity checks, with the clipped basis, same weights, step and halving rules, translated coefficients, finite raw score and original scaled information check.
A tiny centred score and one singular example leave complete and quasi separation through actual recovery unproved, including positive-weight separation with zero-weight counterexamples. An initial singularity is outside the proposed retry.
n379b.py found identical float.hex coefficients across the two unchanged trees for weighted mechanism, outcome, EP debias with offset and EP final_stage log ratio (4, 4, 4, 2 coefficients). All refused separating targets. Those controls cannot certify enclosing fits.

## Order and proof

Capture controls first. Build X363, X365 tests, X368, X377 and X378 in that order. Record each row's witness, failing mutation and unchanged controls separately. Repeat shared checks after integration.

Use fresh sequential Python processes, identical packages, fixed native counts and the same fixture seeds. Put the absolute source and root of the checkout under test first, assert cleverly.__file__, and isolate base from tmle. Keep caches, dumps and faults in tmp. At most three processes.
Run only the named cases and their mutations. Capture ordered names, scalars as raw bits, array dtype, shape and bytes, table index, column types and missing masks, statuses, support records, curves, covariance, intervals, bands, diagnostics and draw failures. Compare recursively, without tolerances or rounded summaries.
For balance, capture complete tables at the public assessments and the two internal readers on each selected fixture, including all results from parametrized cases. Compare even the unaffected rows of a changed table by key, preserving order. A one-bit perturbation to a control must fail the comparator.
Do not use pickle bytes as a numerical oracle. Compare current-version round trips within each checkout. No old artifact loads, suite sweep, canonical rerun or registry edit. Stop a row for any unintended difference or need for new statistics or validation.

## Shared files

Check overlapping edits to the following files before building. Repeat affected comparisons after integration.
X363 owns the sparse support passes and draw carry and restoration in longitudinal/estimator.py. Limit inference/influence.py to the component docstring. X365 shares longitudinal fixtures but changes only tests. Leave inference/results.py alone.
X368 shares tests/studies/evidence/replication.py across all five writers. X377 owns validation/_learner_longitudinal.py. X378 uses longitudinal/regimen.py, estimators/tmle.py and estimators/_tuned_policies.py. Coordinate mixed-policy fixtures and preview guards with X377.
No changes to fold estimates, thread controllers or Newton solves.

## Test files found by search

Under tests/unit, select the relevant cases in the following files. The lists include callers, guards and tests that review functions. Select only cases exercising these paths, with no workers. Do not relax a guard, expand an exemption or run a whole tier.

- X363 uses test_arm_leverage_compositions.py, test_arm_leverage.py, test_support_reason_text.py, test_support_label.py, test_support_surfaces.py, test_measured_targets.py, test_outcome_floor_witnesses.py and test_outcome_floor_routes.py.
  Include test_cluster_jackknife.py, test_replicate_weights_longitudinal.py, test_longitudinal_repeats.py, test_longitudinal_truncation_refit.py, test_longitudinal_bounds.py, test_ltmle_bootstrap.py, test_longitudinal_projection_pieces.py, test_restricted_mean_estimand.py, test_serialization.py and test_unseen_history_status.py.
  Check test_bootstrap_fast_path.py, test_longitudinal_design_rows.py, test_clustered_cross_fitted_ltmle.py, test_longitudinal_fold_assignments.py, test_estimand_floors.py, test_design_width_longitudinal.py, test_g14_width.py, test_truncation_label.py and test_longitudinal_node_bounds.py.
  Include test_hazard_msm.py, test_hazard_multinode.py, test_hazard_node_bounds.py, test_hazard_survival_law.py, test_hazard_targeting_rules.py and test_unseen_history_shared.py where they exercise replay.
- X365 uses test_cumulative_bound_omission.py, test_cumulative_bound_omission_reach.py, test_event_free_node.py, test_boundary_node_variance.py, test_isotonic_projection.py, test_restricted_mean_estimand.py, test_cluster_jackknife.py, test_replicate_weights_longitudinal.py and test_longitudinal_cluster_status.py.

- X368 has test_refuter_calibration_point_design.py, test_refuter_calibration_longitudinal_design.py, test_refuter_calibration_band_design.py, test_refuter_sampled_design.py and test_refuter_calibration_continuous_survival_design.py.
  Their corresponding _registry.py files and test_study_provenance.py read declarations or evidence. Do not regenerate absent files.

- X377 uses test_learner_assessment_longitudinal.py, test_weight_calibration_longitudinal.py, test_inverse_weight_calibration_longitudinal_design.py, test_longitudinal_mixed_node.py, test_longitudinal_mixed_node_mutations.py and test_fitted_policy.py.
  Include test_balance_over_time.py, test_balance_time_scale.py, test_balance_time_bands.py, test_balance_point_scale.py, test_balance_bands_designs.py, test_balance_redraw_pass.py, test_covariate_balance_bands.py and test_balance_over_time_continuous_bands.py.
  Check test_learner_assessment_families.py, test_learner_check_cost.py, test_post_fit_assessment_battery.py, test_longitudinal_check_summaries.py, test_mtp_component_atoms.py and test_learner_assessment_dose.py.
- X378 uses test_fitted_policy.py, test_point_tuned_caps.py, test_point_tuned_components.py, test_mtp_tuned_caps.py, test_mtp_tuned_components.py, test_mtp_joint_tuning.py, test_tuning_diagnostics.py and test_simulated_confounding_tuned.py.
  Include test_policy_map_label.py, test_longitudinal_msm.py, test_projection_fold_rank.py, test_projection_compositions.py, test_stratified_refusals.py, test_arm_indexed_stacked_mar.py, test_cross_fitted_missing_off_contract.py, test_unseen_history_share.py and test_refit_configuration_preflight.py.
  Check test_hazard_refusals.py, test_riesz_refusals.py, test_settings_ownership.py, test_keep_learners.py, test_keep_learners_longitudinal.py, test_group_a_experimental_fits.py and test_natural_course_boundary.py.
  Also check test_point_mtp_tuning_design.py, test_tuned_caps_atoms.py, test_scope_tuned_caps.py, test_mtp_interpretations.py, test_density_projection.py, test_replicate_projection_fits.py, test_projection_deciding_outputs.py, test_refusal_paths.py, test_natural_course_crossfit.py and test_population_intervention.py.

- Memory checks include test_point_memory_guard.py (tuner sentinel and projection), test_longitudinal_memory_guard.py (mixed visits, plans and MSM), test_longitudinal_memory_guard_joint.py, test_longitudinal_memory_guard_drift.py, test_longitudinal_memory_guard_pooled.py, test_continuous_longitudinal_memory.py, test_riesz_memory_guard.py and test_baseline_memory_guard.py.
- Check test_planned_fits_parity.py's deferred checks and _planned_fits_support.py, test_planned_fits.py, test_planned_fits_longitudinal.py, test_planned_fits_refit.py, test_planned_refits.py, test_planned_fits_sites.py and test_refusal_codes.py.
  Check test_longitudinal_mixed_node_sites.py's reviewed treatment and level readers, test_design_width_longitudinal_sites.py, test_keep_learners_sites.py, test_assessment_cache_sites.py, test_cluster_centring_sites.py, test_skew_interval_sites.py and test_small_sample_scale_sites.py.

## Answers to the review

- X379 leaves after parents.py changed both the selected candidate and a returned bootstrap interval, with the public error type and separation gaps recorded for separate review.
- X378 now checks ordinary report aliases and actual expanded fold names before tuning, with both orders, zero-call spies and a valid unused suffix.
- X373 stays separate and distinguishes the controller race from thread-local restoration with unequal starting counts and reads on both live threads.
- X363 now requires two actual components, direct support comparisons on replay and load, retained draw restoration and a separate component-free median assertion.
- X365 has twelve natural returns and incomplete coverage, so the row adds tests and fallback mutations while preserving reads_refits and refit_withheld.
- X366 records the exact headline selector and the returned NaN interval under influence_curve, with the pooled and side reports distinguished.
- X368 includes the five authorized writers and a shared encoder, with separate checkpoint roots because the key omits configuration generation.
- X377 retains unweighted risk cells and weighted moments because both readers use _mixed_factor and the frequency shortcut excludes mixed visits.
