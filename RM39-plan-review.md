# RM39 plan review (plan rev 1 + orchestrator decisions of 2026-10-07)

Reviewer: plan-review subagent, 2026-10-07. Read against `origin/main` at `572501b8`.
PR #272 is already **merged** (`572501b8 Merge pull request #272`), so the RM39 row is on main.
Every row finding below is therefore a correction that the RM39 implementation PR must make
to the row, or record in its PR body, before the row leaves the roadmap.

Read: AGENT-BRIEF.md, RM39-plan.md (incl. decisions), `_rrunner_failed_scan.py`, `gh pr diff 272`,
`CLAUDE.md`, `method-benchmarking.md` (:20-35, :215-300), `testing-strategy.md` (targeted
reruns, result-neutral edits), `provenance-revisions.md`, `study_harness.R`, all 47 harness
runners (grouping/collect/seed survey), `ctmle3_oat/run_ctmle3_oat.R`, `ctmle_selector/run_ctmle.R`,
`drtmle/run_drtmle.R`, `zepid_cvtmle/run_zepid_cvtmle.py`, `regenerate.py`, `declared_run.py`,
`schema.validate_replicates`, `pairing.paired_wide`, `comparison._bounds/equivalence`,
`properties.run_cells/replicate_row/control_row/require_complete`,
`property_verdicts.apply_shared_verdicts`, `inference.standardized_bias_verdict`,
`src/cleverly/validation/simulation.py` (`CoverageStudy`), `cleverly.exceptions`,
`tests/unit/test_method_evidence.py`, `test_study_provenance.py`, `test_canonical_runner_parity.py`.
No test was run (heavy study on the machine); one `python -m tests.prose --path docs/roadmap.md`
report run only.

Severity counts: **3 blockers, 12 majors, 12 minors.**

---

## Blockers

### B1. Moving the three R runners onto the harness fails a gate that has no ledger route, so "no study re-run" is false as planned

- **Location:** plan (a).6, (e) rows 2-3, section 4; row part (e).
- **Evidence:** `tests/unit/test_canonical_runner_parity.py:176-199`
  `test_every_file_a_runner_sources_is_hashed_by_its_own_manifest` reads every
  `source("/fixture/...")` in each `*/run_*.R` and requires the sourced file's name in **that
  study's** `manifest.json` `reference_sha256`. Its failure message is "Add it to
  Reference.extra_files and regenerate". `ctmle3_oat`, `ctmle_selector` and `drtmle` manifests do
  not record `tests/canonical/study_harness.R` (they never sourced it). Once `run_ctmle3_oat.R`,
  `run_ctmle.R` and `run_drtmle.R` source the harness, the test fails for all three. Unlike the
  hash gate in `test_method_evidence.py:185-216`, this test reads no ledger. The module docstring
  (:11-16) also states the design history: "collapsing one is a regeneration rather than a
  refactor, and the three left out are the ones whose fits consume randomness, where harmonising
  the core count could move a published number."
- **Remediation (pick one, record it in the plan):**
  1. Keep the three runners (and `run_zepid_cvtmle.py`) off the harness. Edit each in place to
     record failures and checkpoint through a small sourced-free copy, or through a
     helper that is *not* sourced (inline). Gated runner hashes still move, so each needs a
     ledger row and a byte-identity witness. This keeps "no re-run".
  2. Move them and regenerate the three studies in this PR (the user's policy allows it; it must
     then appear in section 4, with run cost and the regeneration ordering rule).
  3. Add a ledger route to the parity test (a third table in `provenance-revisions.md`:
     "reference sources a manifest omits", study | source | judgement, ratcheting like the
     Python module gap table). This is a new gate exception and needs its own falsifiable
     witness; it is the most work and the weakest evidence.
  Option 1 or 2 is recommended. In every option, establish empirically that `run_ctmle3_oat.R`
  is deterministic (see M7), because the docstring above says it may not be.

### B2. The "no gain from a failure" imputations are not a worst case for several gated statistics

