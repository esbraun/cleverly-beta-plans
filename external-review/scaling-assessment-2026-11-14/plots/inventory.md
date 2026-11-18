# Plotting inventory and scaling model

Source: `619ce112172e11698c4774d752b4f627cad3ffda` (2026-11-14).
Read `AGENTS.md` → `CLAUDE.md`, public plotting exports, API docs, implementations and
`test_plotting_result_matrix.py`. No source changes or inference studies are made.
`source-coverage-matrix.json` preserves the source's pinned 25-family × 10 fitted-result
plot matrix. This matrix is inspected evidence, not a matrix executed by this assessment.

Fourteen public figure functions are exported. `PALETTE` is a constant; `notes(fig)` reads
stored figure notes; `style()` temporarily changes matplotlib rcParams. They do not process
subjects and need no row-scaling optimization. Notes should remain available when exporting
figures: plotting deliberately puts inference/support caveats in `notes`, not on the image.

| Public function | Input and main dimensions beyond subjects n | Data preparation / drawing cost | Recommendation |
| --- | --- | --- | --- |
| `forest` | Estimate, fitted result, result set, mappings; E estimates | Small artists per estimate; bare estimate reads precomputed intervals. Full result also calls `summary()` to find its question, so inspect/measure that route independently. | No special change for a small E; paginate/filter large target lists. Avoid full summary generation solely to retrieve the question when costly. |
| `curve` | Longitudinal, continuous survival, effect curves, doses, policies, model levels; horizons H, regimens R, causes C, grid G | Most paths read estimate/frame summaries. Conditional effect view scans observed modifier range, predicts on 101 points per panel, scans in-sample effect values for average, caps rug to ≤20,000 ticks by deterministic stride. | No need to downsample estimates; retain evaluated horizons/grid exactly. For rugs, replace/offer histogram density with documented display semantics; current cap bounds artists but can miss row-order patterns. Select panels for large H/R/C. |
| `sensitivity` | TruncationCurve, MarginalSensitivityBounds, MissingnessTilt; sensitivity grid S, targets E | Reads stored point/frame columns, sorts grid, point/error-bar artists O(S); plotting does not refit. Creating the sensitivity object is distinct and may refit every grid point. | No row-scaling fix in renderer; avoid repeated source-frame conversion; keep grid explicit. Never label sparse grid as a continuous estimated band. |
| `confounding` | SensitivityContour, SimulatedConfoundingResult; grid D×Y and treatment/mediator slices | Contour grid construction O(DY), meshgrid and filled contours. Simulated surface creates selected slice panels and refuses more than 6 panels unless at= fixes dimensions. Source analysis creation can be much more expensive than drawing. | No row-scaling fix for a prepared modest grid; select slices/panels and cap display resolution explicitly. Reuse prepared sensitivity output. |
| `overlap` | Point, longitudinal, structural nested mean, adaptive, continuous survival; arms A, nodes T, regimens R | Exact weighted histograms, 40 fixed bins over [0,1], masks/copies O(n) per panel; peak-share pass repeats histogram before draw. Over-time paths reuse `_mirror`. Artist count O(40×panels), no raw scatter. | Already aggregates correctly; no silent subject sampling. Reuse counts from peak-share pass; optional chunked exact weighted bin accumulation reduces temporary copies for huge n/T. Select nodes/regimen panels. |
| `targeting` | TargetingCurve; top-fraction grid Q, score count | Reads prepared rows/area summaries, draws points/intervals/band marks at Q only; no score sorting or half-sample fitting inside renderer. | No row-scaling fix; keep half-sample/band estimation separate, bound visible Q and selected score for readability. |
| `weights` | Longitudinal and continuous survival fits; nodes/target times T, regimens R | Longitudinal `node_weights()` allocates three float64 n×T matrices plus bool n×T (25nT bytes per retained regimen), then per-node mask copies and exact quantiles. Plot holds selected regimens' arrays together. Continuous survival similarly forms n×H products/weights. Draws boxes, maxima, effective counts, not every subject. | Replace plot's full NodeWeights materialization with exact per-node summary streaming/reuse; preserve exact quantiles/extremes/effective-n. Expose memory estimate/select nodes for long follow-up. No raw-point downsampling needed. The function refuses more than 3 regimens unless explicitly selected, rather than silently omitting them. |
| `balance` | Point result or prepared CovariateBalance; covariates P, arms A, categorical levels L | Result route computes exact weighted/unweighted summary O(n×expanded-P×A). Prepared object has only summary rows. `_shown_covariates` repeatedly scans all rows per covariate; O(P²A) display selection at large P. Default30 is a soft cap: all after-weighting failures remain visible. Strip layout performs up to4 draw-without-render passes. | Reuse prepared CovariateBalance for repeated views; compute extrema/rank in one grouped pass for high P. Paginate all flagged covariates explicitly; do not silently drop failures or infer balanced joint distributions. |
| `zipper` | StudyResult; replications B and targets E, subject count only metadata | Reads saved interval limits per replication, validates them, sorts centers O(B log B), draws O(BE) line segments. Width shrinks beyond150 replications; still draws every segment. Strip layout adds up to4 pre-render layout passes. | No subject-row fix; at huge B offer explicit interval-rank/bin summaries or selected target panels; exact vector exports grow with B even when raster visually saturated. |
| `calibration` | CurveCalibration, NuisanceModelReport, fit / nuisance report; models M, bins K≤10 | Prepared tables draw K points/model. Cold fit route asks cached `diagnostics.nuisance_models()` for full report: weighted AUC sorts and Python tie loop, probability metrics, quantiles/bins; cross-fit slope may iterate in n. Longitudinal report adds node/regimen/horizon dimensions. | Cache/reuse report for repeated plot calls. Separate full report metrics from calibration-bin preparation if only plot requested; vectorize weighted-AUC tie handling. Keep exact bin aggregation; do not sample subjects silently. |
| `learners` | SuperLearnerDiagnostics, CTMLESelection, fit/report, longitudinal or continuous choices; learners L, nodes T, paths P | Small risk/weight arrays; sorts risks by learner, stacks weights across nodes. Result route can first compute same cached full nuisance report as calibration. Continuous choices come from stored record. | No subject-row fix for prepared diagnostics; reuse report, select roles/nodes and combine low-weight candidates only as explicitly labelled display grouping. |
| `repeats` | Fitted result with repeated cross-fitting; repeat count R and targets E | Reads estimate/SE per held split and their spread, creates O(R) points; stored full fitted repeats already paid estimation/memory costs. | No row-scaling fix for renderer; select target and keep all declared splits. Reducing repeats changes analysis, not a rendering optimization. |
| `bootstrap` | BootstrapResult or fit summary with draws; bootstrap draws B | Reads saved draws, filters/transforms, computes quantile/normal summaries, histogram min(40,max(10,round(sqrt(B)))) bins; normal density on fixed grid. Never resamples/refits during plotting. | Already aggregates; no subject-row fix. Preserve inference draw count; keep refit/interval computation separate from plotting. |
| `influence` | ParameterEstimate or fit; n subjects or J clusters | Validates curve, optional np.unique+bincount cluster sums; sorts squared centered values O(n log n), cumulative arrays, draws n+1 vertices (J+1 clustered). Calls influence_row for moments and cluster sums again. Matplotlib default path simplification may shrink serialized SVG, but Python artists retain full line. | Compute exact ranks/top-share/moments once, reuse cluster grouping. Display-decimate cumulative line with preserved endpoints/top1% annotation or monotone pixel bins explicitly, keeping reported diagnostics exact. No inferential subsampling. |

