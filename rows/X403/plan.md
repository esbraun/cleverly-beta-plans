# X403 — Show one split as a diagnostic

Rev 2 · 2027-01-01 · S3 · Ready to implement

Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Plans c0033762af8be4a051284bddd2967cfa9b2ed17f.
Source anchors below start at src/cleverly. See [the five checks](independent-plan-review-check.md).

## Decision

Selecting one split of a repeated fit is diagnostic use. Give it a point and a descriptive
spread marked “one split”. Remove its interval, test and label at every fold count.
Keep all ordinary reports, eligible solo fits, retargets and existing refusals.
No label work, new caution, warning, option, gate, learner restriction or change to fitting.

Rev 1's probes/reproduce.py found 60/60 split intervals, including 36 at two to four
folds where all 12 solo fits refused. The structural check adds 198/198 supported
split intervals at two folds. A disclaimer leaves these callable. On the inference
scale the median rule uses m = median(t) and median(v + (t − m)²) before subsequent
adjustments (inference/influence.py 6246). A single v lacks the other displacements.
The same boundary covers means over learned rules. Project only on access. All
calculations keep exactly the same ordered inputs, hence zero change in statistical error.

## Inventory and boundary

Scan annotated fields and their types for repeat, draw, split, fold, partition and node
storage. Follow inheritance, nested records, extra mappings, accessors and replacements.
Cross-check estimators/serialize.py 63. K denotes realized folds and R stored splits.
Only the first four own full repeated estimates.

| Class | Public access | Base fit | Rev 2 |
| --- | --- | --- | --- |
| TMLEResult | repeats[r].estimates, .inference | K5 R3, 15/15 supported intervals. CTMLE and AdaptiveIPTW each withheld 3/3 but expose plug-in intervals | PointSplit and diagnostics |
| RieszResult | inherited repeats, stacks[r] | K5 R2, 2/2 intervals | PointSplit, stages unchanged |
| LongitudinalResult | repeats[r].estimates | LTMLE, SDR, IPSI K5 R3, 3/3 intervals each | LongitudinalSplit |
| StructuralNestedMeanResult | repeats[r].estimates | K2 R11, 66/66 supported intervals in one fit | StructuralSplit |
| BlipProjectionResult | folds, node_fit(t), node_fits[i], node_fits.slim | K2 shared split, 4/4 node intervals | NodeSplit at K2–4, hide slim for every K |
| EffectCurveResult | fit.repeats, model.draws | K3 R3 projection, nested fit and coefficient arrays | project nested fit, retain arrays and curve band |
| AdaptiveTMLEResult | fit.folds | K3 assignment | unchanged |
| DoseResponseResult | nuisance_record.folds | K5 assignment | unchanged |
| MediationResult | nuisance.folds | K5 assignment | unchanged |
| ContinuousSurvivalResult | record.censoring_steps.fold | K5 fold indices | unchanged |
| ContinuousLongitudinalResult | record.step_runs[i].fold, record.treatment_rows.fold when present | K5 fold indices | unchanged |

Blip and the five assignment-only engines rejected R=3. Fit those at one split.
TMLEResultSet and retained ranking fits expose their member results. Keep CVTargeting's
pooled and fold-evaluated combined estimates, fold scalars, extra["learned_rule"].splits
and ProjectionDraw (effect_curves.py 484) unchanged. None supplies a separate split CI.
Bootstrap and multiplier draws are different quantities. Counts alone are out of scope.

## Public records

1. Rename only the result tuple field to `_repeats` at estimators/base.py 828,
   longitudinal/estimator.py 2731 and longitudinal/structural.py 4808. Preserve field
   order, defaults and keyword-only flags. Hide private storage from repr. RieszResult
   inherits it (riesz/result.py 203,299). Property `repeats` returns the original tuple
   for length 0 or 1. For length ≥2 return fresh views in storage order every time,
   even for identical splits, supplied folds, failures and even R. Never use requested R.
2. Beside inference/results.py 2143 define SplitPoint and one shared map projector.
   Use frozen slotted dataclasses for every new record, fixed context="one split"
   with init=False, visible in str and repr including detached points and diagnostics.
   Preserve None, keys, order, omissions, signed zero and nonfinite values. Copy maps
   for estimates, psi and diagnostics. Reuse existing arrays, nuisance objects, fits,
   fluctuations and learners. Never cache views. Only NodeSplit may keep a private plotting fit.