- **Location:** plan (c).7; row part (c) "no gain from a failure".
- **Evidence:** the gates are not all one-sided or monotone in one imputed direction.
  - **Two-sided bands.** `apply_shared_verdicts` (`property_verdicts.py:316-322`) requires
    `ratio.within(*margins.calibration_se_ratio)` (0.93, 1.07) **and**
    `coverage.within(*margins.calibration_coverage)`. Positive efficiency cells require
    `se_ratio.between(*se_ratio_sanity)` (0.80, 1.20). A single "against the claim" direction
    does not exist for a two-sided band. For coverage, "not covered" is adverse only to the
    lower edge. For the SE ratio, min/max imputation raises the empirical SD and so only tests
    the lower edge; the upper edge is attacked by imputing at the survivor mean (which
    minimizes the SD).
  - **Disjunctions.** The efficiency control passes if
    `coverage_ci_upper < 1-alpha` **or** `coverage_ci_lower >= floor` (:297-299). For a
    disjunction the worst case can be an *intermediate* split of the k failures (both extremes
    pass, a middle split straddles). No direction table can encode this.
  - **Data-scaled margins.** `standardized_bias_verdict` (`inference.py:168-194`) sets
    `margin = margin * np.std(errors)` from the same errors. Extreme imputation inflates the SD,
    which *widens the margin* about linearly while the interval half-width grows only as
    SD/sqrt(R). The equivalence leg does the same with `mean_margin = paired_difference *
    pooled_sd` (`comparison.py:318-327`). So min/max imputation can make the bias and the
    paired-similarity verdicts easier, and it is not the adverse point.
  - **Reference-side failures in non-inferiority legs.** `rmse_ratio` (subject/reference) and
    `coverage_difference` (subject - reference) in `_bounds`. Imputing a failed **reference**
    replicate at the observed min or max *raises* the reference RMSE and so *helps* the
    subject. The adverse value for these legs is the reference's best case (estimate = truth,
    covered = 1). The plan never states it, and the plan's direction table is written for
    property families only.
  - The complete-case analysis must also pass, so no imputation can make a verdict easier
    than the survivors-only verdict. But under informative failure the survivors-only verdict
    is itself the easy one, and the imputations are the only protection the row promises.
    As written, they do not deliver it for the cases above.
- **Remediation:** replace the per-family direction table and the "min, then max" rule with a
  per-statistic rule that brackets the worst case, and test each case with a nonzero witness:
  1. **Indicator rates** (coverage, rejection, simultaneous coverage): evaluate the verdict for
     every count j = 0..k of failures imputed as the favourable outcome; pass only if every j
     passes. Exact, needs no direction table, handles two-sided bands and disjunctions. Cost:
     k+1 Clopper-Pearson evaluations, with k <= 5% of R.
  2. **Location statistics with a data-scaled margin** (standardized bias, paired mean
     difference): hold the scale (SD, pooled SD) at its complete-case value. `standardized_bias_verdict`
     already takes `scale=`. With the scale fixed, the statistic is monotone in each imputed
     value, and the all-min and all-max imputations are the worst case.
  3. **Spread statistics** (SE ratio, efficiency ratios, spread slopes, calibration excess):
     evaluate every split j = 0..k between the survivor min and max (the sample variance is
     concave in j) **and** the survivor-mean imputation (the minimum variance). Pass only if all
     pass.
  4. **Paired non-inferiority legs:** subject failures take the extremes (rule 2/3); reference
     failures take the reference best case (estimate = truth, covered = 1). This bound needs no
     range assumption.
  5. Families whose statistic has no rule (necessity displacement, warning rate, fold policy,
     contraction ladders) publish a red cell with reason "failures not accountable", not a
     refusal (Q1 says red, not refused).
  6. Mutation controls (fast tier, synthetic): a two-sided band cell broken only through the
     upper edge; an efficiency control broken only at an intermediate split; a bias cell that
     passes min/max imputation only because the SD-scaled margin grew; an RMSE non-inferiority
     cell that passes only because reference failures were imputed at extremes. Each must turn
     red under the new rule and must pass under the plan-rev-1 rule (the control proves the rule
     matters).
  7. Keep the statement in the docs that range-bounded imputation of continuous values assumes
     a failed value lies within the observed range, and that the declared bound limits that
     blind spot. Rules 1 and 4 need no such assumption.

