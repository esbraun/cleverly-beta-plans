# RM39a2 plan: record a comparator failure and account for it (rev 1)

Row: `docs/roadmap.md#rm39-keep-a-study-run-alive-through-a-failed-replicate`, part a2. The
parent plan is `RM39-plan.md` (rev 3.2), section 4, and the orchestrator decisions at its end.
This file makes section 4 an implementation plan against `origin/main` at `f1840adc` (RM39a1
merged as #277). Where this file and `RM39-plan.md` section 4 disagree, this file holds, and
section 12 lists every difference with its reason. Binding decisions are not re-opened: B2, B4,
M1-M3, M7, Q1-Q4, Q-a, Q-f and Q-i.

Branch: the cloud session's branch `claude/project-thread-39zuwu` on `esbraun/cleverly-tmle`
(in place of `agent/beta-rm39a2`; the session may push only that branch). One PR.

## 0. What a2 delivers, in one paragraph

An error that a comparator package raises inside the declared comparator-fit stage costs one
group, not the run. The harness writes a failure record in place of the group's checkpoint and
keeps going. The driver publishes the records as `failures.csv`. The summary step reads the
surviving rows, applies the declared bound and the worst-case rules to each cell that lost a
replicate, publishes `failure-accounting.csv`, and turns a cell red when its failures are not
accounted for. With no failure, every artifact is byte-identical to today and no new file is
written. In a2 only the reference (R) phase can fail. The Python phase, the property studies and
the zEpid runner keep every error fatal until RM39b.

## 1. What ships today (verified at `f1840adc`)

| where | behavior |
| --- | --- |
| `tests/canonical/study_harness.R:296-339` `study_fit_group` | forks, writes `<id>.started`, seeds, calls `fit_one`; on any error writes `_fatal` and re-raises; on success saves `<id>.rds` with `id, pid, scenarios, replicates, result` |
| `:474-534` `study_retry` | pass loop; `study_check_fatal` first; kill accounting; exit 3 on a second kill or no progress |
| `:536-539` `study_assemble` | `readRDS(...)$result` for every id, in id order |
| `:613-679` `study_stream` | per-chunk `study_retry`; ids `r%09d` |
| `:681-725` `study_collect` | retries registered groups, assembles, refuses malformed and `study_error` values, counts keys against `expected`, one `write.csv` |
| shared block `:38-540` | byte-identical in `ctmle3_oat/run_ctmle3_oat.R`, `ctmle_selector/run_ctmle.R`, `drtmle/run_drtmle.R`; `tests/unit/test_harness_drift.py` compares 18 named functions and the block |
| in-place runner tails | each assembles, refuses a non-data-frame result, counts `scenario x replicate` keys, writes once (for example `drtmle/run_drtmle.R:536-552`) |
| runner re-signal wrappers | a local `stage <- function(label, expression) tryCatch(..., error = stop(sprintf("%s: %s", ...), call. = FALSE))` in the tmle3 family (for example `tmle3/run_tmle3.R:80-87`) and the two ctmle in-place runners |
| `tests/canonical/regenerate.py:847-890` `_reference_rows` | reads `reference-results.csv` from scratch, or committed rows under `--skip-reference` |
| `:975-1137` `_regenerate` | concat rows, `validate_replicates`, `summarize`, `independent_performance_tests`, `equivalence`, extra-artifact hooks, manifest, failure families gated or reported |
| `tests/studies/evidence/schema.py:131-206` `validate_replicates` | refuses any cell whose count differs from `record.replicates`, and any non-finite or non-positive value |
| `tests/studies/evidence/pairing.py:44-71` `paired_wide` | refuses more than `tolerated_drops` (default 0) incomplete replicates; only `test_evidence_framework.py:391` passes a non-zero value |
| `tests/studies/evidence/performance.py:180-261` | one `_cell` per implementation-scenario-estimand: bias, coverage, SE-ratio band, `passed` |
| `tests/studies/evidence/comparison.py:303-408` `equivalence` | per scenario-estimand: similarity (Student interval of the paired difference, pooled-SD margin), RMSE ratio, coverage difference and calibration excess (one paired bootstrap), `comparison_verdict` |
| `tests/studies/evidence/red_cells.py:597-668` `red_rows` | truth rows read `passed`; paired rows recompute the verdict from endpoints and refuse a disagreement; property rows |
| study hooks | `scientific_failures`, `extra_artifacts`, `reference_artifacts` in ten study modules (`canonical_drtmle`, `canonical_multi_arm_drtmle`, `canonical_composite_drtmle`, `canonical_cde_tmle`, `canonical_mar_*` x3, `canonical_weighted_ltmle_crossfit`, `learned_rule_cvtmle*` x2) |
| committed artifacts | no study has a failed or missing replicate |
| `tests/unit/test_harness_fixture.py` | gates `fixture-manifest.json` against the sha256 of the harness, the fixture runners, `smoke.py` and the tmle3 Dockerfile. Any harness edit turns it red until the smoke runs again (local thread) |

## 2. The R side

### 2.1 `study_stage` and the two condition classes (B4, Q-a, Q-i)

Shared block additions, copied byte for byte into the three in-place runners:

```r
study_stage <- function(label, expr) {
  tryCatch(
    expr,
    error = function(condition) {
      if (inherits(condition, c("study_fatal_error", "study_fitting_failure"))) stop(condition)
      stop(structure(
        class = c("study_fitting_failure", "error", "condition"),
        list(
          message = conditionMessage(condition), call = conditionCall(condition),
          stage = label, original = paste(class(condition), collapse = "/")
        )
      ))
    }
  )
}

study_fatal_error <- function(message) {
  stop(structure(class = c("study_fatal_error", "error", "condition"),
                 list(message = message, call = sys.call(-1))))
}
```

- An exiting handler, not `withCallingHandlers` as RM39-plan 4.1 wrote. An exiting handler sees
  only an error that escapes `expr`, so a package's own `try()` around a learner keeps working,
  and an error re-signalled by `future::value()` or by a package's internal `mclapply` escapes
  and is recorded. A calling handler would fire on an error that an inner `try()` then handles.
- `study_fatal_error` is the non-recordable class. `ltmle_few_cluster`'s warning promotion
  (`run_study.R:50-51`) and `ltmle_regimen_adapter.R`'s (`:88`) call it, so a promoted warning raised inside the stage stays fatal
  (Q-a). Any runner check that a2 moves inside a stage uses it too.
- Nested stages: an inner `study_fitting_failure` passes through unchanged, so the innermost label
  is the one recorded.
- `expr` is lazy: `study_stage("ATE", tmle3(...))` evaluates the call inside the handler. No
  `force()` wrapper is needed, and the value is returned unchanged, so a successful fit is
  byte-identical (section 7 witnesses it per runner).

### 2.2 Failure records in `study_fit_group`

`study_fit_group` keeps its fork, marker and seed logic. Its `tryCatch` gains a
`study_fitting_failure` branch before the `error` branch:

| outcome | checkpoint `<id>.rds` | `_fatal` |
| --- | --- | --- |
| success, valid rows | `list(id, pid, scenarios, replicates, result)` as today | no |
| success, an invalid row (2.4) | `list(id, pid, scenarios, replicates, failure = <record>)` with class `invalid_result` | no |
| `study_fitting_failure` | `list(id, pid, scenarios, replicates, failure = <record>)` with class `fitting_failure` | no |
| any other error | none | yes, as today |

The record (M7, RM39-plan 4.3) is a one-row `data.frame` built with `stringsAsFactors = FALSE`
(m7): `group_id, scenarios, replicates, attempt, class, stage, call, message, seed`. `scenarios`
and `replicates` are `;`-joined. `attempt` is one plus the group's `.kills` count. `seed` is the
seed `study_seed_for` returned, or `NA`. `message` has line feeds replaced by spaces. A failure
checkpoint counts as done in `study_retry`, so the loop never refits it.

`study_assemble(dir, ids)` keeps its signature and returns the successful results only. A new
shared `study_failures(dir, ids)` returns the records as one `data.frame`, or `NULL`.

### 2.3 Systematic stop (Q2, M7)

A new shared `study_systematic(dir, prefixes)`. `prefixes` is a list of id vectors, each the
first 20 ids of one scenario when every group holds one scenario, else one vector of the first
20 ids overall. When every id of one prefix has a failure checkpoint, it writes `_fatal` with
the line `systematic: the first 20 groups of <scenario or "the run"> failed; first: <message of
the lowest id>`, and the next `study_check_fatal` stops the run (exit 1, as any fatal error).

- Called by the worker after it writes a failure record, and once by `study_startup` on a
  resume. A prefix shorter than 20 ids never triggers; the bound covers that run.
- `study_fitter` computes the prefixes from `groups`. `study_stream` computes them from the ids
  seen so far: a replicate group spans scenarios, so its prefix is the first 20 replicate ids.
  The three in-place runners compute them from their own `groups`.
- `_fatal` lines carry the class, so the driver message names `systematic`.

### 2.4 Invalid rows (m3)

A shared `study_invalid(result)` returns the first violated rule, or `NULL`, for a data-frame
result: a non-finite `estimate`, `inference_estimate` or `std_error`; `std_error <= 0`; or
`ci_lower > ci_upper`. Only columns present are read (a hook-only column never is). The record
class is `invalid_result`, the stage is `"row check"`, and the message names the rule and the
first offending estimand. These are the rules `validate_replicates` refuses today, so a row that
would stop the Python step after the R phase is now a recorded failure. The systematic stop
catches a constant transcription bug.

### 2.5 `study_collect` and the in-place tails

- `study_collect` assembles successes and failures. It refuses malformed values as today. The
  key count becomes `observed + failed_keys == expected`, where `failed_keys` counts the
  distinct values of `key` over the records' expansion (a record holding scenarios `{a, b}` and
  replicate 3 adds two keys when `key = c("scenario", "replicate")`, one when `key =
  "replicate"`). Overlap between success keys and failed keys refuses.