3. SplitPoint has only context, psi=float(e.psi), scale=e.scale,
   plugin_spread=e.plugin_std_error and spread_scale. Print all five with field names.
   Follow inference/influence.py 243,3602,4002–4021 in this order.

   | Condition | spread_scale | Meaning |
   | --- | --- | --- |
   | e.transform is present | "transform:" + e.transform.name | psi is reported, spread is on the named forward scale, including log and custom transforms |
   | otherwise scale equals "ratio" | "log ratio" | RR and OR are on their natural scale, spreads on log RR and log OR |
   | otherwise | e.scale | level, difference or fraction, same units as psi. A contrast returning a log directly already reports log units |

   Never infer from aliases, call a transform, take another log, use interval_scale,
   invert a spread or construct limits. A derived report remains a full estimate.
   No delegation, components, inference, support, evidence, row, label, cautions,
   assumptions, CI, plugin_interval, std_error, test, p-value or summary on SplitPoint.
   Unavailable attributes raise AttributeError.
4. Define PointSplit and SplitDiagnostic next to RepeatFit (estimators/_nuisance.py 1233–1333).
   Keep context, estimates, nuisance, fluctuations, folds, seed, psi and diagnostics.
   Key diagnostics like the original inference map. SplitDiagnostic holds context,
   source_status, spread, curve, uncorrected_spread from status, se, curve, shipped_se
   plus spread_scale from the matching point, "unknown" without a point. Preserve None.
   Print the scale. Source status grants no inference. Keep these raw spreads distinct from plugin_spread.
5. Define LongitudinalSplit beside LongitudinalRepeat (longitudinal/estimator.py 2317–2332).
   Keep context, projected estimates, folds, seed, fits, mechanism, msm_fits,
   fold_mechanisms, isotonic_moves, initial_hazards, learned_regimen, joint,
   fitted_learners and at_risk_mechanism. Omit replay_recipe and replacement metadata.
6. Define StructuralSplit beside StructuralRepeat (longitudinal/structural.py 1673–1688).
   Keep context, projected estimates, folds, seed, coefficients, psi_curve, pure_curves,
   structural_diagnostics, fold_redraws, learner_redraws, their sum redraws and
   fitted_learners. Omit reference_design. Preserve the parent folds and learner refusals.
7. In longitudinal/blip.py 1698,2670–2732,2800 keep NodeFits as `_node_fits` with
   its slim storage and weak rebuild cache. Expose a lazy sequence without slim.
   On access rebuild through NodeFits. If learners/crossfit.py 1641 few_folds holds,
   return NodeSplit with context, data, folds, projected estimates and only a private
   repr-excluded _fit for plotting. No forwarding, estimator, repeats, result methods
   or raw lookup. Otherwise return the rebuilt fit. Use one indexing path for negative
   indices, iteration, tuple slices and node_fit via _node (2970,3047). Preserve errors.
   No eager sub-panels. Keep parent coefficients, inference and assessments.

## Internal migration

All calculations in src use the original objects, including nuisance-only reads,
identity tests, length checks and getattr/hasattr. Only plotting.repeats may read
the public repeats property (plotting/_diagnostics.py 1243,1252). Keep its points
and combined limits. Use _repeats for every line in the inventory below.
No fallback to public records. Leave estimator options,
configuration counts, CVTargeting.repeats and unrelated fields alone.

Rename result constructor and replace keywords in estimators/tmle.py 1673,1742,5626,
estimators/two_phase.py 1715, exposure_ranking.py 515, longitudinal/estimator.py
10474,10483,12938, longitudinal/structural.py 2439 and study.py 9994.
Rename validation/longitudinal.py 1454 _FittedDraws.repeats too. Preserve raw
RepeatFit, DrawInference, LongitudinalRepeat and StructuralRepeat and all stamping,
including carry_support (inference/influence.py 1551), _following_report and
_own_estimates (longitudinal/estimator.py 2374,2391).

