# X421 — Ignore zero observation weights in treatment densities
Rev 1, 2027-01-01

## 0. Sources read

Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Source anchors below start at src/cleverly.
Plans 281d74590678eee1fc7c63b21f066eeef807c91f. X421 row.md accepts the range refusal in plan-report.md.
X415 independent-plan-review.md:37–47 names the battery cell. X413 mapping.md:81 and build-report-2.md:39 locate the caution reader.
CLAUDE.md, docs/architecture-invariants.md:33,86,1099 and docs/roadmap.md:229,368 give the independent check, default and weight contracts.
docs/technical-reference/dose-response.md:93–126,277–289,323–329 gives the gradient, assumptions and support.
docs/technical-reference/longitudinal-tmle.md:1314–1338 gives the tail rule.
docs/development/testing-strategy.md:140,315 and method-benchmarking.md:680–713 govern tests and reruns.
Apply guide/science.md, early-challenge.md, studies.md:246,308,344 and cautions.md §§4–5.
No external theorem needed. X382 was absent. No conclusion depends on it.

## 1. Scope

S3. Restore deletion equivalence for the empirical treatment density, the dose curve and every fit using that density, including planning and diagnostics.
Keep support thresholds, notices and inference rules. No new setting. A curve outside the retained range loses the whole fit by owner decision.
Use the existing DataError template at estimators/dose_response.py:1109 with retained extrema, including its advice.
Do not extrapolate, contract the target, or make an observed range a new conditional support for a policy.
For MSM and policy requests run exactly the deleted fit's support checks. A shift past an empirical extreme can already warn (interventions/policy.py:5956).
No standalone change to classifier ratios, arbitrary learners, discrete fits or design variance. Section 3 lists separate work.

## 2. Rule and argument

Let I be the increasing indices of strictly positive supplied observation weights. Unweighted means all rows.
Validate row alignment, numeric finite nonnegative weights and positive total first (data/validate.py:607).
Both signed zeros drop. No tolerance, no multiplication by a kernel, policy, MSM, inverse probability or censoring weight to decide I.
Use original weights before normalization. If I is full, execute the original path without copying, sorting, re-normalizing or changing any guard.

For a proper subset run the existing fit on the stable selection I, from preparation through export.
Its reference is the same call on physically deleted inputs with the same seed, declarations, retained order and weight column.
This is necessary even with exact edges. The sample size sets variance corrections, penalties, warnings and random splits.
Use the same column order, dtypes, backend and construction routines as deletion. Remove whole units in a panel, keeping their full trajectories or none.
Apply to DoseResponseTMLE and to point and sequential fits resolving to a binned treatment density, including continuous MSM, scalar, mixed and joint nodes.
Resolve from declarations and the existing route resolver (_ratio_route.py:175–183) before drawing folds. Keep the classifier route separate.
For an explicit dose declaration construct the active input before encoding strata, levels, outcome family, missingness, dose support or standardization.
Select row-valued declarations, known probabilities, designs, clusters, row-bound policies and supplied split labels by the same I.
Rebuild cluster and stratum codes on survivors. Normalize surviving weights once. Keep weights_type, estimated flag and declared constants.
Do not leave a zero-only category, predictor level, cluster, visit or outcome value in any decision.
Store the compact analysis rows throughout, including predictions, curves, folds, bootstrap inputs and case diagnostics.
Do not pad an influence curve back to the old n. Keep the original study input immutable.

For already prepared input use the same selection on its declared schema. At construction preserve the active reconstruction inputs for dose containers
with zeros only, before encoding, including raw weight scale and original declarations. Rebuild using those inputs at the density entry point.
Subset or replace these inputs together with rows and weight changes. Discard them on the compact result.
Never replay a preparation warning twice. Compare fit warnings separately from a stand-alone constructor's prior warnings.
For prepared arrays with no raw source the encoded columns are the declaration. Select aligned arrays, re-code groups and validate as for a subset.
A constructor that already rejected an invalid input cannot be repaired at fit time. Apply selection at the original density interface.
Filter before the weight-count warning (data/weighting.py:446–504) on the frame route. Run minimum size, Kish and fold checks on survivors.