- It deletes `sub("\\.csv$", ".failures.csv", output)` first, then writes it with `write.csv`
  only when a record exists. With no failure, the output directory gets no new file.
- When every group failed, it stops with `every group failed; first: <message>` (exit 1). A run
  of fewer than 20 groups can reach this.
- A new shared `study_finish(dir, ids, output, key_columns, expected)` performs the same steps
  for the three in-place runners, so their tails shrink to one call plus their version lines.
  It is in the shared block and joins the drift test.

### 2.6 Runner and adapter edits (Q-f, Q-i)

Each comparator-fit call, and only that call, moves inside `study_stage`. The local re-signal
`stage` helpers are deleted (`study_stage` replaces them). Contract assertions stay outside the
stage and stay fatal: `drtmle`'s propensity-bound and non-finite-score stops, every truth or join
assertion, `tmle_mar_attributable`'s checks, and `ltmle_few_cluster`'s SE identity checks.
Section 5 lists every file with its comparator calls and the label each stage takes.

The point-adapter pair (`tmle_point_adapter.R`, `tmle_continuous_point_adapter.R`) takes the
stage with identical text, so `TestTheTwoPointAdaptersStayOneTranscription` passes unchanged.

Probe runners (`probe_*.R`), smoke scripts, `ltmle/generate_reference.R` and
`ctmle_logistic_plugin/calc_varic_witness.R` take no stage, so every probe error stays fatal (M3).

