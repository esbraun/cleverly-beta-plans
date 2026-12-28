# Batch H · Memory, cost and thread guidance

Stage 1, 2026-12-27. All eight findings reproduce on `codex/batch-h` at `9055fcedecf5`.
Keep separate changes and checks per row. Only wording changes at runtime. Preserve all
decisions, timing of checks and warnings, numerical outputs, counts, prices, labels and
inference. No study run, artifact edit or calibration. Paths below use `src/cleverly`,
`tests/unit`, and the user guide or technical reference under `docs`.

Edit `run-time-and-memory.md` together by topic. X293 owns ranking and retained fits,
X294 the curve row, X295 the link to the longitudinal formula, X306 default learner
pricing, X307 distinct times and X308 both thread paragraphs. Keep one detailed rule at
each linked destination. Check prose, links, example execution and docs impact after build.
Use the failing comparisons below as review checks for prose, executable tests for
numbers, examples and actionable diagnostics. Avoid tests of exact sentences.

Searched code, docstrings, tests, generated tables, accessible manifests, all 28
`docs/examples` notebooks (source and stored outputs) and `tests/unit/tutorial_semantics`.
No changed sentence is printed. In `ranking-exposures.ipynb` cell 14 (`identify`) only
`planned.total_fits` prints and the callback checks 50. The plan cells in `cross-fitting`
and `learner-choice` use other plans. No notebook rerun or generated table update identified.
The lean checkout lacks study data. The committed readings under
`tests/canonical/asymmetric-refit/` were searched too and quote none of these sentences.

## X230 · Categorical width

**Confirmed.** In `collaborative-tmle.md`, “The search's cost” counts every level.
`data/causal_data.py::_encode_covariates` drops the first sorted observed level and
`estimators/ctmle.py::CTMLE._plan_selector` reads the retained mechanism names.
A 500-row ATE preview with the archived seed-1 widths gives 90 numeric columns plus
275 levels (5, 10, …, 50) minus ten references = 355. The printed rule gives 365.
Show 63,190 nonempty sets per branch × 25 = 1,579,750 treatment fits, plus 25 outcome
fits = 1,579,775 total for the simple learners. The intercept fits none.

In `test_ctmle_search_cost.py`, compare the worked calculation with a planning-only
four-level, binary categorical and numeric fixture. The old rule gives width 7 and 700
search fits, the preview gives 5 and 375 (400 total). Include numeric-only control and
a boundary example (88 retained vs 89 counted, 97,900 vs 100,125). Keep encoding, strategy and strict
`SEARCH_FIT_LINE` behavior unchanged.

## X293 · Ranking memory

**Confirmed.** With logistic learners and ten folds, 100 binary candidates on 400 rows
give 2,000 fits, `peak_bytes=None` and one unqualified 514,081-byte note. On 200 rows,
one candidate gives 20 fits and 66,528 bytes, two give 40 and one 68,472-byte note.
Changing the second to three arms yields two unlabelled predictions (68,472 and 79,056).
`_planned_fits.py::PlanBuilder.absorb` scopes rows but `note` deduplicates bare text.

Pass an optional candidate name from `exposure_ranking.py::rank_exposures_plan` through
`estimators/tmle.py::_planned_fit_levels` and its private planning helpers to `_plan_memory_note`.
Use this prepared-data route because `_fit_defaults` forwards every keyword
of `_planned_fits` to data preparation and its signature must match `fit`.
Label only the memory note before absorption. Explain once in the ranking plan, its
docstring and `rank-exposures.md` that each check excludes joint adjustment and accumulated
results. Keep the retention advice for both `keep_fits` modes. Leave standalone
`_memory.preview_note`, generic deduplication, guards and aggregate peak unchanged.
In `test_rank_exposures_plan.py` match each candidate to its own bytes in notes and
`_summary/_setup.py::planned_fits_summary` at full detail (fails now even for equal
widths). Check distinct widths, a single candidate, standalone point plan, and execution
counts, entries and adjustment sets with both retention settings. Retain
`test_point_memory_guard.py` checks.

## X294 · Dose memory