The base has 218 distinct lines of repeat reads to migrate in 54 files.
Use the enclosing symbols after rebasing. Scan attributes, literal field names,
aliases, dataclass fields and keyword arguments again after the edit.

    _planned_fits.py 2143
    assessment.py 2698,6811
    estimators/_oat_stack.py 1034
    estimators/_point_summary.py 709,992,1371
    estimators/base.py 880,889,899,904,927,960,1009,1180,1224,1541,1616,1706,1738,1752
    estimators/drtmle.py 383
    estimators/iptw.py 2384,2386,2388
    estimators/serialize.py 114
    estimators/tmle.py 1558,1664,1699,1732,5654,5721,5722,5725,5902,5907,6119
    estimators/two_phase.py 1709,1913,2185
    exposure_ranking.py 493,512
    inference/replicate.py 548,550
    interventions/learned.py 892,899,967,976,981
    learners/crossfit.py 1612
    longitudinal/_structural_summary.py 251,252
    longitudinal/_summary.py 123,846,897,977
    longitudinal/blip.py 703
    longitudinal/estimator.py 2768,2778,2783,2788,2793,2798,2803,2808,2813,2818,2823,2834,2860,2873,3230,3297,3848,7883,8461,12926,16971,17056,17356,17365,17410,17444,17455,17459,17575,17581,17630,17664,17677,17681
    longitudinal/structural.py 4838,4860,4884,4907,4918,5112,5277,5284,5297,5360
    longitudinal/weights.py 425
    plotting/_diagnostics.py 2123
    plotting/_overlap.py 358,377,453,455
    plotting/_overlap_time.py 206,318,441,503
    plotting/_riesz.py 112,161,167,288,320
    plotting/_weights.py 289,306
    riesz/assessment.py 97
    riesz/engine.py 744,759
    riesz/longitudinal.py 1324,1336
    riesz/persistence.py 99,311,312
    riesz/report.py 192
    sensitivity/_derived.py 53,174
    sensitivity/_outcome_moments.py 121
    sensitivity/_rule_bound.py 128
    sensitivity/_simulated_confounding_learned.py 177,237,338
    sensitivity/_simulated_confounding_longitudinal.py 712,727,863
    sensitivity/balance.py 577,905,1031,1109
    sensitivity/balance_time.py 1768
    sensitivity/marginal.py 639,1690,1835
    sensitivity/missingness.py 347,348,760,888,961,966,1524,1657,1703,1706,1722
    sensitivity/omitted_variable.py 528,560,618,671,707,1080,1131,1136,1468,1518,1522,1536,1580,2009,2500,2605,4399,4644,4890,4909,4911,4957,5002
    sensitivity/positivity.py 1541,1780
    sensitivity/simulated_confounding.py 1273
    study.py 4483,9985
    validation/_fit_record.py 485
    validation/_interpretation.py 514
    validation/_learner_assessment.py 708,1182,1279,2394
    validation/_learner_cost.py 123,144
    validation/_level_placebo.py 89,307,308
    validation/_planned_refits.py 681
    validation/_structural_refute.py 157,190
    validation/drtmle.py 681,885
    validation/longitudinal.py 990,1248,1458,1462,1916
    validation/refute.py 4446,6311,6531,7497
    validation/score.py 687,853,898,916,998,1002,1049,1118,1123

For node readers use _node_fits in longitudinal/blip.py 3137,3177,3179,3274,3277
(keep slim reads slim), longitudinal/_blip_summary.py 156, assessment.py 6489 and
validation/{_learner_assessment.py 800,987,1134, _learner_families.py 1559–1599,
_weight_longitudinal.py 1299, _weight_refusals.py 217}. No new fitted kind.
Add a private NodeSplit unwrap in plotting/_core.py by the redirect at 2054.
Use it before dispatch only for overlap, weights, calibration and learners
(_overlap.py 334, _weights.py 250, _diagnostics.py 519,968). Keep the parent
redirect and remove the promise of a LongitudinalResult. Keep the X82 refusal at
assessment.py 841. Direct full nodes to node_fit(t).diagnostics.refute(...) and
low-fold nodes to the four plots. Update _summary/vocabulary.py 6250.

## X413 integration

Apply guide/cautions.md §§4–5. X391 is part of X413. The fold issue keeps its
ordinary interval with a thin_data caution under X413's fold rule. No new veto.
Until that branch lands leave today's labels, floors, warnings and statuses intact.
Where X413 adds ParameterEstimate.cautions and .assumptions (inference/influence.py
2444), keep both tuples on full private estimates through replacement, narrowing,
combination, saved results, derived estimates and replay. Never copy them to views.