## 3. The driver (`tests/canonical/regenerate.py`)

- `_run_resumable` and `Reference.run` delete `<output stem>.failures.csv` before the container
  starts. `_reference_rows` returns a `ReferenceResult(rows, failures)`. `failures` is `None`
  when the file is absent.
- The reference cache (`reference-results.csv` with its `.key` stamp) carries
  `reference-results.failures.csv` beside it; the stamp covers both, because one run writes both.
- `--skip-reference` reads the committed `failures.csv` (filtered to `replicate <
  --replicates`) beside the committed rows.
- `_regenerate` hands the failures to `validate_replicates`, to the accounting step (4.4) and to
  the gate. It writes `failures.csv` and `failure-accounting.csv` only when a failure exists,
  and the manifest hashes them only then. `ARTIFACT_NAMES` is unchanged.
- The run prints each distinct failure message with its count (m2: the PR body of every
  publishing run with failures diagnoses each one).
- A Python-interpreter reference (zEpid) writes no failures file; nothing changes for it.
- `declared_run.py`: no change. `--allow-failures` keeps its meaning (publish a gated study's red
  verdicts); it does not tolerate an unrecorded missing replicate.

## 4. The summary step

### 4.1 Declaration (Q3)

`StudyRecord.failure_bound: Mapping[str, float] = field(default_factory=dict)`. `__post_init__`
refuses a key that is not one of `implementations` and a value outside `[0, 0.05]`. An absent key
is 0. `write_manifest` writes `configuration.failure_bound` only when the mapping is non-empty.
No registered study declares a bound in a2, so no manifest moves. `declaration_hash` changes for
every record, which re-keys every cached scratch directory; that is a cache key, not
compatibility code (CLAUDE.md).

### 4.2 Expansion and reconciliation (`tests/studies/evidence/failures.py`, new)

- `FAILURE_COLUMNS` (the record fields plus `implementation`).
- `expand(failures, record)`: one row per (implementation, scenario, estimand, replicate) that a
  record covers, using the estimands `record.scenarios` declares for each scenario in the record.
- `validate_replicates(rows, *, record, failures=None)` (schema.py) gains the reconciliation:
  per cell, `successes + expanded failures == record.replicates`; success and failure replicate
  ids are disjoint and cover `0..R-1`; a short cell without failures refuses as today; a failure
  of `record.implementation` refuses with "Python-phase failures arrive with RM39b". Every other
  check runs on the surviving rows unchanged.

### 4.3 Complete cases

- `summarize` and `independent_performance_tests` run unchanged on the surviving rows. A cell
  with failures publishes `replicates = R - k`.
- `paired_wide` loses `tolerated_drops`: it aligns on complete pairs and reports `dropped`.
  Reconciliation (4.2) is now the guard that a missing row was recorded. `equivalence` publishes
  the union drop in the existing `dropped_replications` column. `test_evidence_framework.py:391`
  is replaced by a test that a drop is reported and that a non-finite value cannot reach the
  pairing (it is refused by `validate_replicates`).

### 4.4 Accounting and the worst-case legs (B2, M1, m13, m14)

`failures.account(rows, failures, record, performance, paired, n_jobs)` returns the accounting
table and the verdict corrections. It touches only cells with `k > 0` failures. For each such
cell the gate is red when `k > floor(bound * R)` (reason `bound exceeded`) or when the
complete-case verdict passes and any worst-case candidate of any leg fails (reason
`worst case fails`). Otherwise `within bound`. The correction sets `passed = False` on the cell's
row in `performance-tests.csv` or `equivalence.csv`; for a paired row it also sets
`comparison_conclusion = "unaccounted"` when the complete-case conclusion passed. No column is
added to either table (Q4).

The order is: performance, then the performance correction, then `equivalence` (so its
`reference_valid` and `subject_valid` read corrected verdicts), then the paired correction.

The legs in a2 are those a reference failure can reach:

| table / leg | candidates for the k failed values | cost |
| --- | --- | --- |
| reference truth row, bias (`standardized_bias_verdict`) | errors: j at the survivor minimum and k - j at the survivor maximum, j = 0..k; the margin's SD held at its complete-case value (`scale=`) | k + 1 Student intervals |
| reference truth row, coverage | j of k covered, j = 0..k | k + 1 Clopper-Pearson intervals |
| reference truth row, SE-ratio band | upper edge: failed SEs at the survivor maximum, inference estimates at the survivor mean; lower edge: failed SEs at the survivor minimum, inference estimates at each vertex split j = 0..k | k + 2 bootstraps |
| paired row, similarity | paired differences: vertex splits between the surviving differences' minimum and maximum; the pooled-SD margin held at its complete-case value | k + 1 Student intervals |
| paired row, RMSE ratio and coverage difference | the reference's best case: estimate = truth, covered = 1. The two legs read disjoint columns, so one bootstrap serves both | 1 bootstrap |
| paired row, calibration excess (M1) | the reference's failed SEs at each vertex split between its survivor min and max, its inference estimates at its survivor mean (k + 1 candidates), plus the root candidate: one common failed SE that makes the reference's full-sample SE ratio 1, clipped to the survivor range | k + 2 bootstraps |
| study hooks (M3) | see 4.5 | none |

- The worst case of a leg is its least favourable candidate. The accounting row records, per
  leg, the complete-case value, the worst-case value and the imputation that produced it (for
  example `j=3 at max`).