For node j let E be I intersected with recorded, finite, at-risk rows before j, excluding declared atoms of that component only.
Training T is E intersected with the existing training restriction. Never use T to redefine a shared grid.
Let a be natural doses on E. Use the explicit K or default_density_bins(len(a)), max(20,ceil(2 n^(1/3))) with existing floating evaluation.
Use the unchanged type-7 quantiles, tie collapse, endpoint padding, median, width cap, gap search and thin-tail merges on a alone.
Positive magnitudes remain loss weights because weighting quantiles would change valid all-positive fits and has no role in deletion equivalence.
Read occupancy on E even when training on T. Explicit edges stay fixed. Honor paired occupancy supplied by the grid owner.
An all-atom component has no continuous fit. A declared atom supported only by excluded rows behaves as absent.
For an empty risk set, empty fold, tied grid or one-class target run the deleted path's existing skip, constant fit or error, in that order of execution.
Keep all prediction destinations required by the compact fit even where the component is untrained.

The dose target is E_W integral_D k(a)Q(a,W) da for the fixed signed kernel k.
Under consistency, conditional exchangeability, support and square integrability, conditioning identifies Q as the observed conditional mean.
Differentiating the marginal W law gives the integral minus the target. Differentiating Q gives k(A)(Y-Q)/g(A|W).
The latter has conditional mean zero given A,W, so the treatment score adds nothing.
Adding the true mean of this gradient at fitted Q,g to the plug-in difference cancels the marginal term and leaves
E_0 integral k (g-g0)(Q-Q0)/g. This is a product, with no new linear remainder or estimated-index regression.
Keep the initial residual, centering, cap and existing consistency and product-rate requirements (dose_response.py:541,670).
For every other target, sum(w f)/sum(w) equals the identical sum over I for each integrable f.
After projection the same random draws index the same units. Induction through nuisance fits, targeting, joint curves and variance gives the deleted estimator,
including its existing identification and remainder conditions. No new gradient, dependence assumption or coverage claim.

## 2a. Early challenge

1. Can it work? In probes/check.py all 8 paired fits moved by up to 0.169 SE and 14.24% in SE.
In probes/ordinary.py all 8 moved, up to 0.131 SE and 11.38%, with all 24 intervals supplied. These samples condition on added zeros.
The scope overstates withholding. _inference_status.py:1953 and inference/influence.py:3934 supply experimental intervals below 60.
The oracle knows the original observations. probes/oracle.py matched all 16 grids but still missed points by up to 9.98e-6 SE and SE by 0.0113%.
The target is zero discrepancy. probes/delete.py projected before preparation and matched the original sample exactly in four checks, including a refusal.

2. Routes and tests. A through F below cover raw, prepared, folds, repeats, weights, clusters, empty cells, refits, saved copies and contrasts.
Dose clusters and replicate designs retain their refusals (estimators/dose_response.py:1150,1160). Keep the original solver error at :2275.
Unrelated fit paths stay untouched. These are build gates. Only the probes named as run supply current results.

3. Hardest inputs.
- Case 9 at dose 4, 980+60. BASE window 389, Kish 57.69967. Edges alone give 60.26310 and lose the warning.
  Deletion gives 361 and 55.66986, point .36229287 and SE .06418395. Early projection restores the warning.
- probes/range.py case 18, one excluded minimum. BASE .30186 [.19100,.41600] at 1. First positive 1.001600.
  Even neutralizing that observed row leaves eight unsupported nodes from 1.000032 to 1.001568. Refuse [1,4] before learning.
- probes/routes.py, 1,000 doses in two stretches plus a zero-weight gap filler. BASE builds 23 bins versus 20.
  On fixed edges the empty-bin count changes from 0 to 1. Five-fold retained probabilities match deletion with max gap 0.

4. Stop if projection changes an all-positive result, cannot reproduce a valid deletion, or removes another ordinary result beyond the authorized deletion semantics.
Return the counterexample for decision. Never loosen the floor or discard failed draws.