### B3. No design keeps a bug from becoming a counted failure (decision Q6), in R or in `run_cells`

- **Location:** plan (a).1-2, (d).1, (d).3; decision Q6 ("A bug must never become a counted
  failure").
- **Evidence:**
  - **R.** R errors carry no useful class; the plan records *every* `study_error`. The runners
    and adapters hold about 200 deliberate `stop()`/`stopifnot()` calls (count by grep, e.g.
    `lmtp_crossfit_adapter.R` 19, `lmtp_competing_adapter.R` 14,
    `tmle_mar_attributable/run_study.R` 13). Many are contract assertions about the comparator:
    `drtmle/run_drtmle.R:61-62` "propensity bound active" (the comment says a row that exists is
    one the bound did not bind on), `tmle_mar_attributable/run_study.R:44` "R would clip it",
    `:105` "tmle refitted a nuisance instead of using the supplied predictions", "missing truth
    for ..." (a join bug). Under the plan each becomes a counted failure. At bound 0 that gives
    a red cell, but with the typical declared bound of 0.01 (Q3) these replicates disappear
    inside the bound. They are also the informative ones (near the propensity bound).
  - **Python.** `run_cells` keeps `CoverageStudy`, whose `run_replication`
    (`src/cleverly/validation/simulation.py:762`) does `except Exception` and returns a
    `ReplicationFailure`. A `TypeError`, `AttributeError` or `CapabilityError` in some
    replicates is counted, against Q6. The comment at `:731` already records the hazard for a
    refusal.
  - **Ordering trap.** `CapabilityError`, `MethodConfigurationError` and `DataError` all
    subclass `ValueError` (`cleverly/exceptions.py:36-54`). A recorded-class list that contains
    `ValueError` must test the re-raise list first.
- **Remediation:**
  1. **Python:** `fit_replicates` uses default-deny. It re-raises the Q6 list, then records only
     an explicit allow-list, then re-raises everything else. Classify a plain `ValueError` /
     `RuntimeError` by the module of the innermost traceback frame: raised inside `cleverly.*`
     it is a bug unless it is `DataError` or `LongitudinalError`; raised inside `numpy`, `scipy`,
     `sklearn`, `statsmodels` it is a fitting failure. Put the allow-list in the plan:
     e.g. `DataError`, `LongitudinalError`, `numpy.linalg.LinAlgError`, `FloatingPointError`,
     `ZeroDivisionError`, `OverflowError`, library-origin `ValueError`/`RuntimeError`.
  2. **CoverageStudy:** either change `run_replication` in `src` to apply the same policy (a
     public-behavior change; it needs a changelog entry and docstring update, and it helps users
     too), or have `run_cells` read `result.failures[*].error_type` and refuse the
     non-recordable names. The plan must pick one. Checkpointing inside `CoverageStudy` also
     needs a hook (see M11).
  3. **R:** record a failure only when the error was signalled from package code. Capture the
     frames with `withCallingHandlers(..., error = function(e) calls <<- sys.calls())` and
     test whether the signalling function's environment is a package namespace
     (`environmentName(topenv(environment(fn)))` not `R_GlobalEnv`). Any `stop()` in runner or
     adapter code is fatal unless the runner marks it recordable with a harness helper
     (`study_fitting_failure(msg)`, a classed condition). Decide explicitly, per runner, about
     `ltmle_few_cluster`'s warning-to-error promotion (`run_study.R:35`) and drtmle's
     propensity-bound stop: both are runner code, so under this rule they become fatal unless
     marked. Any runner edit is a gated hash change with its own ledger row.
  4. Always print every failure message and its call to the log as it happens.
  5. Infrastructure errors (checkpoint write, disk full) stay outside the `tryCatch` and stop
     the phase.

---

## Majors

### M1. The plan body contradicts four orchestrator decisions

- **Location:** (a).3 vs Q7; (b).2 and (b).5 vs Q8; (b).6 and §7 bullet 3 vs Q5; (d).1 vs Q6.
- **Evidence:** (a).3 says a killed worker is never retried and exits 3 for an operator resume;
  Q7 says retry once automatically. (b).2 keys `_meta.json` on file hashes only; Q8 adds a
  "declaration hash" and HEAD and a `--fresh` flag. (b).6 allows "listed with a reason"
  exemptions and §7 lets a runner "refuse resume (full rerun)"; Q5 says every replicate seeds
  itself, with no exemption. (d).1 re-raises five classes; Q6 lists ten.
- **Remediation:** issue plan rev 2 that folds every decision into the design sections, and
  defines "declaration hash" (recommended: sha256 of the canonical JSON of
  `StudyRecord` configuration + `failure_bound` + margins + seeds + n + replicates).

### M2. The unit of failure is not the (scenario, replicate) cell for most runners

- **Location:** (a).1, (a).4, (b).1, (c).3.
- **Evidence:** `study_stream` splits on `frame$replicate` only (`study_harness.R:164`), so one
  group is one replicate across **all** scenarios. Eighteen runners stream, including six
  shared root runners the plan does not list (`categorical_ltmle_runner.R`,
  `longitudinal_mtp_runner.R`, `point_survival_runner.R`, `point_survival_policies_runner.R`,
  `policy_point_mtp_runner.R`, `stochastic_categorical_ltmle_runner.R`). `point_survival_runner.R:122`
  fits each scenario inside one group. Non-stream runners `ltmle`, `ltmle_msm`, `ltmle_survival`,
  `ltmle_few_cluster`, `weighted_ltmle`, `tmle3_msm`, `tmle3_stratified_msm`, `tmle_cde`,
  `drtmle_stratified` also split by replicate only. Consequences: the checkpoint name
  `<scenario>__<replicate>.rds` is ill-defined; `study_label` names only the first scenario; a
  failure in one scenario loses every scenario of that replicate; the harness cannot know which
  (implementation, scenario, estimand) cells a lost group would have filled; "first 20 of a cell"
  is not a cell.
- **Remediation:** key everything on the runner's group key (the group index's key columns, as
  `study_collect(key=...)` already parameterizes). Name checkpoints by group key. On the Python
  side, expand one group failure to every (reference, scenario, estimand) the record declares for
  the scenarios the group covered. State that a failure in one scenario costs the other
  scenarios of that group, and apply the systematic prefix to the first 20 groups in key order.