- Every bootstrap uses the cell's own `stream_seed` with a `"failure-accounting"` label and the
  candidate index, so a recompute is deterministic. Candidates run sequentially inside a cell
  with the batched bootstrap; cells run in parallel through `map_parallel`.
- Cost (m10): at R = 2,000 and bound 0.01, k <= 20, so a cell costs at most 22 + 22 + 1
  bootstraps of 10,000 resamples. The PR body of a publishing run with failures states the
  measured cost.
- The vertex rule is exact for a statistic monotone or convex in the imputed values (the
  Student endpoints, a rate, the RMSE ratio, a mean SE). For the bootstrap SE-ratio and
  calibration endpoints it is the enumeration the docs state, not a proof of the worst case.
  Range-bounded imputation assumes a failed value lies inside the surviving range; the bound
  limits that blind spot (the docs say so).
- The informative-failure witness (descriptive, never the gate): for each paired cell with
  failures, the subject's mean error on the replicates where the reference failed and on the
  replicates where both succeeded.
- RM39-plan 4.5 rows that a reference failure cannot reach in a2 (standardized-bias property
  cells, efficiency ratios, spread slopes, simultaneous coverage, the negative-control
  `discriminated` union, and the families with no rule) move to RM39b, whose Python phase is the
  first that can fail inside them. Mutation controls (2) and (7) move with them.

### 4.5 Study hooks (M3)

A study with `scientific_failures`, `extra_artifacts` or `reference_artifacts` and at least one
failure gets one accounting row per hook family with gate `failures not accountable` (red),
unless the study module defines `account_failures(failures, extra_frames) -> pandas.DataFrame`.
That function counts each failed group's missing rows as failing its audit and returns one row
per audit with its own threshold applied. No study defines it in a2; the docs name the hook. The
hooks still run on the surviving rows. A hook that raises on short input stops the run, which is
today's behavior for that study.

### 4.6 Artifacts and the gate

- `failures.csv`: the records, sorted by implementation and group id, with the columns of 4.2.
- `failure-accounting.csv`: one row per (table, cell, leg) with `table` (`performance`,
  `equivalence`, `hook`), `implementation`, `scenario`, `estimand` (or the hook family in
  `leg`), `requested`, `failed`, `rate`, `bound`, `allowed`, `dropped_replications`, `leg`,
  `complete_case`, `worst_case`, `imputation`, `leg_passed`, `gate_passed`, `reason`,
  `witness_failed_error`, `witness_succeeded_error`.
- `_regenerate` adds the family `failure accounting` (the rows with `gate_passed == False`) to the
  failures it gates under `gated` and prints under `reporting` (Q1: red, never refused).

### 4.7 The ledger and the renderers (M2)

- `red_cells.frames` reads `failure-accounting.csv` when it exists. `red_rows` ANDs the
  accounting gate into the recomputed paired verdict and checks the committed `passed` and
  `comparison_conclusion` against it, so a committed `unaccounted` row recomputes and raises no
  `ValueError`. An accounting-red truth row is red by its committed `passed`, and its `fails by`
  reads `failure accounting: <reason>`.
- `_truth_measured` and `_paired_measured` append `, failures k of R (<reason>)` when the cell
  has an accounting row. `claims.py` publishes `failures:<table>/<cell>` thresholds for such
  cells, and `document.py` renders `unaccounted` like the other conclusions.
- A fast test runs a synthetic accounting-red study through `red_cells.red_rows` and
  `red_cells.findings` and requires an owner row, as for any red cell.

## 5. Per-runner edits and classification (4.9)

Filled from the inventory of `f1840adc` (section 13). Every comparator runner records failures
(Q-i). The PR body carries this table with one more column: the probe result (section 7.3).

Labels are the stage names the record carries. "calls" are the comparator calls that move
inside `study_stage`; every other line of the fit path stays outside. Line numbers are at
`f1840adc` (full inventory: `RM39a2-inventory.md`).

