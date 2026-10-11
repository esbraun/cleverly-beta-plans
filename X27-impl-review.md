# X27 implementation review: cross-fitted longitudinal MSM targeting

Reviewer: Opus, high effort. Scope: `agent/beta-x27` commits a2f549e0 (code), 54e9cd46 (tests),
e0e17486 (docs), d88613e7 (study declaration), and the merge b867be5e. Worktree untouched (no
edits, no commits). Probes ran single-process or at `-n 2`; scripts are in the plans directory
(`_x27rev_*`).

## Verdict

The construction is correct, and it is the approved one. No blocker. Two Medium findings: the
declared failure rule departs from the approved plan (1), and the reduction tests run below the
attainable solver floor (2). The rest are Low. Fix 1 to 5 before the study run, because 1 and 4
change the study module, whose bytes the manifest records.

## What I verified (no change needed)

| check | evidence |
| --- | --- |
| pooled construction | `untargeted_fold_recursions` (sequential.py:1399) carries `node.initial`, never a targeted value. It fits no fluctuation and reads no mechanism. `backward_pass` (msm.py:639) makes one `solve_fluctuation` per node over the stacked live cells. `fitted_on` is every follower (`_pooled_node` sets `masks.following(time)`). The offset is the stitched initial fit, and the loss weight is `w * h * counterfactual` from the out-of-fold cumulative mechanism. `_project` projects the stitched `steps[0].targeted`. A link round calls `one_pass(beta)` over the fixed `stitched`, so no learner refits. T7's class-level counter confirms `K * sum(horizon)` fits. |
| per-regimen path | `_fit_regimen_crossfit` calls the same function with one cell. The diff shows that the loop body moved, with no change in arithmetic. |
| deletions | grep over src/docs/tests finds no `_crossfit_msm`, `_FoldPass`, `_FoldSolve`, `aggregate_fold_fluctuations`, `warn_on_fold_convergence`, slabs, `STITCHED_SCORE_Z_TOLERANCE`, `z_tolerance` or `_standardized_score`. The remaining hits are the test asserting absence and historical prose about the replaced construction. `cross_fit_companion` stays for point-treatment readers. `Fluctuation.folds` stays for `_solve_by_fold`. ruff check, ruff format --check and mypy (3 files) are clean. 565 tests in the 9 other touched test files pass at `-n 2`, and 75 in the 3 X27 files pass. |
| bit identity | I re-recorded the 8-subject baseline from a fresh detached worktree at b867be5e and compared it with HEAD d88613e7: all 8 EQUAL (`_x27rev_baseline_*`). The author's probe uses only the known mechanism, so it never exercises the `cross_fit_companion` to `cross_fit_predictions` swap. I added 3 learned-mechanism subjects: LogisticRegression at K=5, a SuperLearner mechanism at K=4, and survival at K=3. All 3 are EQUAL, mechanism arrays included (`_x27rev_bits.py`). |
| tol deviation cause | `_x27_sat_probe.py` rerun. At tol=1e-10 with K=5, the gap is 1.1e-10 exactly when the Newton counts differ: per-regimen `[2,2,1,1,2,3]` against stacked `[3,2]`. At tol=1e-12 with K=5 the counts match and the gap is 1.8e-15. At K=1 with tol=1e-12, the counts differ again and the gap is 1.2e-13. It is a stopping-rule artefact, not a convergence defect (but see finding 2). |
| mutations (mine, pytest plugin, no source edit; `_x27rev_mut/`) | **fold-local** (each fold solves on its training followers and keeps its held-out rows): 13 tests fail, including T1 on all three grids, T4, T7, T9, T10 and the e2e reductions at K=5. **fold-averaged epsilon**: the same 13 fail. **untargeted carry in the pooled pass**: 8 fail. **unbounded cumulative mechanism in the pooled pass**: 1 fails (the truncation replay only). |
| merge b867be5e | Roadmap: the X8 row and section (delivered in the stack) and F20 (delivered on main) are both correctly gone. Verdicts take part (e) from main and parts (f), (g) and (i) from x25. references.md keeps both sides (main's F20 ordering and every X25 addition). |
| Linux exact pins | I found no `==` or `.hex()` against a literal computed on Windows. Every `array_equal` and `==` compares two values computed in one process (T2, T12 critical value, `LOGIT_TRUTH`). The literals use `approx`, `rtol`, or an inequality with headroom (T14 0.35 against a measured 0.104). |
| study declaration | The design test passes (8 tests, 7 s). Declared cells equal published cells. Streams do not collide. The seeds 20262701/2 are new. The band rule holds: 4,000 meets control power and 2,400 does not. The logit truth comes from an independent Newton solve, with a score below 1e-13. The R runner uses the same projection weights as `canonical_longitudinal_msm` (0.1/10/0.1/10). An `lm.wfit` identity check runs inside it. `extra_files` covers every sourced R file. `_required(STUDY)` minus `STUDY.modules` is empty. |
| cluster floor on an MSM fit | Probe: `_clustered(19)` raises `CapabilityError` on `.ci`, so X25's floor of 20 applies to `msm_regimen[...]`. |
| prose | `python -m tests.prose`: no undecided findings in the touched files. The 24 prose and ledger tests pass. |

## Findings

### 1. Medium. The declared failure rule departs from the approved plan

Evidence. Plan 3.4 (adopted from review finding 5) says that "a failure in a declared cell in the
full run is treated as red: the red-cell policy below applies and the failure count is published".
The committed rule is different. The docstring of
`tests/studies/canonical_crossfit_longitudinal_msm.py` says that "the run stops, the failing cell
is recorded and dropped with its gap stated as a page limit, and the run repeats without it". The
docstring of `tests/unit/test_crossfit_longitudinal_msm_design.py` says the same. The progress
note does not record this as a deviation. A cell dropped after the declared run has seen it fail
is selection on outcome. The failure (for example, a logit alternation that stalls, or a training
fold with no follower of `early` under trees) is itself the finite-sample evidence the gated page
must show. The code also cannot publish a count: `_fit_set_rows` and `_band_rows` catch nothing,
so one raise aborts `map_parallel`, and `failed_replicates` is always 0.

Required fix. Restore the plan rule in both docstrings: the 2,000-draw probe may drop a fit set
*before* the run, and a failure *in* the declared run is red under the declared red-cell policy,
with the count published. Make that executable. Catch the exception per replication, emit rows
with NaN estimates and a nonzero `failed_replicates` (the harness column already exists), and let
the shared verdicts fail the cell. Never drop a declared cell, or rerun, after the declared run
has started.

### 2. Low-Medium. The reduction tests run below the attainable solver floor, and one doc number is now wrong

Evidence. `tests/e2e/test_ltmle_msm.py::TestASaturatedModelIsThePerRegimenReport::test_it_holds_through_a_link[5]`
at `REDUCTION_TOL = 1e-12` emits `ConvergenceWarning` from msm.py:654: "did not drive the
relative score below 1e-12 after 3 iteration(s) (relative score = 2.25e-12)". The inner Newton
stops on step size, and the outer check labels the result `max_iter_reached`. So the logit
reduction at K=5 is asserted on a fit flagged non-converged. That fit is at floating-point
granularity, not at an iteration cap. The cause of the gap at 1e-10 is benign (see the probe
above). The fix therefore belongs in the pins, not in a tolerance below the attainable floor.
`docs/technical-reference/msm-projections.md:111` also says "Elsewhere it is `1e-11`". At the
default `tol=1e-10` the five-fold gap measured 1.1e-10, so that sentence is now false for the
cross-fitted fit.

Required fix. Choose one of these two options:

- Keep the default `tol=1e-10`, and pin the reduction at a stated O(tol) bound: rel 1e-9 on
  `beta` and the IC atol from the probe. The comment gives the reason, which is a different
  Newton stopping iterate.
- Use `tol=1e-11`. Assert `msm_fits[0].converged`, and turn `ConvergenceWarning` into an error in
  those tests.

Rewrite msm-projections.md:111 to say that the gap is of the order of `tol`, with 1.1e-10 measured
at the default for five folds.

### 3. Low-Medium. Stale or broken reader-facing text in longitudinal-tmle.md

Evidence:

- Line 276 (the `n_folds=` row) says: "The mechanism fit keeps one prediction slab per fold, so the
  mechanism costs $K$ times the memory ... and the saved result grows by the same factor". The
  slabs are deleted, so this is now false. The `LTMLE` docstring was corrected, but this table row
  was not.
- Lines 420-421 read "`shifts=`, `incremental=`, a and a stochastic categorical node stay refused".
  The edit left a broken sentence.
- Line 310 says one mutation reads "one fold's mechanism slab". M2 now refits fold 0's model
  (`refit_fold_mechanism`), and no slab exists.

Required fix. Rewrite all three. Then run `python -m tests.prose` with `--update`, judge the
findings, and run `nox -s docs` (progress already notes the post-build edit to evidence.md).

### 4. Low-Medium. `in_sample_agreement` does not publish the declared statistic, and its published columns look like failures

Evidence. Plan 3.4 declares "the mean of $|\hat\beta_{cf}-\hat\beta_{in}|/\widehat{SE}$ ...
quoted through `claims.py`". The rows are instead a `control_row` with truth 0 and the raw
difference. The SE is the cross-fitted coefficient SE. I ran `generate_property_rows(budget=3)`
and `summarize_properties`. For these rows the summary publishes `se_ratio` 82.8 and 57.5,
`coverage` 1.0, `standardized_bias` ±1.5 and `bias_equivalent False`. None of these is the
declared quantity, and a reader can take several of them for failed checks. The mean |diff|/SE
itself is about 0.02 to 0.03. A row reported without a verdict is acceptable here. Three facts
support that: the lmtp pairing is the gate, T14 pins a deterministic bound on five seeds, and
`DIAGNOSTIC_ROLE` with `passed=True` follows the `fold_policy` convention, which document.py
renders as "reported".

Required fix. Make the published row carry the declared statistic. Two options:

- Emit `estimate = diff / se` per replication with truth 0. The summary's `mean_estimate` of the
  absolute value then becomes the quantity, and `estimate = |diff| / se` matches the plan exactly.
- Add the statistic as an extra column in `summarize_properties`.

Name it in `descriptions.py`, and have the page quote it through `claims.py`. This edits the study
module, so do it before the run.

### 5. Low. The declaration commit has no measured budget table

Evidence. Plan 3.4 says that "the declaration commit replaces it with a measured table (cells, R,
n, fits, seconds per fit)". The timings are only in `_x27_smoke.log`, outside the repository. The
module and the README give no per-family fit counts or seconds.

