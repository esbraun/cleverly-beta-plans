# X421 — Ignore zero observation weights in treatment densities
Rev 2, 2027-01-01

## 0. Sources read

Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Source anchors below start at src/cleverly.
Plans 340eeb945cb46a2ce46e6de07289d9bc318c645c. X421 row.md:12–14 and independent-plan-review.md findings 1–6 settle scope.
X415 independent-plan-review.md:37–47 names the battery cell. X413 mapping.md:81 and build-report-2.md:39 locate the caution reader.
CLAUDE.md, docs/architecture-invariants.md:33,86,1099 and docs/roadmap.md:229,368 give the independent check, default and weight contracts.
docs/technical-reference/dose-response.md:93–126,277–289,323–329 gives the gradient, assumptions and support.
docs/technical-reference/longitudinal-tmle.md:1314–1338 gives the tail rule.
docs/development/testing-strategy.md:140,315 and method-benchmarking.md:680–713 govern tests and reruns.
Apply guide/science.md, early-challenge.md, studies.md:246,308,344 and cautions.md §§4–5.
X415 plan.md:145–184,221–231 gives the comparison. X423 scope.md gives the reuse sites. No claim depends on the absent X382 or outside literature.

## 1. Scope

S3. Correct empirical binned treatment densities and their support readings. Keep data, predictions, folds, design, n and curves aligned (data/weighting.py:151).
The pre-fit range refusal was chosen in row.md, 2027-01-01. It removes a whole curve if only excluded rows span its interval.
At estimators/dose_response.py:1109 with any zero use DataError with this template, all four bounds formatted g.
“the dose interval [L, U] must lie inside the observed dose range among rows with positive weight [lo, hi]: the fitted density is zero outside it. Declare the interval with a margin inside the expected range.”
Accept equality. Keep the old text without zeros.
No new refusal for policies or MSMs. No new option, weighted quantile, classifier, split, outcome, label or variance change.

## 2. Rule and argument

Add private positive_rows(weights, rows=None) in data/weighting.py after validation (data/validate.py:607).
For aligned 1-D observation weights return rows unchanged if all positive, else return weights>0 intersected with rows (None means all).
Both signed zeros fail. No cutoff. Use current analysis weights, never kernel signs, intervention probabilities or score weights.
Apply locally to density decisions. With no zero in any invocation keep BASE operations and results bit for bit, including the None path.
Let E be positive recorded finite rows at risk before the node, excluding that component's declared atoms for its continuous part.
T is E intersected with the training restriction and then fold training indices. Read shared edges before these restrictions.
For direct calls without a separate grid owner use positive fit_mask rows before splitting. Preserve original order.
Use explicit edges and their owner occupancy if supplied. Otherwise compute missing occupancy on E.
For generated edges take explicit K or default_density_bins(|E|) (learners/density.py:163), then unchanged quantiles, ties, padding, gaps, refinement and tail merges on E.
Weight magnitudes belong in the loss because weighting quantiles would change all-positive designs without helping zero exclusion.
Use the same empty-component skip, tie error, one-class fit and empty-training refusal as on the eligible input. Never fall back to excluded rows.
Predict on all n. Keep schema validation and declared objects intact. Leave unrelated masks alone.

The dose target is E_W integral_D k(a)Q(a,W) da for the fixed signed kernel k.
Under consistency, conditional exchangeability, support and square integrability, conditioning identifies Q as the observed conditional mean.
Differentiating the marginal W law gives the integral minus the target. Differentiating Q gives k(A)(Y-Q)/g(A|W).
The latter has conditional mean zero given A,W, so the treatment score adds nothing.
Adding the true mean of this gradient at fitted Q,g to the plug-in difference cancels the marginal term and leaves
E_0 integral k (g-g0)(Q-Q0)/g. This is a product, with no new linear remainder or estimated-index regression.
Keep the initial residual, centering, cap and existing consistency and product-rate requirements (dose_response.py:541,670).
For every other target, sum(w f)/sum(w) equals the identical sum over positive rows for each integrable f.
Here expectations are under the tilted law. Differentiating its numerator and denominator multiplies the centered gradient by w/Ew (data/weighting.py:138–153).
For fixed fitted functions the weighted sums are identical after omission. The n-row curve is n/k times the k-positive-row curve with zeros inserted.
Thus for mean-zero iid curves multiply the deleted SE by sqrt(n(k-1)/(k(n-1))). In general recenter the mapped vector and use the existing variance and interval routine at n.
For clusters sum mapped curves within original clusters before covariance. Keep zero-mass units and original df rules. Never rescale a bootstrap percentile by this formula.
No new identification, rate, inference or coverage claim for the other targets. Only their nuisance inputs change.