| file | kind | stage(s): calls | stays outside, fatal | expected |
| --- | --- | --- | --- | --- |
| `lmtp_crossfit_adapter.R` | adapter | `"lmtp density ratios"`: `cf_density_ratios` (:164); `"lmtp tmle"`: `cf_tmle` (:172); `"lmtp estimate"`: `predict` and `theta_dr` (:221, :230) | `check_supplied_density_ratios` (:169), fold, cluster, history and plug-in checks | yes, for every runner that sources it |
| `lmtp_policy_adapter.R` | adapter | `"lmtp tmle"`: `cf_tmle` (:138); `"lmtp estimate"`: `predict`, `theta_dr` (:152, :154) | ratio screens, copy checks, bound check (:144) | yes |
| `lmtp_held_survival_adapter.R` | adapter | `"lmtp tmle"`: `cf_tmle` (:88); `"lmtp estimate"`: (:97, :100) | ratio and coverage checks | yes |
| `lmtp_competing_adapter.R` | adapter | `"lmtp density ratios"` (:214); `"lmtp tmle"` (:224); `"lmtp estimate"` (:256, :265). The source-time SuperLearner check (:115) stays outside (it runs before any group) | every check | yes |
| `lmtp_point_adapter.R` | adapter | `"lmtp density ratios"` (:47); `"lmtp tmle"` (:61); `"lmtp estimate"` (:65, :69) | checks :52-58, :67 | yes |
| `lmtp_mtp_adapter.R`, `lmtp_weighted_glm_adapter.R` | adapter | none: the first calls the policy adapter, the second is a learner that lmtp calls inside its stage | | via the adapters above |
| `ltmle_regimen_adapter.R` | adapter | `"ltmle"`: `do.call(ltmle, ...)` and `summary` (:83, :116). The warning promotion (:88) raises `study_fatal_error` | g-bound check (:95) | yes; promoted warnings fatal |
| `tmle_point_adapter.R`, `tmle_continuous_point_adapter.R`, `multi_arm_helpers.R` | adapter | none: transcription only, no comparator call (inventory A9-A11) | every check | not applicable |
| `drtmle/run_drtmle.R` (in place) | runner | `"drtmle"`: `drtmle::drtmle` (:537) | score and propensity-bound stops (:564, :566), truth (:533), folds patch | yes |
| `ctmle3_oat/run_ctmle3_oat.R` (in place) | runner | `"tmle3 oat"`: `tmle3(...)` (:540), replacing the `fit_group` re-signal (:588-594) | truth, two-means check | yes |
| `ctmle_selector/run_ctmle.R` (in place) | runner | `"ctmleDiscrete"` (:552), replacing the re-signal (:605-611); the initial `glm` (:543) too | truth, fold checks | yes |
| `tmle3/run_tmle3.R`, `tmle3_cvtmle`, `tmle3_msm`, `tmle3_stratified`, `tmle3_stratified_msm` | runner | the local `stage(` calls become `study_stage(` with the same labels; `tmle3_msm` and `tmle3_stratified_msm` also wrap the two unwrapped `tmle3_Update$new`/`Targeted_Likelihood$new` lines | alignment and fold `stopifnot`s, truth | yes |
| `multi_arm_tmle3`, `multi_arm_ctmle3_oat` | runner | `"tmle3"` (:68; :30) | truth | yes |
| `drtmle_composite`, `drtmle_mar`, `drtmle_mar_multi_arm`, `drtmle_stratified`, `known_mechanism_drtmle`, `multi_arm_drtmle` | runner | `"drtmle"` at the one `drtmle::drtmle` call each | truth, score, tolg and `stopifnot` checks | yes |
| `known_mechanism`, `tmle_cde`, `tmle_learned_weighted`, `tmle_mar`, `tmle_mar_natural_course_cvtmle`, `tmle_weighted` | runner | `"tmle"` at the `tmle::tmle` call | every payload, bound and truth check | yes |
| `tmle_mar_arm_indexed_cvtmle`, `tmle_mar_attributable`, `tmle_mar_natural_course` | runner | `"tmle"` at `tmle::tmle`; `"tmle init"` at `tmle:::.initStage1` | `check_payload`, `assert_*`, scale checks | yes |
| `known_node_mechanisms`, `ltmle_few_cluster` | runner | `"ltmle"` at `ltmle(` and `summary`; `ltmle_few_cluster`'s promotion (:51) raises `study_fatal_error` (Q-a) | g bound, IC and SE identities, truth | yes; promoted warnings fatal |
| `ltmle`, `ltmle_msm`, `ltmle_survival`, `weighted_ltmle` | runner | none in file: through `ltmle_regimen_adapter.R` | | yes, via the adapter |
| `lmtp_*` study runners, `categorical_ltmle_runner.R`, `longitudinal_mtp_runner.R`, `policy_point_mtp_runner.R`, `point_survival_policies_runner.R`, `stochastic_categorical_ltmle_runner.R` | runner | none in file, except `lmtp_clustered_ltmle`, `lmtp_clustered_tmle` and `weighted_lmtp_ltmle`, whose `ife::ife` arithmetic takes `"ife"` | fold, id, SE-identity and truth checks | yes, via the lmtp adapters |
| `npcausal_incremental`, `npcausal_stratified_incremental` | runner | `"ipsi"` at `ipsi(` | SE cross-check, truth | yes |
| `point_survival_runner.R` | runner | `"survtmle"` at the two `do.call(survtmle, ...)` calls | estimation-row and truth checks | yes |

No comparator runner is left without a stage (Q-i). The adapter edits change the recorded hash
of every study that lists the adapter in `extra_files`, without editing those runners.

## 6. Provenance (4.10)

- `study_harness.R`: its existing row (`63defdd8...` recorded, `8726ba2c...` current) gets the new
  `current` and an extended judgement. Studies regenerated since a1 that record `8726ba2c...`
  get their own row. Recount every recorded hash before editing.
- The three in-place runners: their a1 rows get the new `current` and an extended judgement.
- Every other edited runner and adapter: one row per distinct recorded hash, result-neutral,
  each citing its witness row in `tests/canonical/harness_fixture/determinism.csv` (step `a2`).
- The judgement text for the stage edit: "result-neutral: the comparator call now runs inside
  `study_stage`, an exiting error handler that returns the call's value unchanged. A
  successful fit writes the same row. Witness: ...". A runner whose re-signal wrapper changes
  also says the message of a fatal error moved, and that no committed run raised one.

## 7. Work for the local thread (Docker; through the Study queue)

### 7.1 The fixture smoke (gates `test_harness_fixture.py`)

New fixture cases, in `fixture_runner.R` and `smoke.py`, run in the tmle3 image:

| case | asserts |
| --- | --- |
| `stage_recorded` | an error inside `study_stage` on group 5 writes a record (id, scenarios, replicates, attempt 1, class `fitting_failure`, stage, message, seed); the run exits 0; the table lacks group 5; `failures.csv` has one row |
| `stage_future` | a `future::value()` re-signal inside the stage is recorded (the tmle3 image carries `future` through `sl3`; the smoke checks it is installed) |
| `stage_outside_resignal` | a `tryCatch` re-signal outside the stage is fatal |
| `stage_runner_stop` | a runner `stop()` outside the stage is fatal |
| `stage_argument_error` | a package argument error inside the stage (`stats::glm(family = "nonsense")`) is recorded (m2's documented limit) |
| `stage_fatal_class` | `study_fatal_error` inside the stage is fatal (Q-a) |
| `systematic` | 20 failing groups of one scenario stop the run with `systematic` and the first message |
| `invalid_rows` | each rule of 2.4 gives an `invalid_result` record |
| `resume_with_failure` | a resume reuses a failure checkpoint and never refits it |
| `no_failure_bytes` | with no failure, the a2 harness writes the bytes of the a1 harness (`git show f1840adc:tests/canonical/study_harness.R`) and no failures file |

### 7.2 The witness of each edited runner

`determinism.py` gains a `stage` step: for each edited runner, run its code and harness at the
base commit and at the PR head on 3 replicates of its own inputs, one container at a time;
identical bytes, or stop and report. The base is a `--base` argument (default `f1840adc`). Rows go
to `determinism.csv` with step `a2`. The in-place runners are included.

### 7.3 The family probe (4.9)

`determinism.py` gains a `stage-probe` step. It mounts an R profile that traces one function
deep inside the comparator's fit (default `stats::glm.fit`; a runner may name another in a
probe table) so it raises for one chosen group only; the harness exposes the group id to the
child as `CLEVERLY_GROUP_ID` (one `Sys.setenv` in the forked child). Per runner it records:
recorded (yes/no), the record's class and stage, and that a runner `stop()` outside the stage
(the truth-join refusal, triggered by a cut truth file) stays fatal. Rows go to
`determinism.csv` with step `a2-probe`.

## 8. Docs

- `method-benchmarking.md`: replace the "Fail the run on a dropped or unsuccessful replication"
  bullet (`:30-31`) and the `reporting` sentence (`:231-234`) with the bound rule; add the
  bound-0 consequence (one failure is a red cell until a re-declared run), the ban on replacing a
  failed replicate by a fallback fit (rev-1 m5), the stage rule and its limit (m2), the range
  assumption, the union drop, the descriptive witness and the hook rule.
- `how-to-read.md` (technical-reference/method-evidence) names `failures.csv` and
  `failure-accounting.csv`.
- `testing-strategy.md`, "Resume a study run": a failure checkpoint is reused like a result.
- `docs/roadmap.md`: part a2's acceptance table becomes a status table with "delivered"; the
  status line names b as the only open part.
- Prose ledger: `python -m tests.prose`, judge findings, `--update`.

## 9. Tests (fast tier)

| test | asserts |
| --- | --- |
| `test_harness_drift.py` | `study_stage`, `study_fatal_error`, `study_failures`, `study_systematic`, `study_invalid`, `study_finish` join `SHARED` |
| `test_canonical_runner_parity.py` (new class) | every `COLLECTORS` runner and in-place runner either calls `study_stage` (directly or through a sourced adapter) or is listed with a reason; no runner keeps a local `stage <-` helper; the stage text of the two point adapters is identical |
| reconciliation | ids cover `0..R-1`; a short cell without failures refuses; overlap refuses; a subject failure refuses |
| accounting gate | `floor(b * R)` failures pass and one more is red; monkeypatching the gate away fails the test |
| worst-case mutation controls | each red under a2 and passing under the complete-case rule: (1) an SE-ratio band broken through its upper edge; (3) a bias cell that passes only because the SD-scaled margin grew; (4) an RMSE non-inferiority cell that passes only because reference failures sat at the extremes; (5) a coverage cell whose failures sit on misses; (6) a calibration cell that passes only because a reference failure sat at a spread extreme (M1); plus a similarity cell broken by a vertex split |
| hooks (M3) | a synthetic study with a hook and one failure is red `failures not accountable`; with `account_failures` it applies the returned rows |
| ledger (M2) | a synthetic accounting-red study routes through `red_cells.red_rows` and `findings` |
| manifest | `failures.csv` and `failure-accounting.csv` hashed iff present; `failure_bound` iff declared |
| driver | `_reference_rows` reads the failures file and the cache stamp covers it; `--skip-reference` reads committed `failures.csv`; a stale failures file is deleted before a run |
| byte identity | every committed study recomputes byte-identically (the existing recompute tests) |
| existing | `TestPublishedVerdicts` and the recompute test read `failures.csv` when present; `test_method_evidence.py` artifact-set test allows the two optional files |

## 10. Order of work

1. Python side (sections 3, 4) with its fast tests. Run the fast suite.
2. Shared block and harness (2.1-2.5), spliced into the in-place runners; drift test.
3. Runner and adapter edits (2.6, section 5); parity test.
4. Fixture cases and `smoke.py` (7.1); `determinism.py` `stage` and `stage-probe` (7.2, 7.3).
5. Provenance rows with "witness pending" judgements; docs; prose ledger; `nox -s docs`.
6. Push; open the PR (CI is red only on `test_harness_fixture.py` and the provenance witness
   until step 7).
7. Queue for the local thread: the smoke (7.1), then `determinism stage` and `stage-probe` over
   every edited runner. The local thread commits `smoke/*`, `fixture-manifest.json` and
   `determinism.csv` (LF) to the PR branch.
8. Finish the provenance judgements from `determinism.csv`; Opus high implementation review;
   remediation; CI green; merge.

## 11. Risks

- The stage witness fails for a runner (a stage edit that is not result-neutral). Stop and report.
- A trace target that a runner never calls: the probe reads "not reached", and the runner takes
  a runner-specific target.
- Many reference hashes move at once. Each needs its own row, and a study merged after
  `f1840adc` can add a recorded hash; recount at step 5.
- The harness edit makes `test_harness_fixture.py` red until the local smoke runs.

