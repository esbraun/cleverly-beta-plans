# Plot scaling assessment

At one million subjects, the completed plots render quickly once their inputs exist:
actual Agg drawing took 0.087–0.368s on the measured row-dependent routes. Cold calibration
construction took 3.757s because it builds the full nuisance report; its prepared-report
construction took 0.039s after 3.572s of explicit preparation. Large display density matters
most for influence vertices and the conditional-effect rug's SVG output; longitudinal
weights have an n×time allocation risk even though their drawing is small.

All 14 public figure functions completed a small public-call smoke. There are **43 plot-call
attempts: 42 completed and one combined-process timeout**, plus one successful existing-library
AUC microbenchmark. Thirteen plot attempts used one million subjects: 12 completed, including
an actual fixed-sieve EP conditional-effect curve, and a TMLE conditional no-band attempt hit
the 180s process limit. Its historical harness buffered stage timings until final output, so
this timeout has no reliable stage checkpoint and must not be labelled a measured rendering
failure or a definitively isolated fit timeout. No result-composition matrix was executed at
large n.

The complete public inventory, source-level complexity, facade mapping, refusals and a
per-function recommendation are in [inventory.md](inventory.md). The 25×10 source-pinned fit
composition matrix is [source-coverage-matrix.json](source-coverage-matrix.json). The matrix
classifies source support, not measured performance. [measurements.md](measurements.md) gives
all stage timings; [results.jsonl](results.jsonl) preserves raw fields and per-stage sampled
RSS. The source and dependency versions are in [environment.json](../environment.json).

## Measured row-dependent routes

All times below are exploratory single observations in seconds. Construction includes data
extraction, cold report creation where applicable, artist creation and internal layout. Agg
is a completed `canvas.draw()`, not merely returning a Figure. RSS in the full measurements is
whole-process peak including imports and input fit; stage RSS is absolute, not an incremental
allocation. The 100k/300k rows ran under the globally exclusive heavy-run token, with only
light source-reading/metadata activity. The smaller smokes overlapped other families and
are not a stable latency comparison.

| Public route | 100k construction / Agg | 300k construction / Agg | 1m construction / Agg | What was actually drawn |
| --- | ---: | ---: | ---: | --- |
| `influence(ParameterEstimate)` |0.078 /0.098|0.130 /0.096|0.357 /0.168|n+1 influence-line vertices plus diagonal/marker|
| `overlap(point_result)` |0.131 /0.102|0.271 /0.101|0.996 /0.136|80 histogram rectangles, exact 40 bins×2 groups|
| `weights(longitudinal_result)` |0.324 /0.158|0.302 /0.152|0.649 /0.185†|2 regimens×2 times, 4 boxes, bounded artists|
| `balance(point_result)` |0.184 /0.068|0.251 /0.062|0.436 /0.109|2 covariate summaries; first panel is header strip|
| `calibration(point_result)` cold |0.377 /0.148|0.999 /0.129|3.757 /0.149|2 probability models×10 bins; full report constructed inside call|
| `curve(effect_curve_result)` |0.776 /0.203|0.858 /0.162|0.259 /0.151‡|101 prediction-grid points, 20,000 rug segments|
| `forest(point_result)` |0.068 /0.099|0.066 /0.063|0.102 /0.099|1 estimate+interval; result.summary() question path included|

† The million-row longitudinal fixtures explicitly disable additional simultaneous-band
outputs. Actual box-plot node weights remain genuine fitted inputs. No fit-growth ratio is
computed across the changed producer configuration.

‡ The million-row conditional plot uses a genuine **fixed-sieve EP result**, GLM binomial
outcome / sklearn logistic treatment models, 3 folds and a 2-term Linear modifier basis.
EP supplies no pointwise intervals, so this measures the public curve grid/rug route without
claiming the same inference output as the TMLE curves at 100k/300k. The separate requested
TMLE simultaneous=False million-row call did not complete within its process limit.