## 3. Code and interfaces

A. Add private active index and selection helpers in data/weighting.py. Return None for identity, otherwise flatnonzero(w>0).
Use backend row selection, integer indexing for arrays and the original builders, never a positional join on frame labels.
Wire data/causal_data.py:603,830,912,1008,1992,2050 and longitudinal/data.py:710,1310,1651,2267,2763.
At study.py:966,1615,1988,6729 use the same active input for identification, planning and execution.
Point entries are estimators/tmle.py:3223,4304,4467,4547,4751 and longitudinal/estimator.py:10542,10643,11006,13009,13048.
Preserve declaration errors independent of data. Project before data-dependent preflight. No eager subset of an all-positive fit.

B. estimators/dose_response.py:1796,1878–1917 use the compact data for both rules and the fit.
At :1134 count distinct positive doses. At :1106 use their actual min and max before padding. Equality at an endpoint passes.
At :195,275–296,2219,2259,2291–2305 use only retained people. The observed failure requires nonzero kernel and positive observation weight.
On the compact path all observation weights are positive. Keep the all-positive stratum and kernel logic unchanged.
For stratum S compute N=|S|, J=sum over i in S and nodes l of mass_l k_l²/g_l(i).
Use N²(sum_l mass_l |k_l|)²/J with existing zero guard (dose_response.py:908), counting window rows separately by nonzero kernel.
Compute observed Kish, extrema, caps, inverse sums, zero-node flags and warnings from the same retained input. Never count a padded prediction.
Use :1913 and msm.py:1174–1181 on E, including two-phase restriction. Keep the common full-sample breaks for strata
(estimators/_strata.py:524, msm.py:1419,1488,2044). The fit and both rules must agree edge for edge.

C. In learners/density.py:1769,1811,1834,1904,2082,2121,2305,2347,2563–2600 carry grid and training masks separately.
In fit_conditional_density and plan_conditional_density intersect existing fit_mask with weights>0 before table expansion and learner counts.
Stop discarding weights in planning. Without supplied edges the resulting mask owns the grid. Restricted callers must pass the full E edges and occupancy.
Keep bin_edges and bin_occupancy pure (:332,447,557,657). Digitize every prediction row. Use T for targets, groups and units, including table-free and sparse paths.
For direct low-level calls keep aligned predictions, restrict given fold labels, and compare only retained predictions. Nominal counts stay nominal.
At estimators/_nuisance.py:2999–3049,3279,3390–3411,4253,4418–4447,5126–5135 use the positive recorded mask for atom classes and off-atom rows.
At longitudinal/sequential.py:1549,1632,1677,1722,2413–2518,3268–3311 use E before atom checks, planning and actual fitting.
At interventions/policy.py:3145,3248–3259,3281,5289,5496,5520,5584 and longitudinal/sequential.py:2425,3638,3691
pass positive recorded risk rows into each density layout. Preserve the categorical cells, preimage order and declared support checks on survivors.
In interventions/joint_density.py:968,1443,1478–1520,1624,1698,1953,2000 use E per component for edges, occupancy, ranges and coverage points.
Train on T. Keep the layout's risk rows separate from restricted training. Never let an excluded dose complete a cell or a gap.

D. Memory uses exactly the deleted input, including existing conservative bounds. Preserve the same overestimates as deletion on atom and vector routes.
In learners/density.py:1811–1844,1904–1943,2075–2099 use the same sources at each candidate K for retry advice.
Charge actual training records and all allocated prediction rows. Do not use training size for prediction buffers.
Pass compact data through estimators/dose_response.py:2114–2160, estimators/tmle.py:6908, longitudinal/_baseline_memory.py:159–195,
longitudinal/_memory_guard.py:2754–2789,3002 and both joint checks at interventions/joint_density.py:1644,1953.
Keep the original nominal upper bound at compact n. For a residual component mask charge at least the realized refined count for E.
Read the same requested core at _support.py:7180 and the same retained values at _ratio_route.py:200 when reached.
Do not redesign unrelated all-positive memory estimates or choose a smaller K to make a fit pass.