## 12. Differences from RM39-plan section 4

| RM39-plan 4.x | here | why |
| --- | --- | --- |
| 4.1 `withCallingHandlers` | an exiting `tryCatch` | a calling handler fires on an error an inner `try()` then handles, and would record a learner failure SuperLearner tolerates |
| 4.1 family table (Q-f) | every comparator runner (Q-i) | the rev 3.1 decision |
| 4.1 promoted warnings | `study_fatal_error` class | Q-i says "raised outside the recordable class, or marked non-recordable explicitly, with a test" |
| 4.5 property-only legs and controls (2), (7) | RM39b | in a2 no Python value can fail, so no property cell can hold a failed replicate |
| 4.5 hook rule | `account_failures` or `failures not accountable` | no a2 hook can count its missing rows without new per-study code |
| 4.9 fixture probe per family | trace-based `stage-probe` per runner | one probe per family cannot show a runner-specific wrapper; a traced deep call exercises the real re-signal path |
| 4.10 witness on 3 groups | `determinism.py stage` with `--base` | reuses a1's tool and its CSV |
| branch `agent/beta-rm39a2` | `claude/project-thread-39zuwu` | session push permission |

## 13. Inventory of `f1840adc`

`RM39a2-inventory.md` holds the full per-file inventory (comparator calls with line numbers,
re-signal wrappers, contract stops, parallel calls) and the study-to-runner map of every
`Reference(` declaration. Two facts it found that change section 2: the `ltmle_regimen_adapter.R`
warning promotion (:82-90) is a second promotion besides `ltmle_few_cluster`, and three runners
patch `drtmle:::make_validRows` with `on.exit` restoration, which a fork confines to the child.

## 14. Rev 2: the plan review (`RM39a2-plan-review.md`), folded

Rev 1 is saved as `_rm39a2_plan_rev1.md`. Where this table and sections 0-13 disagree, this
table holds. Every finding is adopted; the orchestrator decisions on Q1-Q3 follow it.