| Additional million-row public route | Preparation | Construction | Agg draw | Relevant dimension |
| --- | ---: | ---: | ---: | --- |
| `balance(CovariateBalance)` |0.476|0.260|0.110|Exact 2-covariate summary prepared before call|
| `calibration(NuisanceDiagnostics)` |3.572|0.039|0.181|Exact full report prepared/cached before call|
| `influence(estimate, cluster=...)` |included in fixture|0.095|0.087|50,000 clusters of 20 subjects, 50,001 curve vertices|
| `curve(longitudinal_result)` no-band fixture |included in fixture|0.322|0.142|2 regimens×2 horizons, includes stagewise count extraction|
| `overlap(longitudinal_result)` no-band fixture |included in fixture|0.412|0.368|4 time/regimen panels, exact histogram aggregation|

The conditional-effect rug produced SVG files of 3,423.7 KiB at 100k and 3,423.8 KiB at 300k,
compared with PNG files 37.9/38.5 KiB. The million-row EP curve likewise used
20,000 rug segments and produced 3,414.3 KiB SVG versus 31.7 KiB PNG. Its 20,000-segment cap works as intended; vector cost
is still conspicuous. The influence line kept 100,001/300,001/1,000,001 vertices internally, but default
Matplotlib path simplification reduced this smooth line's SVG to 53.0/53.6/53.1 KiB. That output
size does not demonstrate bounded in-memory vertex count or a guarantee for all curves and
Matplotlib configurations.

The largest observed process RSS was 1,096.9 MiB at 1m on longitudinal overlap, including
the retained fit and estimation. The million-row weights construction-stage sampled peak was
1,075.2 MiB; this is not an allocation attributable only to plotting. Its saved fit already
occupies most of that memory. Source inspection
provides the stronger many-time-point warning: `node_weights` allocates three float64 n×T
matrices plus one boolean n×T matrix, 25nT bytes per regimen, and weights retains the selected
regimens together. At 1m subjects, 100 times and 2 regimens, that extraction alone is 5 GB decimal,
before the existing fit and temporary arrays. A continuous-time weights plot constructs an
arms×subjects×target-times probability product and selected-arm copies; its many-horizon
scaling likewise needs exact streaming summaries, even though its renderer draws only boxes.

## Producer cost is separate

Point fixtures use two normally distributed covariates, Bernoulli treatment with logistic
propensity, Bernoulli outcome with logistic regression law, sklearn LogisticRegression for
both models, one in-sample fit, seed 721. These cheap configured learners do not measure the
default learner library. Influence uses a Student-t(5) stored curve and a public
`make_estimate`; it is a synthetic plotting input, not evidence of inferential validity.
Longitudinal fixtures use the shipped two-node survival generator, 2 regimens, one fold,
LinearRegression outcome and LogisticRegression treatment/censoring learners. Conditional
fixtures use two uniform covariates, Bernoulli(.5) treatment, binary outcome with linear
probability law, and one continuous modifier with a 2-term Linear projection.

Longitudinal fitting took 12.256s/35.841s at 100k/300k before the weights call; the genuine
million-row no-band fixture took 13.508s. The conditional TMLE fixture took 16.232s/82.022s at
100k/300k before plotting. Those two rungs request production-default simultaneous=True:
source `estimators/tmle.py:1348` defaults on, and eligible multi-coefficient fits build bands
at `:2632` onward with the default 10,000 multiplier draws. Those costs were not profiled
into separate targeting/band components. Disabling simultaneous bands did **not** ensure a
million-row conditional completion: that combined process hit 180.028s at a monitored peak
686.4 MiB. The raw timeout has no completed stage timings. Do not attribute it solely to
bands, targeting, conversion, plotting or serialization without a staged follow-up.

The alternate genuine EP million-row fixture took 4.381s to estimate, and its public curve
completed construction, Agg draw and both exports. It is a different engine and interval
contract, not a replacement inferential claim for the timed-out TMLE. The updated external
harness now flushes stage-start/end checkpoints and the bounded runner retains the last one
on a future timeout; no extra heavy rerun was made merely to repair historical attribution.

Cold calibration asks for the complete cached nuisance report. Its weighted AUC helper
sorts predictions then loops in Python over tie blocks, even when the requested display only
needs bins. Reusing a prepared report separates that work from drawing and avoids repeating
it. Similar separation applies to `balance(result)` versus `balance(CovariateBalance)`.
The first-call timing includes that preparation; repeated views use the cached nuisance report
but balance should be supplied as a prepared object explicitly when reuse matters.