Required fix. Add the per-family table to the properties-module docstring or to the fixture
README before the run. Include the fit count of the 8,000 tree pairs and the 4,000 band
replications.

### 6. Low. `STUDY.modules` omits `tests/canonical/lmtp_crossfit/audit.py`

Evidence. Plan 3.4 lists `audit.py`, and the sibling `canonical_ltmle_crossfit` lists it at line
89. The provenance gate does not require it: the Python import walk is complete, and `Reference`
records the R sources.

Required fix. Add it for parity with the sibling, or state in the module why the container audit
script is not a study input.

### 7. Low. T11 does not test the cross-fitted MSM below the cluster floor

Evidence. The deviation from J=12 to J=40/21 is justified, because X25's floor of 20 makes J=12
non-inferential. But no test asserts that an MSM fit at J<20 withholds the interval. My probe
shows that the code does withhold it (J=19 raises `CapabilityError` on `.ci`). The plan's T11
intended to exercise the withheld path too.

Required fix. Add a cheap J=19 case to `test_cross_fitted_longitudinal_msm.py`. Assert the
withheld status and that `.ci` raises for `msm_regimen[duration]`.

### 8. Low. The M1 docstring overstates its fidelity

Evidence. `test_m1_...` says "The deleted construction, rebuilt here". The patch solves on each
fold's training followers. Its offset is the stitched out-of-fold initial fit, and the fit keeps
one `beta`. The deleted path used each fold's own training-row predictions and a `beta` per fold.
The witness is real: my fold-local and fold-averaged probes each fail 13 tests over the suite.