## Result facade routes and refusals

The following wrappers delegate directly to a public function, so they inherit the measured
primitive's cost; wrappers themselves were inspected, not separately timed:

- `TMLEResult.plot`, `TMLEResultSet.plot` → forest.
- `LongitudinalResult.plot` → curve when it has a curve, forest otherwise;
  `ContinuousSurvivalResult.plot`, `EffectCurveResult.plot` → curve.
- `TruncationCurve.plot`, `MarginalSensitivityBounds.plot`, `MissingnessTilt.plot` → sensitivity.
- `SensitivityContour.plot`, `SimulatedConfoundingResult.plot` → confounding.
- `TargetingCurve.plot` → targeting; `CovariateBalance.plot` → balance;
  `StudyResult.plot` → zipper.
- `CurveCalibration.plot`, `NuisanceModelReport.plot` → calibration;
  `SuperLearnerDiagnostics.plot`, `CTMLESelection.plot` → learners;
  `BootstrapResult.plot` → bootstrap.

Supported and unsupported result compositions are recorded cell-for-cell in the JSON matrix.
Key explicit refusals: balance over time (X103); overlap for incremental/modified treatment
policies, continuous treatment, or fits estimating no mechanism; weights on point-treatment
or g-computation fits; calibration on continuous-time survival/adaptive fits without tables;
learners on adaptive/name-only reports or ordinary fits without a library; repeats on a single
split; bootstrap without retained draws; curve on result families with no curve; influence
when inference is withheld, or cluster IDs missing for a bare clustered estimate.
These refusals are not performance successes. The row ladder uses only supported routes.

The targeting renderer's small cost does **not** license creating a default targeting curve
at a million rows: the separate refuter/diagnostic producer assessment finds the default
2,000 half samples materialize masks/index arrays scaling approximately as
`24 × half_samples × independent_units` bytes (about 48 GB decimal at 1m independent units).
The plotting smoke uses a precomputed n=300 curve with 50 half samples. It measures drawing,
not feasibility of the default producer.

## Explicit display limits and compiled-library priorities