## 2a. Early challenge

1. Can this work? probes/ordinary.py moved 8/8 conditioned examples by up to .131 SE and 11.38% in SE, with 24 intervals shown.
The scope overstates withholding (_inference_status.py:1953, inference/influence.py:3934). No prevalence estimate beyond those designs.
Against known original rows independent-review/mask_check.py passed 12/12 window, warning and status checks.
Max point gap 1.3e-5 SE, corrected SE relative gap 9.8e-6, Kish gap .0034. Three excluded minima reproduced deletion refusals.
The unpenalized solver stops slightly differently after weight normalization. Edges alone miss counts.

2. Routes. Apply independent-review/mask.patch to a source copy. Alone it fails MSM with missing quadrature breaks starting at 1.222139.
For probes/rev2.py also use positive doses at msm.py:1175, intersect the planning mask at learners/density.py:2568, pass mask to both point memory calls in §3 and insert the range qualifier.
Run against BASE and that copy, one thread. Six positive route signatures and both positive dose signatures matched, including curves. Policy refit and retarget matched, saved estimates round-tripped.
On 500+60 rows max point gaps in SE for policy, MSM, LTMLE and SDR fell from .02534/.00778/.00923/.00874 to below 4.1e-10.
Raw SE gaps up to .01074% and limit gaps .000239 SE include finite-n effects. Point routes emitted no warnings.
Both sequential fits warned once. LTMLE contrast Kish rounded to 39 on both, relative SD .153 versus .154.
On both trees ey_regimen[up] in LTMLE went from supported to experimental because G40.tau2 differs on weighting. Keep this classification and the supplied interval.
Compare label and warning identity to BASE for unchanged configurations and to the mapped reference with the actual design for padded fits.

3. Three hard inputs.
- Case 9, dose 4, 980+60. BASE counts 389 with Kish 57.69967. Edges alone reach 60.26310 and lose the warning. Deletion counts 361 with 55.66986. Mask restores the warning.
- Case 16, one excluded minimum. BASE fits [1,4]. Both references refuse against [1.15036,4]. No extrapolation.
- Five folds, three repeats, 250 clusters. Adding 30 zero-only clusters changes splits and moves a point .05540 SE. Keeping original clusters gives aligned splits and gaps under 8e-11 SE through limits.
Four bootstrap draws gave limit gaps below 9e-10 SE here. No equality guarantee across different draws or assignments.

4. Stop for changed positive fits, lost alignment, a new unsupported refusal or a failed matched oracle. Report the fixture before relaxing any check.

## 3. Code

A. estimators/dose_response.py:1080–1143,1878–1917. Use positive distinct doses, extrema, K and edges for preflight, preview and both quadratures. Keep pooled breaks across strata.
At :195 set mask to positive members of this stratum, row_weights to weights times mask and weight_obs to kernel on positive rows and zero elsewhere before division.
At :2219 require positive observation weight, nonzero signed kernel and nonpositive density. At :2261 with exclusions say “the fitted density is zero at an observed dose with positive observation weight and nonzero kernel weight” after the pair name.
At :2241 pass temporary codes with excluded rows set to len(labels). At :275–296 restrict the node zero test to codes below that sentinel.
Compute minima by real code and slice bincount to n_strata before accumulation. Keep predictions full. At :2291–2305 pass only masked arrays and their row count.
For each stratum use positive count N and J=sum over those rows and nodes of mass times kernel squared divided by density.
Node Kish is N²(sum of absolute quadrature pair weights)²/J with existing zero guard (dose_response.py:908–944). Window rows count nonzero kernel separately.
Leave caps, solver refusal, support floor and interval dispatch unchanged (:2222,2275,2321).