E. Make generated folds after projection (estimators/tmle.py:8700,8795, longitudinal/estimator.py:13969).
For an explicit plan on original rows restrict assignment by I per draw, keeping labels and declared fold count. Accept a plan already on retained rows.
Recheck nonempty folds and cluster integrity (learners/crossfit.py:446,873,1128). Drop generated origin on a restricted assignment, never claim seed replay.
Use Folds.single for in-sample. Keep each repeat's seed and the same split for its paired policies. Recompute grids on each new sample.
Bootstrap from compact units or whole clusters with replacement, retaining multiplicities (inference/bootstrap.py:153,788).
Restrict frozen folds on jackknife deletion (estimators/tmle.py:6398, longitudinal/estimator.py:9211).
For replicate designs validate the full declaration first. Subset the design with I (data/replicates.py:453), preserving constants.
Linearized columns never redefine the fit. For refitted columns project after multiplying, restrict the frozen labels and retain the seed
(data/causal_data.py:2080, longitudinal/data.py:2839, estimators/tmle.py:6484, longitudinal/estimator.py:9073).
Keep existing failure accounting for vanished followers, arms and failed columns. No replacement draws.
For two-phase data retain phase-one-only people for sampling, cohort folds and augmentation. Their internal zero is a missing-dose marker.
Remove genuine user zeros among selected people before building the cohort. Never delete an unselected person by the constructed pass weight.
Use recorded positive phase-two rows for the grid on both passes (estimators/two_phase.py:908–927,1276,1837,1852).

F. Keep the compact data and per-draw inputs through estimators/base.py:1258 and estimators/serialize.py:63,322,347.
Reuse existing result types and exports. No migration, backfill or reseeding. A loaded contrast reads the same ordered curves and clusters.

### Separate rows to open after review

probes/choices.py prints file, line and operation for the source inventory and measures the following mechanisms.
The fixture appends 20 excluded rows to 100. These are component sensitivities, not claims that every caller accepts zero weights.

- Shared splitting and tuning. learners/crossfit.py:1263, learners/super_learner.py:395, learners/library.py:328,
  estimators/ctmle.py:3433,3456,4015, longitudinal/collaborative.py:2615 and _planned_fits.py:1053.
  Changed assignments per 100 are 46 ordinary, 86 stratified, 42 clustered and 0 grouped penalty folds here.
  Audit the other random_partition and make_folds hits, including rule learning, mediation, sensitivity and validation, with the same witness.
- Screening. estimators/_nuisance.py:2219 and learners/screeners.py:112,138,492. Minimum 5 to 6, hash splits 83/100 changed
  if all rows enter. :314 already filters before spline knots at :214. Test interleaved zeros for original index effects.
- Working basis and direct representers. estimators/_working_basis.py:120–131,479, estimators/atmle.py:4127,
  riesz/direct.py:265–277, riesz/longitudinal.py:271–278, riesz/dictionary.py:550–556.
  First standardized knot -1.14321 to -1.14512, rank at 49 from .5 to .41667, SD 28.866 to 34.640. Check moment masks before changing them.
- Tuning outside this path. interventions/tuning.py:295,351,747,790,858,958,1135,1162 uses weighted ranks but length in bandwidth
  (10.34261 to 9.97227). longitudinal/_kernel.py:56,149 middle bandwidth 10.39471 to 12.01708.
  longitudinal/ratio_trim.py:246 pooled 95th percentile 95.05 to 114.05. Keep zero ratios of real people.
- Cuts and reporting. targeting_curves.py:1588 top 1% goes from one untied to 21 tied rows. data/weighting.py:477 count warning 1 to 0.
  For scores (i+1)/125 the .1, .5 and .99 quantiles move .0872 to .1032, .404 to .484 and .79208 to .95048.
  Audit _curve_assessment.py:808, validation/nuisance.py:1928, validation/_density_checks.py:763, survival/_pit.py:562,
  validation/_weight_calibration.py:914 and validation/_weight_longitudinal.py:306 (row 49 groups stay 3 and 4).
  The inventory also lists descriptive quantiles in policy, support, learned rules, survival, sensitivity and representer reports.
  Check caller masks before assigning defects. Arbitrary external learner internals cannot be enumerated by this scan.