**Confirmed.** Both `DoseResponseTMLE.fit` and the identified curve's `planned_fits`
on `test_dose_response_study.py::_frame()` with two folds, eight bins, logistic learners,
seed 0 and a one-byte budget report density alone and suggest fewer pairs or nodes.
Three pairs at 16 nodes per piece versus one at 8 changes `node_memory` from 78,432,000
to 35,308,800 bytes. Both retain the same density inputs (276,960, 1,248,000, 124,800).
With `test_dose_response.py::_phases` at 10,000 bytes, table 8,000 and nodes 5,000
or 12,000 get the same advice and the latter hides a second failure.

In `estimators/dose_response.py::DoseResponseTMLE._preflight_memory`, after the
unchanged pass check, list each exceeding term and GiB. Name the binding density
allocation (concurrent tables or reading plus twice kept). Fewer bins change the fitted
density model. Fewer concurrent fits help only a parallel term. Reserve fewer pairs or
`nodes_per_piece` for the node pass, explaining changed requests or quadrature accuracy.
Distinguish a higher explicit limit with sufficient RAM from freeing RAM, retain
`LEARNERS` and the no-reading fallback. Align `dose-response.md` and the
`scope-and-refusals.md` curve row. Extend both test modules across density only, nodes
only, both and equality/pass, explicit and mocked available RAM. Check remedies and
both failures (currently wrong), budget source, pre-learner stop and admitted preview
counts against counting learners. Keep margin, bytes, folds and guards unchanged.

## X295 · Fold workers

**Confirmed.** Both `longitudinal-tmle.md` and the `longitudinal/_memory_guard.py`
module docstring omit the fixed term already in `predict`. With `FitCounts` for IPSI,
10,000 units, five nodes, three regimens, horizon 5, width 155, one repeat, simultaneous
band, four jobs and ten folds, draw = 159638449.05516765 bytes and band = 40960000.
The printed rule yields 2,323,792,707 bytes. Adding 453 MiB once gives 2,965,049,359.
At three folds c = 0 and both give 1,962,774,723.

Print `(m−1)D + min(j,F)wD + c(F) + j×240 MiB + 64 MiB` only for j,F > 1,
D = max(draw, pooled). Convert table MiB by 2²⁰. Follow `share` componentwise, flat
below, linear between points, above by last slope floored at measured maximum, flat for
one point. Correct the nearby family comment to include `sdr_continuous_tablefree`.
In `test_longitudinal_memory_guard.py` compare the displayed arithmetic with unrounded
inputs through max(workers, replicates), band, learner and final ceil after ×1.35.
Omitting c fails the ten-fold comparison. Check interpolation, zero c, serial, single
fold and dominant replicates. Preserve generated calibration readings, replicate and
joint branches and every guard value.

## X306 · LTMLE prices

**Confirmed.** `longitudinal-estimators.md` promises an estimate and an hour warning.
`test_planned_fits_longitudinal.py::_two_node()` with an always versus never contrast
and seed 0 reports 80 top-level fits, 1,440 unpriced default candidate fits and
`default_core_hours=None`. Explicit logistic and linear learners give 80 top-level
fits, zero unpriced *default* fits and still no hours. `learners/_cost.py::COSTS` is
empty and `_cost_check.check` skips learner pricing. X138's handoff at plans
`251857b` and the 0.2.11 release notes confirm the failed holdout.

Keep the one-thread five-hour timeout and 22-minute CatBoost observation. Replace the
promise with the counts, `unpriced_members`, absent hours and a link to the runtime
guide. Distinguish collaborative survival selection's serial price and point C-TMLE's
search count. In `test_cost_warning.py` check both previews against the shipped table
without synthetic prices and stop at learner entry to check silence. The guide's
prediction of available hours fails on both. Keep simulated price tests, X163-F10 and
calibration untouched. Infer no multicore threshold.

## X307 · Survival walk

**Confirmed.** With `test_continuous_survival_cost.py::_frame`, two causes, 400 and
4,000 units, and times cycling through 1/20 to 1, both grid bounds are 20.
Point prices are 0.0208 and 0.208 core seconds. Fresh distinct frames give grids
108–163 and 1,032–1,523 and prices 0.11232 and 10.7328. All assert square growth.

Correct `survival/engine.py::ContinuousSurvivalTMLE._walk_work` docstring and
`SerialWork.why`, read by `learners/_cost.py::_serial_note` and `_serial_sentence`.
Each pass visits n × G × J cells. At fixed causes, work per pass is quadratic when
distinct grid times grow proportionally with n and linear for fixed G. Pass count and
whole fit time can vary. Update `continuous-time-survival.md` (run time and refutation
cost) and `survival-exact-times.md`. Distinguish tied observations from rounding
follow-up and explicitly targeting a binned grid. Keep alternatives, extrapolation,
X170-F3 advance disclosure, X170-F4 caching, prices and thresholds.