X413 owns split counts, the half-of-shown-splits rule, unions for derived reports,
assumption notes, exports and annotation-only comparison exclusions. After either
merge order point its split readers at _repeats before projecting. Test one of three
and two of four marked splits, fold side reports, a ratio, contrast, band, bootstrap
and reload against X413 alone. Change just the annotations and require the same
_cache_token (3923), median comparison and _exact_replay_equal / _fitted_replay_matches
(longitudinal/estimator.py 17119,17147). Keep any existing withholding independent.
X384's variance work also consumes full records. Compare against the rebased parent.

## User guidance

Replace the draw remedy in inference/results.py 1924, estimators/base.py 1190 and
docs/technical-reference/longitudinal-tmle.md 3783. Retain the other valid alternatives.
Use “For inference on a drawn split with at least five realized folds, fit separately
with repeats=1 and random_state=result.repeats[r].seed, subject to the fit's own checks.”
Explain that supplied or frozen splits need the actual matching folds as well as the
seed. Do not promise identical fits after redraws or other seed-dependent selection.
TMLE.retarget remains available where eligible (estimators/tmle.py 10003,10057).
For LTMLE, SDR and IPSI show the separate fit. At five folds draw 1's seed
1529665512 reproduced point and CI exactly for all three on test_few_folds._frame().

Update result, repeat, node, plot and Riesz docstrings. Under docs change
architecture-invariants.md 373 and technical-reference/longitudinal-tmle.md
3689,3752 to distinguish private status from public diagnostics. Cover the same
route in api/results-assessment.md 81, user-guide/methods-learners.md 1161,1176,
longitudinal-estimators.md 340,399–401,491,660,702–748 and technical-reference/
{cv-tmle.md 254,806,1112, collaborative-tmle.md 1238, adaptive-iptw.md 247,
structural-dynamic-effects.md 209,470,479, blip-projections.md 129,390,431}.
Update user-guide/plots.md 88 and api/plotting.md 150. Show a repeated TMLE with
RR, print result.repeats[0].estimates["rr"], result.repeat_spread() and
result["rr"].ci. Distinguish within-split log spread from across-split variation.
Keep examples/interventions.ipynb 729, cross-fitting.ipynb 1273 and plots.ipynb 1445 working.

## Acceptance tests

A. Extend tests/unit/test_few_folds.py with probes/reproduce.py's K=2,3,4,5,10 grid,
R=3 and review-probes/snm_draws.py's R=11 fixture. Verify every point and spread
against the private estimate by bits. Test each class above, including AdaptiveIPTW,
CTMLE, DRTMLE and Riesz. Check detached printing, exact field sets and absent
inference paths, also under withholding. Fail on an injected full estimate.
Test R=0 stored synthetically, R=1, even R, supplied and frozen plans, cluster caps,
permuted duplicates, exemptions and retarget at K=2 and 5. Keep upstream refusals.

B. Run the ratio fixture in review-probes/ratio_scale.py. For first OR require
psi 1.2916362898022973 and plugin_spread 0.2624374196550519 on the pinned stack,
scale="ratio" and spread_scale="log ratio" in both str and repr. RR has the same
scales and spread 0.11814454672442563. Compare bits to each run's raw inputs.
Check transform:log, transform:double with f(x)=2x and inverse x/2, a direct log
contrast and an ordinary difference. Install a throwing forward map after construction to catch any call.
Replay probes/edges.py cases including weights, clusters, scaling, constant outcome,
nonconvergence and loaded nodes. Test missing maps/names, NaN, zero denominator,
empty nodes, stack failure and both CTMLE spreads. Preserve all errors and precedence.

C. Run identical seeded fits on the parent and change. Compare binary64 payloads,
array shapes, dtypes, bytes, names, order, statuses and metadata with zero tolerance
before access, after clearing projected maps, after dumps/loads and save/load.
Compare restored outputs. Archive encoding may change. Include learners kept and dropped,
frozen refits, sliced refuters, bounds, restricted means, CV side reports,
learned-rule means, ranking copies, two-phase and Riesz reconstruction.
Retain full-record tests on private fields including test_fold_targeted_support.py,
test_longitudinal_repeats.py, test_cde_projection.py and tests/diagnostics/x46_sizing/run.py.
Swap a noncentral curve with nonzero displacement and require the joint check to fail.