User steering asks whether plot sample limits and C++/Rust would help. A display limit must
state the original count, displayed count, selection rule/seed, strata and whether the
summary still uses all subjects. It must never change stored estimates, confidence intervals,
bands, diagnostic tail shares, effective counts, coverage or refit count. Plotting from a
prepared summary is the most reliable way to enforce that boundary.

| Figure | Suitable explicit display control | Semantics and implementation priority |
| --- | --- | --- |
| `influence` | `max_points` for the cumulative curve after exact ranking | Preserve endpoints, top1% point and exact notes; select rank/pixel grid, optionally envelope-preserving monotone reduction. This reduces artist memory and vector output, not the exact sort. NumPy's compiled sort/cumsum already do numeric work; remove duplicate grouping/moments first. |
| `curve` | `max_rug_points` (current internal cap20k), `rug='histogram'` or disable rug | Predictions/intervals stay on the original101-point display grid or declared horizons. Choose deterministic quantile bins or seeded sampling stratified by shown panel; name sample count. Current stride can alias row order. Matplotlib collections and NumPy histogram are sufficient; no bespoke native kernel. |
| `zipper` | `max_intervals`/selected estimands or `display='rank_bins'` | Display selection is explicit, reproducible, preferably rank-stratified and retaining misses/extremes; full-study coverage and counts stay exact. State omitted counts so oversampling misses cannot misrepresent coverage. Matplotlib LineCollection already batches segments; native kernels do not cure unreadable millions of intervals. |
| `overlap` | `nodes`, `regimen`, optional `bins`; no subject sample limit needed | Exact40-bin weighted histograms bound artists already. Reuse histogram counts between peak and draw; chunk NumPy histogram if memory requires. Existing NumPy compiled histogram is preferred to Rust/C++. Changing bin resolution is a stated display choice. |
| `weights` | Explicit selected nodes/target times/regimens, optional approximate-quantile mode only if needed | Exact per-node statistics streamed through existing NumPy quantile are preferred. If an opt-in sample_limit approximates box quartiles, compute maxima, tail shares and effective n on all rows and label approximate quartiles/seed/strata. Sampling must not hide extreme weights. |
| `balance` | Hard pagination/selected covariates in addition to soft max_covariates | Explain that existing max30 preserves all flagged rows and may exceed30. Full balance diagnostics remain exact. Group summaries and sort with NumPy or ordinary efficient dict operations; bespoke kernels premature. |
| `calibration` | `bins`/selected models, prepared-report input | Exact quantile-bin summaries already bound display points (≤10/model). A sample_limit would approximate calibration diagnostics and should not be the default plot solution. Vectorize the full report's Python weighted-AUC tie loop using NumPy unique/reduce operations or benchmark existing scikit-learn weighted roc_auc_score semantics first. |
| `bootstrap` | Histogram bin control, selected estimand | Existing10–40 bins already bound artists, with NumPy/Matplotlib compiled numeric paths. All saved draws remain in intervals/density summaries; sample_limit unnecessary. Never reduce inferential draws as a rendering fix. |
| `forest` | `max_targets`/pagination/explicit estimates | Subject sampling does not help fixed-E plot. Keep every selected estimate exact. Avoid expensive full-summary work merely to retrieve the question; ordinary Python/API refactor first. |
| `sensitivity` | Explicit sensitivity points/estimand selection, page many grids | Read prepared rows, do not re-estimate from sampled subjects. Disclose hidden grid points and do not interpolate inferential claims. Matplotlib collection batching is the natural optimization if many point artists matter. |
| `confounding` | Explicit slices/facets or display grid resolution | Keep sensitivity computation/data separate; any contour interpolation/coarsening is a display approximation and should be labelled. NumPy meshgrid plus Matplotlib/contourpy compiled contour generation already exists. Avoid dense enormous grids before considering a custom native routine. |
| `targeting` | Explicit score/top-fraction points, no subject sample in renderer | Prepared summaries are cheap. Producer half-sample allocation must be fixed/batched exactly before native-language work; fewer half samples changes band precision. |
| `learners` | Selected roles/nodes/candidates; small multiples | Node learners already limit distinct colors to 3 and label the rest Other candidates, but still create bars/lines per candidate; this is a color grouping, not an artist-count cap. No subject sample needed once report prepared. Reuse report and batch bars/lines first. |
| `repeats` | Selected estimand, pagination for unusually many splits | No row sample needed; points scale in split count. Keep inferential repeat count unchanged. Native rewrite has no demonstrated benefit. |

A custom C++/Rust extension should follow a profile showing a residual hot loop after memory
layout, duplicate passes and existing compiled-library routines are addressed. Wrapping the
already compiled NumPy sort/quantile/histogram or Matplotlib renderer would add maintenance
without an established benefit. Runtime improvements cannot repair display saturation or
large n×T retained arrays; aggregation/streaming targets those costs directly.
