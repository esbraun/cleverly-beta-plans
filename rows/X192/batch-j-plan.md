# Batch J · Trials with external data

Stage 1, 2026-12-27, `codex/batch-j` at `9055fcedecf5`. All six findings stand.
Only descriptions and one inventory status need change. Preserve estimates, SEs, intervals,
p-values, support labels and refusals throughout. No study runs or artifact edits. Paths below
are in the library. Runtime examples use `tests/unit/test_atmle_workflow.py`'s `_frame(600)`,
trial population and `_method` (seed 7). For prose, compare claims with their sources in
review and check links and the docs build. Avoid tests of wording.

## X192 · Model inventory

With five outer and five learner folds, both linear regression and a constant
`DummyRegressor` give `assess().diagnostics["nuisance_models"].status == "passed"`.
The combined Checks table passes “the three prediction models”. Only selections, maximum
term counts and learner names enter the detail. The pooled target on `_uncovered_frame()`
correctly sends support to attention (68.6% below the floor).

In `src/cleverly/assessment.py`, change only the `nuisance_models` return of
`_augmented_trial_item` via `_nuisance_item` to `AssessmentStatus.COMPLETED`. Keep detail,
retained report, availability and all diagnostic rules. Use this example for the distinction
in `docs/user-guide/assessment.md`.

Status readers to exercise or leave intact:

- `_interpreted` feeds `_validation_items` and `run_all`. `AssessmentReport._presented`
  prefers validation for duplicate names. All three frames use `_item_columns`.
  `ValidationReport.passed` and truth testing use `_BLOCKING`. `attention` and `omissions`
  use `_ATTENTION` and `_OMISSIONS`. Both statuses are settled and nonblocking.
- In `_assessment_summary.py`, `_status` via `vocabulary.STATUS_WORDS` gives “done” in
  item repr, validation and diagnostic rows and full detail. `assessment_summary` moves the
  row from ordered checks to results. `_omitted`, findings, counts, attention readings,
  `_validation_state`, summary headers and report repr keep the same aggregate outcome.
  HTML uses the same summaries. `_combined_candidate_item` reads status for rankings only.
  Capability and refusal paths read separate capability statuses.

- The build found one more reader. The assessment cell in
  `docs/examples/trial-with-external-data.ipynb` counts passed rows, and its assessment
  reading and concluding text say all four passed. The tutorial callback
  `tests/unit/tutorial_semantics/trial_with_external_data.py:_check_assessment` expects
  four passes. The correct reading is three passed checks and one completed model inventory.
  Done: the prose and the callback say so, and the notebook was executed again.

Extend the workflow battery tests with both learners, a held-out error difference and the
four-role missingness case. Require completed rows and results grouping (fail today),
intact names/counts and a visible overlap warning. Preserve the experimental projection caveat.

## X193 · Evidence and exception

Both `tests/canonical/adaptive_tmle_{trial,selective}` logs and manifests identify clean
reruns at `65a9ed7f`. Git blob SHA-256 checks matched performance, controls and replications.
Filtering Study A's `performance-tests.csv` on `reported=False` gives 16 passes at 2,800
replications each, coverage 0.9325 (`a3_pi`) to 0.9550 (`a5`). Exclude `b1y` (0.8836).
S6 has 2,400 per form, coverage 0.94375 CV and 0.94333 pooled. Only CV missed bias,
with 99% upper endpoint 0.03657 above 0.03557. Pooled passed.

In `docs/technical-reference/method-evidence/adaptive-tmle-trial.md` replace the pending
S6 limitation with those bias facts and a link to `adaptive-tmle-selective.md#the-accepted-reading`.
There, pair X201's recipe with the rerun results. S6 targets the pooled population with
both external arms possible. Keep the experimental qualification. Correct Study A attribution
on the trial page and in `../adaptive-tmle.md`, distinguish declaration `c6f9e51c` from
rerun, and correct the trial fixture README's “not yet run” heading. Reconcile the stale
0.931–0.953 in the technical text and `../index.md`, including the index's S6 CV 0.937.

Check these summaries against the keyed measurement tables and CSVs in review. The trial
control summary also fails today against `controls.csv`. Use K2 projection/effect
0.9536/0.0175, K3 targeted/omitted 0.9325/0.5311 and K5 pooled against trial 0.0225.
Prefer links over duplicate numbers. Keep gates, exception, reporting rows and verdicts.

Build adjustments shared with X192 and X201. The docs impact check routed the trial guide,
so clarify the inventory grouping and the bias exception there. Remove the obsolete S6 owner
paragraph in the handwritten part of `method-evidence/red-cells.md`. It conflicts with that
page's exception summary and `test_the_selective_row_is_unowned_and_the_green_stratified_row_is_released`.
The ledger and its generated tables stay unchanged.