| finding | fix | where |
| --- | --- | --- |
| B1 declared run drops the new files | `OPTIONAL_ARTIFACT_NAMES = ("failures.csv", "failure-accounting.csv")` in `regenerate.py`; `_regenerate` deletes both from `out` before writing; `declared_run.publish_run` copies each one that exists in `output` and deletes it from `here` when absent; the manifest test and `test_declared_run.py` use the tuple; cases: a run with a failure publishes both, a clean rerun over stale files removes them | 3, 9 |
| B2 calibration-excess candidates too narrow (M1) | candidates = `{common failed SE in (survivor min, survivor max, root)} x {estimates at the survivor mean, estimates at each vertex split j = 0..k}`; the root solves for the common SE at the estimate configuration that brackets ratio 1, clipped to the SE range when 1 is not attainable; about `3(k + 2)` bootstraps; control (6) adds a reference whose survivor ratio is above 1, passing under rev 1 and red under rev 2 | 4.4, 9 |
| B3 records without scenarios (`tmle_cde`) | R counts by group: `keys_per_group = expected / length(ids)` asserted integral, and `observed + keys_per_group * n_failed == expected`; a frame with no scenario column records `scenarios = "*"`; Python `expand` maps `"*"` to every declared scenario; fixture shape "no scenario column, two keys per group"; Python test | 2.2, 2.5, 4.2, 7.1 |
| M1 calibration-group failure kills the run | decision Q3: calibration catches `study_fitting_failure` in the fork, logs it, and takes the next group of the same scenario, up to 20 tries; 20 failures stop with `systematic`; the stream's first-chunk calibration does the same; fixture case `calibration_failure` | 2.3, 7.1 |
| M2 witness cannot see adapter edits | `determinism.py stage` freezes every `.R` file in `reference.files(here)` (runner and every `extra_files` `.R`) at `--base` and mounts each over `/fixture/<name>`; the `a2` row records the sha256 of every frozen and every head file | 7.2 |
| M3 hooks | decision Q1: `account_failures` for the fit-diagnostics family (`canonical_drtmle`, `canonical_multi_arm_drtmle`, `canonical_composite_drtmle`: a missing reference row is a failing score-audit row); the three MAR studies filter their probe samples to surviving replicates before `reference.run` and check `survivors ∪ failed`; a hook that still cannot count keeps `failures not accountable`; hook accounting rows get the `RedKey` kind `accounting` (key `table/leg`) so `findings` requires an owner | 4.5, 4.7 |
| M4 memory or stack exhaustion recorded | decision Q2: inside `study_stage`, a message matching `cannot allocate|vector memory exhausted|memory exhausted` is a kill: the child exits without a checkpoint and leaves `.started` (`quit(status = 137)` in the forked child), so the a1 loop halves the workers; `C stack usage` raises `study_fatal_error`; fixture cases | 2.1, 7.1 |
| M5 existing verdict invariants | the fast tier recomputes the accounting from `replicates.csv.gz` and `failures.csv` (`failures.account`, same seeds; Student and Clopper-Pearson legs exact, bootstrap legs at `rtol = 1e-12`), compares it with `failure-accounting.csv`, and ANDs the recomputed gate into `test_method_evidence.py:338-344` (truth `passed`), `:354` (`dropped_replications` equals the recomputed union), `:355-366` (paired `passed` and the conclusion list with `unaccounted`), and `:249-251` (`validate_replicates` gets the committed failures) | 9 |
| M6 bound-0 wording | docs: a red accounting cell follows the red-cell rule (diagnose; fix a genuine defect and re-run under a fresh declaration; or report it). A study whose run has shown failures may not raise its bound; a bound is declared only for a study that has not yet run under it | 8 |
| M7 contract stops inside the stage scope | rule: a stage expression calls only comparator functions on already-evaluated locals; adapters `force()` every argument at entry, outside any stage; `tmle3_cvtmle`'s `fit_cv` splits into a task-and-fold check (outside) and the fit (inside); the same audit for every tmle3-family stage; a parity check that no runner-defined function except an allow-listed comparator wrapper appears inside a `study_stage(` argument | 2.6, 9 |
| M8 smoke list | add: B3 shape; a stream failure (failures file from a stream, a failure checkpoint resumed across a chunk boundary, a systematic prefix spanning two chunks); calibration failure; the ltmle shape (a warning promoted outside the stage by a calling handler, raised inside an inner `try()`: fatal); every group failed with fewer than 20 groups; failures under `mclapply(preschedule = TRUE)`, a one-core `mclapply` and the solo second attempt (`attempt = 2`); the in-place `study_finish` path with and without a failure (fixture variant); `invalid_rows` with `NA` endpoints; a stale failures file deleted; memory exhaustion as a kill. One fact assertion per case in `test_harness_fixture.py` | 7.1, 9 |
| M9 provenance counts and gate | section 6 takes the review's table: 34 new rows and 10 updated rows (`study_harness.R` 1 update; three in-place runners 3 updates; `lmtp_crossfit_adapter.R` 2 updates + 1 new; `lmtp_competing_adapter.R` 1 + 1; `ltmle_regimen_adapter.R` 1 + 1; `lmtp_policy`, `lmtp_held_survival`, `lmtp_point` adapters 3 new; `tmle_cde`, `tmle_learned_weighted` 2 updates; 28 other runners 28 new). Recount at step 5. New fast test: every ledger row whose judgement cites RM39a2 has a `determinism.csv` row with step `a2`, verdict `identical`, naming the source with head sha256 equal to the row's `current` | 6, 9 |
| m1 RM19 wrapper | `CLEVERLY_R_NO_RECORD=1` makes `study_stage` re-raise unchanged; `count_rounds.R` sets it | 2.1 |
| m2 lmtp smokes | each `lmtp_crossfit/smoke*.R` sources the harness first; `smoke_weighted.R` is an `extra_file` of `weighted_lmtp_ltmle`, so it gets a ledger row too (count it in M9's recount) | 2.6, 6 |
| m3 `study_finish` contracts | signature `study_finish(dir, ids, output, count, expected, na = "NA")` with `count` a function of the assembled table (keys or rows); each tail keeps `"returned no result"`, its replication stop text and its `write.csv` `na` | 2.5 |
| m4 stream systematic re-check | the parent checks `head(c(every, ids), 20)` at the start of each chunk | 2.3 |
| m5 `study_invalid` | the claim is corrected to "the finite, positive and ordering rules, plus the coverage identity"; uses `which`/`isTRUE` so `NA` is a violation, not an error | 2.4 |
| m6 truth varies | the SE-ratio candidates impute errors when the record's truth varies | 4.4 |
| m7 descriptive paired columns | `rmse_ratio`, `coverage_difference`, `se_ratio_difference`, `subject_calibration_excess` and the screens are computed on the complete pairs when a cell has failures (unchanged with none); `how-to-read.md` says so | 4.3 |
| m8 handler rationale | the exiting handler is kept; the reason given is "both forms treat an escaped or re-signalled error the same; an exiting handler returns control to one place, which the record needs". Docs also update `method-benchmarking.md:236-240` | 2.1, 8, 12 |
| m9 point adapters | the 2.6 paragraph about the point-adapter pair is deleted; they take no stage | 2.6 |
| m10 line references | corrected in the implementation notes; section 1 is informational | 1 |
| m11 Q-i test | parity check: every `withCallingHandlers(..., warning = ...)` promotion in a comparator file calls `study_fatal_error`; plus M8's ltmle case | 9 |
| m12 `failures.csv` content | `\r` and `\n` replaced; non-reproducible paths in messages are accepted and documented; `--skip-reference` asserts one replicate per record | 2.2, 3 |
| m13 claims | `claims.py` adds `reference_failures` and `failure_rate` aggregates; `_score_audit_aggregates` reads the surviving pairs | 4.7 |
| m14 stage-probe | two traces per runner (the comparator entry function, which must record, and `stats::glm.fit`, which records or is absorbed); three outcomes `recorded`, `fatal`, `absorbed`, and `not reached` from a printed hit count; `trace("glm.fit", where = asNamespace("stats"), print = FALSE, ...)`; the truth-cut case asserts the join message and adjusts the stream count | 7.3 |
| m15 cell with no survivors | refused: `validate_replicates` refuses a cell with zero surviving rows ("every replicate of <cell> failed") | 4.2 |
| m16 branch | stated in the PR body | — |
| n1 | candidates share one stream seed per leg (common random numbers) | 4.4 |
| n3 | PR body says `declaration_hash` moves for every record | — |
| n4 | stated: the RMSE, coverage and calibration candidates keep the subject's real rows (full R) and impute only the reference; similarity imputes differences | 4.4 |
| n5 | the docs' limit paragraph names the output contract stops that stay fatal | 8 |

### Orchestrator decisions (rev 2, 2026-10-11)

- Q1: yes. The MAR probes skip failed replicates, and the drtmle-family hooks count a missing
  reference row as a failing audit row. No hook study loses its run to one fitting failure.
- Q2: memory exhaustion is a kill (retried with half the workers); C stack exhaustion is fatal.
  Neither is recorded.
- Q3: yes. Calibration skips a failed group and takes the next group of that scenario, up to the
  20-group prefix, then stops with `systematic`.