B. learners/density.py:1769,2305,2347,2563–2600. Replace fit_mask by positive_rows(weights, fit_mask) in fit and plan before grid and training. Remove del weights. Keep nominal counts nominal.
Digitize every row. Fit hazard records, targets, groups and units on T for dense, sparse and table-free routes. Keep pure grid helpers unchanged.
At msm.py:1174–1181 replace two_phase condition by two_phase present or any zero. Use the same pooled grid for design checks and fitting (estimators/_strata.py:524, msm.py:1419,1488,2044).
At estimators/_nuisance.py:2999–3049,3279,3390–3411,4253,4418–4447,5126–5135 apply positivity to density training and edge_rows only. Mask atom classes before off-atom selection.
Keep two-phase training as is (estimators/two_phase.py:908–927,1276,1837,1852). Applying the helper twice is idempotent.
At longitudinal/sequential.py:1549,1632,1677,1722,2413–2518,3268–3311,3638,3691 use positive at_risk and fit_at locally for density. Pass E edges and occupancy together when restricted, including mixed fits and planning.
At interventions/policy.py:3145,3248–3259,3281,4717,5289,5496,5520,5584,5720,5953,6344–6364 intersect density layout, excursion numerator and denominator and declared interval violation masks with positivity. Keep observed input validation.
At interventions/joint_density.py:968,1443,1478–1520,1624,1698,1953,2000 use positive layout rows before cells, coverage points, component ranges, edges and occupancy. Use restricted train only for fits. Preserve full preimage shapes and ordering.
Treat excluded rows as inactive in density ratios, using the existing inactive-row fill before division and zero checks. Preserve classifier dispatch (_ratio_route.py:175–183). Leave classifier warning :200 alone. Use E for the density default at _support.py:7180.

C. learners/density.py:1811–1844,1904–1943,2075–2099,2121. Pass E for grid and retry K, T for training sizes, all allocated rows for predictions, gathers and retained buffers.
Pass mask to density_fit_memory at estimators/dose_response.py:2124 and estimators/tmle.py:6908. Carry the same masks into both joint preflights at interventions/joint_density.py:1644,1953.
At longitudinal/_baseline_memory.py:159–195 and _memory_guard.py:2754–2789,3002 use each density component's E for its default and refined count when zeros occur.
Take maximum of requested and realized counts across fitted components, including vector components. Keep n for full arrays and existing margins. Never shrink K to pass a guard.

D. No changes to constructors, split generation, serialization or resampling. Recompute eligibility inside each actual fit from its current weights. Retarget reads cached density and original order.
Keep two aligned domain curves through estimators/base.py:942,1258 and estimators/serialize.py:63,322,347. Keep bootstrap sampling units (inference/bootstrap.py:153,788).
Preserve jackknife and replicate refusals (estimators/tmle.py:2705–2708, longitudinal/estimator.py:8989–8993, estimators/dose_response.py:1150,1160).
A BRR column can have zeros with a positive main weight. Both trees refuse continuous refit. Fitting column r0 directly as observation weights (640/1280 positive) changed 28 bins to 20 and contrast .00802971 to .00828452, SE .00576144 to .00533272. Linearized replication draws no new grid.

## 4. Tests

Require exact keys, eligibility, windows, edges, occupancy, warnings in order, statuses and refusal reasons for matched density decisions. Compare range text modulo §1.
Check BASE bits for unchanged fits including ordered curve bytes. Use exact deletion comparisons for fixed arithmetic with identical folds, training weights and predictions.
With normalized unpenalized solver fits on the 12 review fixtures allow 2e-5 deleted SE for points and corrected SE and .004 absolute Kish, covering the recorded solver residuals. No discrete tolerance.
Reconstruct limits at n via :2321 on the mapped curve. For the stratified fixture allow 4e-6 SE across values and limits (largest 3.15e-6). Keep X415's own 1e-6 SE gate.
For matched policy and sequential points use 1e-6 SE. Compare SE and limits at the original n against the same estimator on full arrays with independently calculated positive grids and training indices, also within 1e-6 SE. For zero SE require exact constant results.
Never apply iid scaling to policy corrections. Compare arbitrary learners, changing folds or penalized fits only against that full-design reference.

- Remove only X415 plan.md:221–231 dose_response Z exception and signature. Keep all three mapped checks. BASE windows 99/233/102 become 87/204/86. Largest mapped limit gap 2.50e-12 SE.
- Exercise direct, prepared, study and preview routes. Include signed zero, tiny positive, one-value outcome, ties, row reversal, dose times eight, zero-only strata and the negative kernel lobe.
  Mutate window, N, J, minimum and observed and node zero masks separately. A zero-weight row alone must never trigger the guard. A positive exposed row must.