Required fix. Reword the docstring to "a fold-local fluctuation over the stitched initial fit".
Optionally, cite the stronger probe in the PR body.

### 9. Low. Test hygiene

- `tests/unit/test_longitudinal_nuisance_diagnostics.py:630`: the docstring still says "the third
  value `cross_fit_companion` returns". The mechanism now calls `cross_fit_predictions`, which
  returns two values. Rewrite it.
- The unbounded-mechanism mutation (pooled pass divides by the raw cumulative product) is caught
  only by the truncation-replay test. Optional fix: add one assertion that, on a fit with an
  active `g_bounds`, `step.clever` divides by the bounded `fit.cumulative`.

### 10. Info. Items to settle before the PR (already in the progress list)

- `docs/roadmap.md:73` and `:320-340` still list X27 as refused ("raises `ValueError` at
  construction", "the study is unpaired"). The verdicts row (l) and the docs already say
  "shipped". The merge also left X27's grid row at priority 1.6, a duplicate of X25's 1.6. Delete
  the row and the section, and add the F1 policy-cell clause (plan 2.9), as progress step 2
  states.
- `ordinary-longitudinal-msm-projection.md:136`, the msm-projections evidence table and evidence.md
  say that the registered study "covers" or "pairs" the projection before any run exists. That is
  acceptable only if the PR ships with the run artifacts and the new page. Do not open the PR
  before the run, the document, and the links.