## X201 · S6 outcome solver

Both S6 cells go through `adaptive_tmle_selective.draw_and_fit`, `adaptive_tmle_trial.fit_cell`
and `_learners` to `tests/studies/_atmle_laws.py`'s `flexible_learners` for the Gaussian outcome. The constructor
omits the combiner at both commits. In `learners/super_learner.py`, `_combine` resolves
`auto` to NNLS at declaration and `cc_ls` at rerun. Rerun module hashes match. The log's
Python reuse is keyed by HEAD at both commits (`tests/canonical/regenerate.py`,
`run_key`, `git_state`, `_claim_scratch`). On identity predictions, unit weights and
y = (0.8, 0.5, 0.2), auto and explicit simplex least squares give (19,10,1)/30,
rescaled NNLS gives (16,10,4)/30.

Correct the S6 page's fit and unchanged-learner claim alongside X193, the selective fixture
README replay and exception notes (date old replay observations and distinguish candidate
seeding at rerun), `tests/studies/adaptive_tmle_selective.py`'s `CONFIGURATION["learners"]`
and the explanatory reason in `tests/studies/evidence/red_cells.py:ACCEPTED_BY_EXCEPTION`.
Link the page and README to a `configuration.learners` correction under “Descriptive manifest
text” in `tests/canonical/provenance-revisions.md`. Explain that no computation reads this
description. Leave the manifest, hashes, owner, decision, key, learners and labels intact.

In `test_adaptive_tmle_trial_design.py` check both constructed outcomes on the identity
witness against explicit solvers and require the future configuration's solver identifier
to match the observed choice (NNLS fails now). Infer no bias or coverage change.

## X250 · Default method

`docs/user-guide/methods-learners.md` opens with a universal TMLE default. On one identified
trial, omitted and explicit `atmle` calls to `planned_fits` each give 75 fits and 1,350
candidate fits. Explicit `tmle` raises `CapabilityError`. On point-treatment ATE with
binary Y = 1[Y > 1], omitted and explicit `tmle` both give 20 and 360.

Qualify the opening and link the existing trial section and `trial-with-external-data.md`.
Check the published default against those calls (the opening fails on trial today).
Keep `study.py:IdentifiedEffect._checked_method`, `_trial_method` and all refusals unchanged.

## X269 · Transformed target

For CV and pooled, `contrast` with analytic slopes 1, 2 and −1 scales points and endpoints
correctly. Doubling gives 2.30830 and 2.23119 respectively. All six retain the original
support reason. Even the reversed estimate's `to_frame()` and aliased forest note claim
the original projection and conditionally the original effect.

In `estimators/atmle_result.py`, let `AdaptiveTMLEResult.contrast` keep the result of
`inference/results.py:smooth_contrast` and replace only its support reason using a
trial-specific variant of `_support`. Describe the supplied function of the projection and,
under the untestable oracle approximation, the same function of the trial effect. Never
infer the function from a name or slope. Keep the base reason, shared `_support.py`
combination, experimental label, F40 evidence and `working_model_projection` status.

Document in the contrast docstring and `docs/technical-reference/adaptive-tmle.md`.
Extend workflow tests across both forms and all three maps with default and explicit names.
Check both targets in support, frame and `plotting.notes(plotting.forest(...))` (doubling
fails today), signed point and influence scaling, squared variance scaling, absolute SE
scaling and ordered endpoints. Compare p-values with the unchanged shared calculation.

## X292 · Penalty paths

With five outer and five inner folds and linear/logistic learners, `planned_fits` gives
75 learner fits and promises 60 paths of 100 penalties. Recording `_RLoss.path` gives
50 full inner grids and ten final prefixes totalling 25 points, hence 5,025 overall.
For a single column x = 0,…,29, unit multipliers, no free column and folds x mod 3,
`select_working_model` with responses sin(x), x and zero gave lengths (100,100,100,1),
(100,100,100,100) and (1).

Correct only `estimators/atmle_result.py:plan_trial_effect`'s note and the technical page's
lasso description. Per effect and bias model, once pooled or per CV outer training set,
each inner fold uses the full grid (up to `atmle._N_LAMBDA`), then all selection rows use
the prefix through the first risk minimum. Zero maximum penalty gives [0] and skips inner
paths. State maxima separately from learner fits. Grid lengths predict neither iterations
nor elapsed time.

Extend `test_atmle_streamed.py` and `test_atmle_parallel.py` with those witnesses. Compare
the note's bounds and final rule with grids passed serially, at dispatch to `_fold_path`
and inside selection workers under supported `n_jobs` routes (a parent spy misses child
calls). The exact-length promise fails on short and singleton grids. Keep solver, scheduling,
memory checks, point parity and planned versus observed learner counts in `test_planned_fits.py`.