## 4. Tests

Use single-thread deterministic learners, fixed fresh seeds from the probes and the existing exact laws.
Compare a hand-selected positive input, the padded input and the unchanged BASE positive fit. Rebuild both calls independently.
Require equal keys, labels, status, warnings in order, stored counts, refusal type, reason and text. Compare IEEE bits for points, SEs, limits,
influence arrays, bands, grids and diagnostics on the same backend, thread count, seed and arithmetic order. Compare NaN masks separately.
Only for reordered sums, different prediction block sizes or a second normalization of already normalized input allow 64 machine eps times
max(1,abs(reference)) plus 1e-6 reference SE for estimates, SEs and limits. Use only the first term for zero SE and dimensionless diagnostics.
No tolerance for selection, discrete decisions or ordinary same-order results. A branch flip fails even inside tolerance.
Compare real memory decisions under fixed available bytes. Do not compare wall time, provenance timestamps or pickle bytes.

- A/B. Extend the dose tests with probes/delete.py, boundary.py and range.py via direct fit, preview and study.
  Case 14 reverses rows with integer weights. Case 16 refuses [1,4] against [1.15036,4]. A constant outcome matched ValueError.
  Reversal and multiplying dose by 8 gave the same 21 edges after inversion. Check declared endpoints, signed zero, tiny positive,
  empty strata, zero-only levels, nonuniform weights, row interleaving and a positive row outside another stratum.
  Mutate numerator, N, J, window, minimum and observed guard one at a time to read a discarded row. Assert warning and support changes.
- C/D. Extend tests/unit/test_density_bins_consistency.py and test_vector_density_route.py with the gap case and off-atom exclusion.
  Cross 1,000 to 1,001, force a tied core, gap filler, empty continuous part, empty training cell, right endpoint, rare atom,
  held visit, censoring and competing event. Compare point MSM, Shift, mixed and two-dose joint policies, LTMLE and SDR.
  Rerun exact-law g-formula and derivative comparisons with zero copies. Break occupancy alone and use T for E as negative controls.
  Count learner calls and bytes against the deleted fit with one byte either side of the guard, including nominal preview and retries.
- E/F. probes/routes.py tests public projected inputs on 250 clusters. Four bootstrap draws give contrast .0032969310, SE .0058739589.
  Five folds and three repeats give .0035544475, SE .0061354514. Both round-trip all three estimates.
  Replace prototype filtering by the real entry points. Assert identical bootstrap draws, custom differences, ratios, covariance,
  retained learners, summaries and loaded refits. Include partially deleted and empty clusters, jackknife, replicate failure, frozen splits,
  both two-phase passes and unchanged refusals. Add a solver failure that deletion also produces.
- In X415 remove only the known failure for Z × dose_response (60 zero rows, in sample, unpenalized). Keep the cell and all assertions.
  The pinned plans checkout has the instruction at independent-plan-review.md:47, no implemented exemption to delete yet.

## 5. Studies

probes/studies.py reads tests/studies/evidence/registry.py:645,652, declared test modules, summary.csv and properties.csv.
It counts available rows and flags syntax for review. It cannot infer weight signs from a summary or resolve all dynamically assembled calls.
Of 253 studies (4,260 summary and 421,129 property rows), 64 contain a dose marker (1,235 and 404,799 rows).
21 also mention weights or a design at a scanned site (580 and 2,558). No demonstrated moving study, no rerun.
The 21 intersections group as follows. Paths here start at tests/studies.

- two-phase-tmle and two-phase-tmle-small. _two_phase_tmle_law.py:443–459 uses design indicators or kept rows with 1/pi.
  Phase-one rows remain in the cohort. The fit already masks at estimators/_nuisance.py:3279. Require unchanged study fits.