Replace the unconditional quote in `test_continuous_survival_cost.py:125` with checks
of the disclosed dimensions and scaling conditions in previews and warnings (fixed
support fails today). For one and two causes check all three prices from
`point_walk_seconds` on both grids, bootstrap scaling, and above/below-line decisions
at both fit entries before learners.

## X308 · CatBoost prediction

**Confirmed at the call boundary.** A recording binary logistic treatment classifier
on 200 rows with three folds and `threads_per_fit=1` received matrices of 67, 67 and
66 rows with no prediction options. `learners/_fitting.py::predict_probabilities` uses
`predict_mean` for 0/1. CatBoost is absent locally. The 1.2.10 traces reviewed at
plans `a153a6d` show constructor `thread_count=1`, omitted prediction count (method
default −1) and short original calls. The separate 256 serial replays used 5.637 vs
1.002 effective CPUs. They establish neither concurrent oversubscription nor a
LightGBM result.

In the runtime guide, `learners/_threads.py` overview and `methods.py::Runtime`
clarify the numerical pool limit versus learner training and prediction. Qualify the
timing example by training settings. Show a cloneable binary `ClassifierMixin`,
`BaseEstimator` adapter with explicit unchanged constructor parameters, fitting a fresh
CatBoost classifier with training count, seed and weights, exposing `classes_`, and
forwarding a separate count to `predict_proba` (omit keyword for the control).
Keep optional import inside fit. In `test_threads_per_fit.py` exercise the documented
adapter with a recording backend through clones and folds, check pool limit, class
order, weights, original calls and separate same-matrix replays with omitted and
explicit counts. Constructor alone fails the explicit prediction check. Use no CPU
threshold. Leave library routing and X146-F4 behavior alone.

Correct only `tests/studies/blip_projection.py::EarlyStoppedCatBoost` prose and
`CONFIGURATION["learners"]["learned"]`. Both prediction methods omit the keyword.
`blip_projection_ladder.py` inherits the description. Add two linked corrections under
“Descriptive manifest text” in `tests/canonical/provenance-revisions.md` for
`blip_projection/manifest.json` (`configuration.learners.learned`) and
`blip_projection_ladder/manifest.json` (`configuration.learners`). Explain why the
constructor setting applies to training and the description has no computational
effect. In "Study module edits after a run" record the original module hash for both studies
(`cf63a669…`) and the edited source hash, linking those corrections. Preserve study
calls, manifest hashes, artifacts and the constructor assertion in
`test_blip_projection_design.py`.

## X309 · BRR fold cap

**Confirmed.** Use `test_replicate_weights.py::_brr_frame` with 16 strata, two PSUs
each, `id="psu"`, BRR strata `st` and the four-fold `_drtmle()` from
`test_constant_target_in_fold.py`. Both 10 and 30 rows per PSU give the same
rare-level advice in `DataError.refusal.condition` and no alternative. The first
pooled preview counts 616 fits. `TMLE._folds` calls `learners/crossfit.py::psu_balanced_folds`,
capped by the fewest positive-weight PSU groups in a stratum.

Inside the existing failure in `estimators/_strata.py::refuse_untrainable_leave_two_out`,
use the realized two-fold count to explain that leaving both out empties training.
Name the paired cap for stratified BRR only. More rows in those PSUs cannot lift it.
Keep the warning against searching seeds or fold counts, sharing that portion of
`_POST_DRAW_REMEDY`. Put pooled guidance in `alternative`. Other folds' production
predictions used to train the reduced regressions can depend on the held-out fold.
A pooled preview guarantees neither admission to fitting nor inference. Keep the
existing rare-arm and inner-class remedies, reason, declaration checks, guards and
X278 catalog unchanged.

Align `dr-tmle/supported-estimands.md`, `dr-tmle/targeting.md`, the DR row of
`scope-and-refusals.md` and `methods-learners.md`. In `test_drtmle_crossfit.py`
check both BRR sizes through preview and fit before learning, rendered and structured
guidance (fails now), pooled preview, feasible three-fold control and genuine sparse
arm separately. Retain the latter's collection advice and the existing
`test_constant_target_in_fold.py` witness.