Summary-only public calls were smoke measured, not needlessly rerun at every n: sensitivity
uses a prepared truncation table; confounding a 26×26 contour; targeting a 300-row/50-half-sample
curve; learners a 120-row/3-candidate fit; bootstrap 1,000 saved draws; zipper 100 replications×3 targets
from a synthetic n = 40 estimator; repeats a 2-fold/2-repeat point fit. Their draw dimensions,
not original subject count, govern rendering. Actual input-generation seeds differ in reused
repository smoke fixtures and are recorded as fixture_seed. The original targeting smoke
left its half-sample RNG unspecified; a deterministic correction supplying seed 721 was retained as a new
attempt, preserving the first measurement.

Creating a default targeting curve is specifically **not** cheap merely because its plot is
small. The separate diagnostic/refuter assessment finds default 2,000 half samples materialize
arrays on the order of 24×draws×independent_units bytes, about 48 GB decimal for 1m independent
subjects. The plot consumes the summaries after this work; no rendering optimization fixes
that allocation.


The existing-library AUC microbenchmark used the same million weighted binary observations
and compared Cleverly's Python tie-block loop with sklearn.metrics.roc_auc_score. With unique
predictions the observed helper times were 1.161s versus 0.472s; with rounded ties they were
0.366s versus 0.298s. AUC values agreed within 1e-12, including a separate small weighted-tie
case with a zero-weight observation; both returned NaN when one class had zero total weight.
These are one observation per implementation/distribution, with order recorded, not a stable
speedup estimate or proof of complete semantic interchangeability. They justify investigating
an existing library replacement or NumPy vectorization before bespoke C++/Rust.

## Recommended work

1. Keep exact diagnostics and inference separate from display density. Expose display-only
   limits for the rug, influence line and large zipper studies; publish original/displayed
   counts and deterministic rule or seed/strata. The existing 40-bin overlap, ≤10-bin/model
   calibration and 10–40-bin bootstrap plots already aggregate exactly and need no subject
   sampling by default.
2. Stream exact weights summaries per regimen/node instead of retaining NodeWeights matrices
   solely to draw boxes. Keep exact maxima, truncation shares and effective counts. An opt-in
   sampled quartile mode must identify its approximation and never sample away tail warnings.
3. Reuse prepared balance/nuisance reports and avoid computing unrelated report metrics just
   to plot bins. Vectorize weighted-AUC tie handling or use an existing library routine after
   checking weighted/tie semantics, before considering bespoke native code.
4. For huge target/grid/candidate/split counts, add explicit selection or pagination rather
   than silently hiding results. Existing balance max_covariates 30 is a soft cap because all
   flagged covariates remain visible; make that clear when adding a hard display limit.
5. NumPy sort/quantile/histogram/cumsum, Matplotlib collections/renderer and contourpy contour
   generation already execute their core numeric/rendering work in compiled libraries.
   First remove duplicate passes, avoid large retained arrays and bound artist counts.
   No measured renderer result here justifies a custom C++/Rust rewrite.

No blanket numeric max_points default is established by this assessment. A candidate
influence display limit can scale with horizontal canvas pixels while preserving endpoints,
per-pixel envelopes and the exact top 1% annotation; exported vector zoom then has an explicit
display approximation. Rug limits can expose the current 20k cap and offer a fixed-bin density
view; seeded panel-stratified sampling would avoid the present stride's sensitivity to row
order. A zipper subset must retain full-study coverage/count labels and disclose selection,
especially if misses or extremes are deliberately oversampled.

The harness runs fresh subprocesses with 180s wall and 4 GiB RSS guards. All BLAS/OpenMP/NumExpr
thread limits are 1, backend Agg, and PYTHONDONTWRITEBYTECODE=1. Raw logs preserve errors if
any; a producer timeout is not a rendering failure. This is one fixed small-covariate,
two-node configuration, not an extrapolation to thousands of covariates, dozens of models,
long follow-up, arbitrary learner libraries or every supported result composition.