### M3. The systematic stop and the automatic killed-worker retry cannot run where the plan puts them

- **Location:** (a).3-5; decisions Q2, Q7.
- **Evidence:** in 29 runners the `mclapply` call is in the runner and returns only when every
  group is done (`tmle3/run_tmle3.R:137` etc.), so "evaluated as results arrive" never happens
  before the run ends. `study_collect(results, expected, output, versions, key, na)` has no
  access to `groups` or `fit_one`, so it cannot retry. With `mc.preschedule = TRUE` (`study_stream`,
  drtmle, several tmle3 runners) one killed fork loses its whole prescheduled slice, so "retry
  once per killed key" cannot identify the key that was killed. The Python phase has the same
  problem (`map_parallel` returns at the end).
- **Remediation:** specify the mechanism without call-site changes. (i) `study_fitter` runs in
  the parent, so its closure can register `groups` and `fit_one` in a harness environment that
  `study_collect` reads to retry. (ii) The worker checks the checkpoint directory before a fit:
  if groups 0..19 of its stratum all hold failure records, it returns a `study_systematic`
  marker and the phase stops with the first message. (iii) Retry missing keys once with
  `mc.preschedule = FALSE` (one key per fork) and persist a per-key kill counter in the
  checkpoint directory, so a second kill names the key exactly. (iv) Python: run the 20-replicate
  prefix of every cell first, then the rest (result-neutral, since each replicate depends only on
  its seed).