- working-model-few-events uses positive lognormal weights (working_model_few_events_law.py:189–190).
  structural-nested-mean and structural-nested-mean-repeated use positive support masses or .5 and 2
  (structural_nested_mean_properties.py:285, structural_nested_mean_laws.py:62).
- hazard-mtp uses container(frame) at canonical_hazard_mtp.py:457. hazard-time-varying, hazard-time-varying-multinode,
  correlated-contrast-interval, mtp-policy-variance, cumulative-bound-omission and msm-cumulative-bound include shared hazard helpers.
  The multinode exact weights are support probabilities (hazard_time_varying_multinode_law.py:317–323). No zero observation dose fit identified.
- longitudinal-sdr and sequential-baselines separate weighted static arms from doses (longitudinal_sdr_properties.py:611–620,
  sequential_baselines_properties.py:428–430). point-treatment-survival-policies uses a discrete dose (point_survival_common.py:176).
- ovb-limit-default-level, ovb-limit-plain, default-simultaneous-bands, band-t-reference, band-t-reference-held-out and
  band-t-reference-stochastic include shared weighted helpers. No evidence their dose fits receive zeros.
  Replicate-weight registrations did not match the dose scan. Treat no evidence as stands under method-benchmarking.md:707–713.

The lean tree lacks 260 declared property files, 71 for dose candidates, including property-replicates.parquet and the few-cluster
property-moments, property-audit-rows, property-looks and property-lost parquet files. Missing primary replicates.parquet also prevents paired counts.
These are source classifications, not a measured zero changed draws. Treat proven all-positive and disjoint paths as unaffected.
For uncertain intersections that can move, record stands in tests/canonical/recorded-before.md and the respective method-evidence pages.
At build verify the source classifications on the full checkout. No red target, wrong truth, omitted variance term or projected failed gate found.
If invalidated, stop for a fresh declaration under the existing study sizes. Diagnose red cells before changing anything. Never relax a gate.
No new formula, default setting, pairing or threshold. No new calibration claim, ladder, comparator, power calculation or screen under cautions §4.
Budget 0 study CPU-hours. Timed checks used 52.96 CPU seconds for inventory, 12.18 for deletion and 6.39 for routes, about .020 CPU-hours total.
No Google job or runner brief.

## 6. Plots and assessment

No new result, method, engine, family, estimand, key, plot kind or matrix entry.
All plotting, refutation, validation and sensitivity capabilities keep their dispatch and refusal contracts.
They read existing compact results or re-enter the same preparation on refit. Test retained row alignment through plot data,
dose support report (estimators/dose_response.py:961), nuisance report (:1018), assessment caches, a subset refit and exports.

## 7. Docs

Under docs/technical-reference update dose-response.md (range and support), longitudinal-tmle.md (grid and risk rows),
point-treatment-tmle.md (MSM and policies), nuisance-learners.md (grid ownership and user validation),
scope-and-refusals.md (range message), replicate-weights.md (refitted columns) and the evidence notes in §5 where applicable.
Explain prediction alignment and split restriction in public fit and density docstrings. No X421 entry found in docs/roadmap.md.
Update this row and X415 on delivery. No label work.

## 8. Order and overlap

Independent challenge first. Build A/B, C/D, E/F with tests, then docs and study classification. Independent finished review before any launch.
Rebase against X385 b3db01331 (positive owners of mixed cells), X396 b825d47a0 (per-draw policy differences,
X396 plan.md:274) and X413 be5b42774 (dose readings at estimators/dose_response.py:2336 on that branch).
Feed X413 thin_data/few_rows the retained window and Kish inputs. Preserve same_rows, few_clusters, all current floors and warnings.
Use the same compact owners for X385 and curves for X396. Resolve overlaps by joint deletion tests.

## 9. Open questions

Is a support loss acceptable? Yes, the owner chose the deleted fit, including its pre-fit refusal.
Should prior constructor warnings be replayed? No. Compare each public call at its own boundary.
Should other estimators inherit projection now? No. Give each separate mechanism above a public witness before extending scope.