D. Use test_learned_rule_arms.fit on arms_frame() with weights 1 through 600,
cv_evaluation=False, repeats=3. In sensitivity/omitted_variable.py test _bound_rows
and _fold_norm_limit with the identical private draw 2. Its mean squared representer
2.119307559 and norm 1.677363881 differ from draw 0 (2.364919880, 1.712785622)
and from a copied draw 2 falling back to index 0 (2.133194041, 1.676336972).
Require both inequalities. At the fitted bounds verify the identity shortcut at
longitudinal/estimator.py 16971. Poison public access during internal operations.

E. Exercise node K=1,2,4,5 including name, time, negative index, slice, iteration,
post-load, absent slim, weak cache reuse, panel equality, score and nuisance reports.
Draw all four plots, with a retained learner library and the existing GLM refusal.
Check repeat plot coordinates and combined limits. Run affected tests, static tier,
Ruff, mypy, docs impact, prose, docs build, fast suite and affected tutorial checks
in a complete checkout. No saved-format migration or compatibility alias.
Stop on any changed ordinary report, public bypass or broken documented plot.

## Evidence and study decision

A scratch copy with private fields, migrated readers and projected access matched
20/20 seeded report snapshots against the base, including 138 projected point visits.
Both persistence routes matched. Compared point, variance, plug-in spread, curve,
status, label, row, available CI and p-value, bands where present and repeat spread.
Additional checks included joint covariance, ratios, contrasts, log transform with
null 1, truncation at .01 and .05, and both structural study readers below.
SHA-256 prefixes of matching snapshots follow. These are prototype checks only.

| Fixture | Matched prefix |
| --- | --- |
| test_few_folds frame, GLM K5 R3 seed 0, ey1/ey0/rr/or/ate | 673a9c8d259b525c |
| test_riesz_persistence._point("repeats") | 185bf1477e759cd3 |
| LTMLE always/never on the same panel, K5 R3 | 37d78eba7ff72ac5 |
| snm_draws seed 0 including band | 42c515a4633bb1b7 |
| BlipProjection K2 on that 240-row panel including band | 064921f74493e7d5 |
| test_cde_projection repeated fixture, six copies of its frame, grid W=0,1,2, 1000 multipliers seed 7 | 3e4e2426a6c8c2cb |

Recount by registered artifact directory, manifest study_module_sha256 and available
CSV data rows as in probes/studies.py. The rev 1 screen.csv is historical. Now
253 studies, 253 manifests, 771,700 rows, nine single_draw_reading rows, zero direct
identifier hits under that regex. Its 11 candidate modules reach 51 studies and
29,425 rows. An AST scan of fitted repeat and node accesses gives 43 modules,
119 studies and 291,658 rows including harmless consumers. Dependencies do not
prove execution. The 15 modules below reach 56 studies and 30,219 rows.

In tests/studies use private records for these readers and replacements.

- structural_nested_mean_repeated_properties.py 273 and snmm_few_folds.py 510
  read first-split intervals and within variance. Both fail with public points.
  Keep counts and redraws available. snmm_few_rows.py 556 and snmm_clustered_thin.py
  482 need reference_design.
- longitudinal_repeated_crossfit_properties.py 381,407,456,576–593, curve_levels_replay.py
  508, policy_ratio_interval.py 650–651 and evidence/simultaneous.py 471,478 need
  estimates or replacement. canonical_shift_policies.py 272,277 replaces a result too.
- blip_projection.py 679,692 and msm_cumulative_bound.py 639,641,749 need full nodes.
  Use f._node_fits[f._node(t)] on f for named lookups and private nested repeats.
- _learned_rule_split_mean_law.py 162, ctmle_oat_per_arm_parametric_crossfit_properties.py
  171–172 and ctmle_oat_per_arm_parametric_extensions_properties.py 192–193 need
  inference records. missingness_tilt_inference.py 338–339 passes a RepeatFit.
  Keep pure point, fold, count and nuisance-only study consumers public.

913 files absent across the 253 directories. In longitudinal_repeated_crossfit and
structural_nested_mean_repeated the missing replicates.parquet and
property-replicates.parquet prevent counting or comparing individual draws.
The latter also lacks pilot/readings.csv.gz and property-failure-witnesses.parquet.
No gate, sparse replicate or new coverage claim was tested. Before merge exercise
the migrated writers including the 17 longitudinal cells from probes/impact.py.
Keep every gate and statistic unchanged. Diagnose and reclassify any difference.

Presentation only. Zero study reruns, zero new screens, zero regeneration CPU hours.
Implement storage and readers together, then views, plot adapters, tests and docs.
Review the finished change before merge.