- Extend tests/unit/test_density_bins_consistency.py and test_vector_density_route.py. Use probes/routes.py gap filler (23 versus 20 bins, one empty fixed bin), fixed folds, atoms, missingness, held visits, censoring and competing events.
  Compare mixed and joint policies and both recursions to existing exact laws with zero copies. Mutate occupancy, use T for E and count a zero tail row. Check preview and retry one byte either side of the memory guard.
- For two-phase run both passes with extreme phase-one-only doses, compare unchanged grids and predictions to BASE and retain cohort size. Reject a mask union.
- Reproduce probes/rev2.py. Reject originless splits, retain actual assignments across repeats, round-trip saved estimates, recompute custom contrasts and test bootstrap, refit and retarget.
  On 800 rows in 100 clusters the domain difference is -.0168871. Norm of cluster sums of curve differences divided by 800 is .0275448 versus independent .0261363. Require aligned sums and zero contributions outside each domain.

## 5. Studies

probes/studies.py reads tests/studies/evidence/registry.py:645,652, declared test modules, summary.csv and properties.csv.
It counts available rows and flags syntax for review. It cannot infer weight signs from a summary or resolve all dynamically assembled calls.
Of 253 studies (4,260 summary and 421,129 property rows), 64 contain a dose marker (1,235 and 404,799 rows).
21 also mention weights or a design at a scanned site (580 and 2,558). No demonstrated moving study, no rerun.
Of the 21, two-phase-tmle and its small version already restrict training (_two_phase_tmle_law.py:443–459, estimators/_nuisance.py:3279).
Working-model-few-events uses positive weights (working_model_few_events_law.py:189–190). The two structural nested registrations use positive masses or .5 and 2 (structural_nested_mean_properties.py:285, structural_nested_mean_laws.py:62).
Seven hazard-related and six band or sensitivity matches include shared helpers. Support probabilities alone do not count (hazard_time_varying_multinode_law.py:317–323).
Longitudinal SDR and sequential baselines separate weighted static arms from doses (longitudinal_sdr_properties.py:611–620, sequential_baselines_properties.py:428–430). The point survival policy dose is discrete (point_survival_common.py:176). Replicate registrations missed the dose scan.
Missing replicates.parquet and 260 declared property files including property-replicates.parquet (71 files among dose candidates) prevent exact changed-draw counts.
At build check full inputs including replicates. Under method-benchmarking.md:680–713 classify proven disjoint paths unaffected. Record uncertain movable results as stands in tests/canonical/recorded-before.md and method evidence pages.
No red gate, wrong truth, variance omission, new default or calibration claim identified. If invalidated, redeclare before rerunning and diagnose red cells without relaxing gates.
Budget 0 study CPU-hours. Inventory 58.458 CPU seconds, final paired smoke 23.313 seconds (.00648 CPU-hours). No Google run.

## 6. Plots and assessment

No new class, method, engine, family, estimand, support key, plot kind or matrix entry. All dispatch and refusals stay.
Exercise plot data, dose support and nuisance reports (estimators/dose_response.py:961,1018), validation, refutation and sensitivity refits. Keep original row keys and corrected readings.

## 7. Docs

Update docs/technical-reference/{dose-response,longitudinal-tmle,point-treatment-tmle,nuisance-learners,scope-and-refusals,replicate-weights}.md and fit docstrings with §1, grid ownership, n alignment and the BRR limitation.
No X421 entry found in docs/roadmap.md. Update X421 and X415 on delivery.

## 8. Order and dependencies

Reread amendment, then helper, grids, support, guards with tests, then docs and full registration check.
Coordinate X385 b3db01331 on positive mixed cells, X396 b825d47a0 on aligned per-draw differences and X413 be5b42774 on estimators/dose_response.py:2336.
Feed corrected counts and Kish to thin_data/few_rows. Keep existing labels, warnings and floors. Start no label work.
X423 can reuse positive_rows, the mapped oracle and positive identity tests for estimators/targeting.py:207,2906 (stop count), riesz/direct.py:273 and dictionary.py:213 (training ranks), riesz/min_distance.py:128 (penalty count). Keep those edits separate.

## 9. Open questions

Change splitting or tuning? No. probes/choices.py inventories possible effects on folds, screening, knots, tuning and reporting. Require a public witness before opening any row.
Permit BRR density refit? No. Preserve its existing inference restriction. Does the scope need a new calibration? No. Retain existing gates and revisit only on evidence in §5.