### M4. One shared checkpoint directory collides between runners in the same scratch

- **Location:** (b).1-2.
- **Evidence:** four studies run a second container in the same `/work` through
  `reference_artifacts` (`canonical_cde_tmle.py:256`, `canonical_mar_arm_indexed_cvtmle.py:464`,
  `canonical_mar_attributable.py:755`, `canonical_mar_natural_course.py:318`, with
  `PROBE_RUNNER`). Their keys are the same `scenario`/`replicate`, so a probe would read the
  main runner's checkpoints as complete, or refuse them as stale.
- **Remediation:** namespace by runner and output: `/work/checkpoint/<runner-stem>__<output-stem>/`,
  each with its own `_meta.json`. Add a fast unit test with two runners in one scratch.

### M5. The stale-checkpoint key is incomplete, and the existing caches are unkeyed

- **Location:** (b).2, (b).5, (d).1; Q8; `regenerate.py:220-227`, `:262-271`.
- **Evidence:** `_python_phase` reuses `python-rows.csv.gz` when only the replicate count
  matches, and `_reference_rows` reuses `reference-results.csv` when only replicate ids and n
  match. Neither checks code. If caches become persistent and automatic (Q8), a run after a code
  fix silently reuses stale rows. HEAD alone does not cover a dirty tree in a non-declared run.
  The Python checkpoint key needs the `cleverly` source and the study modules (HEAD + clean tree,
  or a hash of `src/` and the study's `modules`). `samples.csv.gz` is written with
  `compression="gzip"` and no `mtime` (`regenerate.py:237`), so its sha256 changes on every
  rewrite with identical content (e.g. `--refresh-python`) and invalidates good R checkpoints.
  `truth.csv` is in the plan's list but not in the row. No lock prevents two runs on one cache.
- **Remediation:** one keyed `_meta.json` per phase covering: declaration hash, HEAD, tree-clean
  flag (refuse resume on a dirty tree, or hash the dirty files), the runner/harness/adapter/Dockerfile
  hashes, the image ID, the decompressed-content hash of samples and truth, n, replicates, the key
  list. Put the existing `python-rows`/`reference-results` reuse behind the same check. Add a
  lock file, temp-file cleanup at start, and read-back validation of each checkpoint on resume.

### M6. A persistent cache is planned only for declared runs, and a declared run cannot resume

- **Location:** (b).5; `declared_run.py:131-133`, `rm18_shared.run_log`.
- **Evidence:** most studies call `regenerate.main` directly, where the scratch is a
  `TemporaryDirectory` unless `--cache` is given (`regenerate.py:354-356`). A declared run
  refuses a non-empty `--output`, and `run_log` writes `run.log` into it at start, so a crashed
  declared run refuses its own resume. A declared run also refuses every flag except `--output`
  and `--jobs`, so it cannot take `--fresh`.
- **Remediation:** give every `regenerate.main` run a default persistent cache outside the
  repository keyed by slug + declaration hash + HEAD; let a declared run accept `--fresh` (and
  document it as rule-compatible); keep the cache outside `--output`; let a resumed declared run
  require a new empty `--output` and record "resumed from <cache>, reused N keys" in `run.log`.

### M7. Resume identity is proven for the harness, not for the 47 real runners

- **Location:** (b).6, (f) "resume bit-identity"; Q5.
- **Evidence:** the fixture shows that the harness seeds and checkpoints. It cannot show that a
  real runner has no other nondeterminism (nested parallel learners, `future`, unseeded
  `origami::make_folds` inside a task constructor). The parity docstring
  (`test_canonical_runner_parity.py:13-16`) says the runners outside the harness were kept out
  because their fits consume randomness. The plan does not say where R gets the per-replicate
  "declared seed" (Q5): the samples carry no seed column and the plan joins `sample_seed` only on
  the Python side.
- **Remediation:** (i) state the seed source (e.g. the harness derives it from the group key,
  as `run_ctmle.R:100` does, or Python writes a `sample_seed` column into the samples file,
  which is a samples change and then result-determining); (ii) add a determinism smoke per
  runner: two runs at 2-3 replicates with 1 vs 2 cores, compare sha256, record the result in the
  fixture manifest. A runner that fails it cannot claim resume identity and its study cannot be
  declared result-neutral for the harness-level seed.

### M8. The smoke evidence is not tied to the bytes it describes

- **Location:** (f) "complete-run byte identity", fixture manifest.
- **Evidence:** the plan commits smoke outputs "and a small manifest with sha256s", but no fast
  test asserts those hashes equal the current `study_harness.R`, fixture runner and image. A later
  harness edit would leave the RM39 evidence stale without failing anything. The old-versus-new
  witness is real only for the fixture's column types; the 45-manifest provenance judgement rests
  on it.
- **Remediation:** gate the fixture manifest like `reference_sha256` (fast tier asserts current
  sha256 of harness and fixture runner equals the recorded one). Add one real-runner witness per
  harness entry point at tiny counts (one `study_fitter`+`mclapply` runner such as `tmle3`, one
  `study_stream` runner such as `lmtp_regimes`): old harness blob `63defdd8...` vs new harness,
  identical `write.csv` bytes. Build the comparison so the old harness is mounted from the git
  blob, never edited on disk (mutation-backup memory).

### M9. Several existing tests that the change breaks are not in the plan

- **Location:** §3 "Tests"; (f).
- **Evidence:** `test_canonical_runner_parity.py` `test_a_missing_replication_stops_the_run`
  (:147-156) and `test_the_runner_checks_what_a_worker_returned` (:158-163) encode the old
  contract; B1's source-hash test; `RUNNERS = glob("*/run_*.R")` misses the six shared root
  runners and the zepid Python runner. `test_method_evidence.py:185-194` requires the manifest
  artifact set to equal the six names plus `extra_artifacts`, so a conditional `failures.csv`
  fails it. `TestPublishedVerdicts` and `test_published_summaries_are_recomputed...` recompute
  verdicts from `replicates.csv.gz` alone. `test_evidence_framework.py:391` uses
  `tolerated_drops=1`.
- **Remediation:** list each, with its new assertion (e.g. "a failure is recorded with its key
  and the count check still stops"; "the manifest hashes `failures.csv` iff it exists"; the
  recompute reads `failures.csv`). Widen the runner glob to every file that calls
  `study_collect`.

### M10. One PR is too large to review; split it

- **Location:** §5; row placement.
- **Evidence:** the change spans the R harness, four runner moves with Dockerfile changes,
  `regenerate.py`/`declared_run.py`, the evidence framework accounting with new statistics
  (B2), `src` (`CoverageStudy`, B3), about 100 Python study modules, docs and provenance rows.
  The user's request is the R phase.
- **Remediation:** two rows, two PRs. **RM39a** (user priority): (a), (b), (c), `regenerate.py`,
  fixture, provenance rows, docs. It makes R and summary failures non-fatal and resumable.
  **RM39b**: (d), the Python phase migration and `CoverageStudy` policy. RM39a alone already
  ends "a lost replicate loses the run" for the reference phase. If one PR is kept, commit in
  that order and review per commit.

### M11. `run_cells` cannot checkpoint through `CoverageStudy` as it stands

- **Location:** (d).3.
- **Evidence:** `CoverageStudy.run` maps all replicates internally (`simulation.py:786`) and
  exposes no per-replicate hook. Property checkpoints also need a cache path, but
  `generate_property_rows(n_jobs=...)` takes none.
- **Remediation:** either add an optional checkpoint hook to `CoverageStudy` (public API, docs),
  or have `run_cells` call `run_replication` through `fit_replicates`. Plumb the cache directory
  explicitly (argument or a context object), not through an environment variable read deep in
  study code.

### M12. Where the bound and the accounting are recorded is underspecified

- **Location:** (c).1-3; Q3, Q4.
- **Evidence:** the plan does not say how the manifest records `failure_bound`. Folding the
  accounting gate into `passed` while `performance-tests.csv`/`properties.csv` keep
  survivors-only interval columns publishes rows whose intervals pass while `passed` is false,
  with no column saying why. Property failure messages are dropped (`run_cells` keeps only
  `n_failed`), so a red property cell has no diagnosable record. Hand-rolled property families do
  not use `PropertyCell`, so their bound has no declared home.
- **Remediation:** record `failure_bound` in the manifest `configuration` only when non-empty,
  and test "equal when declared, absent otherwise" (the `accepted_reference_failure` pattern), so
  no committed manifest moves. Publish the imputed endpoints and the gate reason in
  `failure-accounting.csv`, keyed to the same rows. Add `property-failures.csv` (only when
  non-empty). Give hand-rolled families a module-level bound declaration.

---

## Minors

- **m1. §1.1 runner inventory is incomplete.** The six shared root runners (M2 list) are
  missing from the `study_stream` row, and `probe_scale_workaround.R` runners also use
  `study_collect`. Fix the table; the harness edit covers them, but key ordering and the
  systematic prefix depend on them.
- **m2. `python-rows.csv.gz` is not byte-stable.** It is written with gzip default `mtime`, so
  (d).2's "byte-identical vs main" must compare decompressed content or the final
  `replicates.csv.gz` (written with `mtime: 0`).
- **m3. Bound 0 makes one comparator failure a permanent red.** Q3 forbids raising a bound after
  a run. Say this in `method-benchmarking.md`, and recommend that a new study with a comparator
  declares 0.01 before its first run. Existing studies stay at 0, which applies to X15/X17
  regenerations.
- **m4. Non-finite is not the only invalid row.** Apply the "convert to a failure record" rule
  to `std_error <= 0` and inverted intervals too, which `validate_replicates` also refuses
  (`schema.py:143-146`); otherwise those still refuse the whole summary.
- **m5. Forbid fallbacks.** State that a runner must not replace a failed fit with a fallback
  estimate (initial fit, another learner). It must record the failure. Otherwise the cheapest
  way to stay under a bound is an unrecorded estimator swap.
- **m6. Checkpoint I/O on Docker Desktop.** Thousands of small files on a Windows bind mount are
  slow and atomic `rename` is not guaranteed there (§7 already notes it). Measure the overhead in
  the smoke at the largest replicate count. Consider a named Docker volume for checkpoints; it is
  a Linux filesystem, which also fixes rename atomicity. Disk size is not a concern.
- **m7. Witness test power.** Label the Mann-Whitney/Fisher informative-failure witness as
  descriptive in the artifact and the docs. With k <= 5% of R it has almost no power. Not gating
  on it is correct, provided B2's rules hold.
- **m8. Paired cells and the bound.** Complete pairs lose up to the union of both sides'
  failures, so the paired sample can lose up to twice the per-implementation bound. Report the
  union in `dropped_replications` (already a column) and state it in the docs. Complete-case
  pairing estimates E[diff | both succeed], so under informative failure it is biased in an
  unknown direction. B2 rules 2 and 4 bound that bias, but the complete-case pass on its own
  does not.
- **m9. `--skip-reference` with failures.** `_reference_rows` (`regenerate.py:252-261`) reads
  committed reference rows only. With failures it must also carry the committed reference
  failure records, or the count reconciliation refuses.
- **m10. Q9 interaction.** The single ledger row for `study_harness.R` (recorded hash
  `63defdd8...`, 45 manifests, verified) covers X15/X17 runs made on the old harness. If X15 or
  X17 edits `study_harness.R`, the hashes conflict; check before merging RM39. The X8
  stacked-branch trap applies: those branches must merge `origin/main` after RM39 lands.
- **m11. Fixture separation.** The complete-run old/new identity fixture must not draw random
  numbers (the old harness does not seed), and the Q5 RNG fixture is a separate run. State both.
- **m12. Row text (merged in PR #272) disagrees with the decisions.** The row says "the summary
  reports the failure count and rate" (Q4 puts them in separate files); "a killed worker writes no
  record ... a resume fits it again" (Q7 retries once automatically, then stops); the stale
  checkpoint hashes omit the declaration hash, HEAD and `truth.csv` (Q8); part (d) names only
  `CapabilityError` (Q6 lists ten classes); part (e) says "Do not regenerate a study" (B1). Part
  (c) "a paired statistic reads only the replicates where both succeeded" needs B2 rule 4.
  Placement is right: priority 0.1 ahead of every beta row matches the user's "top priority".
  Tier b is defensible after the queue intro now admits harness defects, although tier b is
  defined by user harm. STE: `python -m tests.prose --path docs/roadmap.md` reports no finding
  on the RM39 lines (37-104). Terms vary between "replicate", "replication" and "draw", and
  "summary" means both the step and `summary.csv`. Use one word for each when the RM39 PR edits
  the row.

---

## Answers to the review questions, briefly

1. **Scientific integrity.** No imputation can make a verdict easier than the survivors-only
   verdict, because the complete case must also pass. The imputations do not bound informative
   failures for two-sided bands, disjunctive controls, SD-scaled margins, or reference failures
   in non-inferiority legs (B2). Paired complete-case analysis is conditional on both
   succeeding (m8). Not gating on the correlation witness is acceptable once B2 holds (m7).
2. **Resume.** Byte identity is achievable: RDS and pickle round-trip doubles exactly, and the
   assembly order can be fixed. It is tested only on a fixture (M7, M8). The key misses the
   declaration hash, HEAD/clean tree, a stable samples hash and per-runner namespacing (M4, M5).
   Atomic temp-then-rename is planned. It needs PID-unique temp names, start-up cleanup, a lock
   and read-back validation (M5, m6).
3. **Exception policy.** R has no plan for telling a bug from a fitting failure, about 200 runner
   guards would become counted failures, and `CoverageStudy` catches everything (B3).
4. **Provenance.** One harness ledger row is right (one recorded hash, 45 manifests). Dockerfile
   moves are result-neutral in principle (`method-benchmarking.md` names the case). Moving the
   three runners onto the harness hits an ungated-by-ledger test, so "no re-run" fails (B1).
   Existing artifacts stay byte-identical if `failures.csv` is conditional and `failure_bound` is
   recorded only when declared (M9, M12). The old/new identity test is real for the fixture
   only (M8).
5. **Completeness.** Missing: the shared root runners (m1), probe runners (M4), parity and
   manifest tests (M9), CoverageStudy (B3, M11), the reconciliation with the decisions (M1).
   The `method-benchmarking.md` rewrite is named but not specified. It must replace :30-31 and
   the reporting sentence at :229-237, add the bound rule, the fallback ban (m5), the bound-0
   consequence (m3) and the range assumption (B2.7).
6. **Scope.** Split into two PRs (M10). Checkpoint I/O cost is small relative to fit time, but
   measure it on the bind mount (m6).
7. **Row.** Placement and tier are acceptable. The acceptance text needs the corrections in
   m12, and STE shows no ledger findings.

## Verdict

**Revise before implementation.** The design direction is right: per-replicate isolation,
checkpointed resume, a bound declared before the run, conservative accounting, and separate
conditional artifacts. Three blockers stand. B1 makes the "no re-run" claim false as
planned. B2 makes the "no gain from a failure" claim false for named gated statistics. B3 leaves
the Q6 invariant without a mechanism. Issue plan rev 2 that resolves B1-B3, folds in the
decisions (M1), and fixes the failure unit, the mechanisms and the keys (M2-M6). Then a
short re-review of rev 2 is enough. Splitting into RM39a (R phase, accounting) and RM39b
(Python phase) is recommended.
