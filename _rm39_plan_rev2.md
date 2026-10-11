# RM39 plan: keep a study run alive through a failed replicate (rev 2)

Rev 2 adopts `RM39-plan-review.md` (3 blockers, 12 majors, 12 minors), the orchestrator decisions
of 2026-10-07 (both sets, kept verbatim at the end), and the orchestrator's late addition of R
worker memory sizing (after X15's `known_mechanism_drtmle` R phase lost 7 of 12 `mclapply`
workers, 2,917 of 5,000 fits, to the OOM killer). Rev 1 is saved as `_rm39_plan_rev1.md`. The
changelog in section 10 maps every finding to its fix.

Row: remediation priority 0.1, tier b, `docs/roadmap.md#rm39-keep-a-study-run-alive-through-a-failed-replicate`.
PR #272 (row only) is **merged** at `572501b8`. The row text corrections ride in RM39a (section 8).

The work splits into two PRs (decision M10). RM39a goes first.

| PR | branch | scope | user value |
| --- | --- | --- | --- |
| **RM39a** | `agent/beta-rm39a` | the R phase (harness, the three off-harness R runners, worker memory), `regenerate.py`/`declared_run.py` caches and resume, the summary accounting (section 4) for reference-side failures, `failures.csv`, provenance rows, the R fixture, docs, the row text | a failed or killed R fit costs one fit, not the run; a crash resumes; the summary accounts for it |
| **RM39b** | `agent/beta-rm39b` | the Python phase (`fit_replicates`), the `zepid` Python comparator, the `CoverageStudy` exception policy and checkpoint hook, the hand-rolled property loops, `property-failures.csv` | the same for the Python side and property studies |

Items are tagged **[a]** or **[b]** below. Local helper (not committed): `_rrunner_failed_scan.py`.

---

## 1. What ships today (verified on `origin/main` at `572501b8`)

### 1.1 Reference phase

| where | behavior |
| --- | --- |
| `tests/canonical/study_harness.R:31-53` `study_cores` | workers = min(cores, floor(0.5 * MemTotal / (0.5 * object.size(groups)))). The cap reads the **input** size against **total** VM memory. It ignores each worker's growth and the comparator's working memory. MemTotal is the VM's, not a cgroup limit |
| `:55-82` `study_fitter` | tryCatch per group -> `study_error` (index, label, message). Every error, whatever its origin |
| `:94-114` `study_refuse_failures` | `stop()` on any `study_error` |
| `:116-174` `study_stream` | chunked read, `split(frame, frame$replicate)` (:164), `mclapply(..., mc.preschedule = TRUE)` (:165), refuse per chunk (:166), results only in memory (:167) |
| `:176-205` `study_collect` | refuses killed workers, any `study_error`, a short key count; one `write.csv` (:201) |
| harness callers | 45 files call `study_collect`; 18 call `study_stream`. Six are shared root runners: `categorical_ltmle_runner.R`, `longitudinal_mtp_runner.R`, `point_survival_runner.R`, `point_survival_policies_runner.R`, `policy_point_mtp_runner.R`, `stochastic_categorical_ltmle_runner.R`. The `probe_scale_workaround.R` probes also call `study_collect` |
| `mclapply` scheduling in runner-owned calls | 16 calls leave `mc.preschedule` at its default `TRUE` or set it `TRUE`; 15 set `FALSE`. With `TRUE` one killed fork loses its whole slice: the X15 failure mode |
| group key | `study_stream` and nine non-stream runners (`ltmle`, `ltmle_msm`, `ltmle_survival`, `ltmle_few_cluster`, `weighted_ltmle`, `tmle3_msm`, `tmle3_stratified_msm`, `tmle_cde`, `drtmle_stratified`) split by `replicate` only: one group is one replicate across all scenarios. The rest split by (`scenario`, `replicate`) |
| off-harness runners | `ctmle3_oat/run_ctmle3_oat.R` (key scenario+replicate, `preschedule = FALSE`, tryCatch re-raises, COPY'd into its image), `ctmle_selector/run_ctmle.R` (same, in-worker `set.seed(7919*match(scenario)+replicate+1)`), `drtmle/run_drtmle.R` (no tryCatch, `preschedule = TRUE`, mounted). Each has one recorded hash, in one manifest: `13621c43...603a`, `d8567c5d...b486`, `d3e38140...b885` |
| `test_canonical_runner_parity.py:176-199` | every `source("/fixture/...")` in a `*/run_*.R` must be hashed by that study's manifest; the failure route is "regenerate". No ledger route. `RUNNERS = glob("*/run_*.R")` misses the six root runners and the probes |
| `regenerate.py:93-135` `Reference.run` | `docker run ... check=True`; no retry; stdout streams |
| `regenerate.py:220-227`, `:262-279` | caches reuse `python-rows.csv.gz` on replicate count only and `reference-results.csv` on ids and n only; no code key. Without `--cache` the scratch is a `TemporaryDirectory` (:354-356). `samples.csv.gz` is written with gzip's default `mtime` (:237), so its bytes change on every rewrite |
| `declared_run.py:131-133` | refuses a non-empty `--output` and every flag except `--output`, `--jobs`; `run_log` writes `run.log` into `--output` at start, so a crashed declared run refuses its own resume |
| second containers in one scratch | `canonical_cde_tmle.py:256`, `canonical_mar_arm_indexed_cvtmle.py:464`, `canonical_mar_attributable.py:755`, `canonical_mar_natural_course.py:318` run a `PROBE_RUNNER` in the same `/work` with the same keys |

### 1.2 Python phase [b]

`map_parallel` propagates one exception (65 `draw_and_fit` modules). `run_cells` -> `CoverageStudy`
whose `run_replication` (`src/cleverly/validation/simulation.py:762`) catches `Exception` and
counts it, including `TypeError` and `CapabilityError`. `replicate_row`/`control_row` hard-code
`failed_replicates = 0`. `CapabilityError`, `MethodConfigurationError` and `DataError` subclass
`ValueError` (`cleverly/exceptions.py:36-54`).

### 1.3 Summary

`validate_replicates` (`schema.py:112`) refuses non-finite values, `std_error <= 0`, inverted
intervals and any cell with a count other than `record.replicates`. `paired_wide` (`pairing.py:43`)
refuses `dropped > tolerated_drops` (default 0). `require_complete` (`properties.py:471`) refuses
any property failure. Precedent: `FAILED_REPLICATE_CAP = 0.01` in
`canonical_full_refit_bootstrap.py:61`. `method-benchmarking.md:30-31` and `:229-237` state the
fail-the-run policy.

### 1.4 Verified: no committed artifact has a failed replicate

`_rrunner_failed_scan.py` at `5149315d` (re-checked: `572501b8` changes only `docs/roadmap.md`): 60
`properties.csv` and 61 `property-replicates.csv.gz` carry `failed_replicates`, all 0; no short
property cell; the only nonzero fail counter in 62 manifests is the constant
`failed_replicate_cap = 0.01`. `study_collect` refuses short R tables, and
`test_method_evidence.py:248-251` runs `validate_replicates` (exact count) on every committed
`replicates.csv.gz`.

---

## 2. Terms (one word, one meaning; also for the row text and docs)

| term | meaning |
| --- | --- |
| replicate | one drawn sample and its fits. Not "replication" or "draw" in new text |
| group | the unit a runner fits in one call: its `study_collect(key=...)` key. Either (`scenario`, `replicate`) or `replicate` |
| failure | a recorded fitting failure of one group: an allow-listed error class (section 3.3). Counted against the bound |
| fatal error | any other error. It stops the phase. Never counted |
| kill | a worker that returned no value (OOM, signal). Retried once; never counted (Q7) |
| incomplete | a group killed twice, or never started when the phase stopped. Stops the run with a message naming it |
| checkpoint | the persisted result or failure record of one group |
| summary step | the Python computation of the published tables. "`summary.csv`" means the file only |

---

## 3. RM39a: the reference phase

### 3.1 Failure unit and records [a] (M2, m1)

- Every harness function keys on the runner's group key: the columns `study_collect(key=...)`
  names (default `replicate`; `c("scenario", "replicate")` where the runner passes it). The
  harness reads the key columns from each group's first row, so no call site changes.
- A failure record is one row per group:
  `runner, scenario_key, replicate, group_key, attempt, class, call, message, seed`. For a
  replicate-only group, `scenario_key` is `*`.
- The summary step expands a group failure to every (implementation, scenario, estimand) cell the
  `StudyRecord` declares for the scenarios the group covers. A failure in one scenario of a
  replicate-only group costs every scenario of that replicate. The docs state this. Runners stay
  as they are, because changing a group key is a runner edit and, for `point_survival_runner.R`,
  a different fit loop.
- `study_label` names the full key.
- Every failure message and its call print to the log as they happen (B3.4).

### 3.2 Isolation inside the harness [a]

`study_fitter` and `study_stream` wrap each group in the classifier of 3.3. A recordable failure
becomes a checkpointed failure record; a fatal error stops the phase after flushing the
checkpoints; infrastructure (checkpoint write, disk full) sits **outside** the `tryCatch` and stops
the phase (B3.5). `study_refuse_failures` is deleted. `study_collect` keeps its signature and its
three refusals, restated: a group with neither result nor failure record after the retry pass is
incomplete and stops the run; a fatal error stops the run; the count of (results + failure
records) must equal the group count, and the stop message keeps the word "replication" so the
parity test `test_a_missing_replication_stops_the_run` keeps reading a real refusal.

### 3.3 What counts as a failure: default-deny (B3, Q6)

R errors carry no useful class, so the harness classifies by **origin**:

1. `withCallingHandlers(error = ...)` captures `sys.calls()` and `sys.function()` for every frame
   at signal time.
2. Walk from the innermost frame outward. Skip the signalling machinery (`stop`, `stopifnot`,
   `.handleSimpleError`, `h`, `doTryCatch`, `tryCatch*`, `withCallingHandlers`, `signalCondition`)
   and base R namespaces (`base`, `stats`, `utils`, `methods`, `parallel`).
3. Take the first remaining frame and read `environmentName(topenv(environment(fn)))`.
   - A namespace in the runner's declared **comparator allow-list** (e.g. `drtmle`, `SuperLearner`,
     `glmnet` for the drtmle runners; `lmtp`, `ife`, `origami` for lmtp; `ltmle`; `tmle`; `tmle3`,
     `sl3`; `ctmle`, `ctmle3`; `npcausal`; `survtmle`) -> **recordable failure**.
   - `R_GlobalEnv` (runner or adapter code), an unlisted namespace, or no frame left (the runner
     called a base function directly) -> **fatal**.
4. Runner code marks a stop as recordable on purpose with `study_fitting_failure(message)`, which
   signals a condition of class `c("study_fitting_failure", "error", "condition")`. The classifier
   records that class without the origin walk. No runner uses it in RM39a except where 3.3.6 says.
5. The allow-list is declared per runner in the harness call (an env var
   `CLEVERLY_R_FAILURE_NAMESPACES` set by `Reference(failure_namespaces=...)` in Python), so no
   R call site changes. A Python-side `Reference` field is not a gated source.
6. Per-runner decisions (each runner edit is a gated hash with its own ledger row; keep them few):

| runner | stop | decision |
| --- | --- | --- |
| `ltmle_few_cluster/run_study.R:35` | `withCallingHandlers` promotes every `ltmle` warning to an error in runner code | fatal under the rule. **Keep fatal in RM39a**: a promoted warning is the study's declared refusal semantics, and re-marking it changes which fits publish. Open question Q-a |
| `drtmle/run_drtmle.R:61-62` | "propensity bound active" | fatal. A contract assertion; a recorded failure would hide exactly the informative replicates near the bound |
| `tmle_mar_attributable/run_study.R:44`, `:105`; every "missing truth", "no truth for" | contract and join assertions | fatal |
| every other `stop()`/`stopifnot()` in runners and adapters (about 200) | contract assertions | fatal, unchanged |

A fallback is forbidden (m5): a runner must not replace a failed fit with another estimate
(initial fit, another learner). It records the failure. `method-benchmarking.md` states it.

Invalid rows (m4): the harness checks each result row before checkpointing. A non-finite
`estimate`, `inference_estimate` or `std_error`, `std_error <= 0`, or `ci_lower > ci_upper` from a
comparator fit becomes a failure record of class `invalid_result`, with the offending column. The
check runs on rows the comparator produced, so it is recordable (origin: the package result).

### 3.4 Seeds (Q5, M7)

- Python writes `/work/seeds.csv` (group key -> seed) beside the samples. The seed is
  `stream_seed(record, "reference", runner_stem, *group_key)` (`tests/studies/evidence/seeds.py:58`).
  The samples file is unchanged, so this is not a samples change.
- The harness calls `set.seed(seed)` immediately before each group's fit, in the worker. A runner
  that seeds itself (ctmle_selector, stochastic_regimes, npcausal) overrides it inside its fit,
  as today.
- Setting a seed is result-neutral only for a runner whose output does not depend on the RNG. The
  determinism smoke (5.3) proves it per runner. A runner that fails it is result-determining:
  stop and report (decision B1), do not regenerate inside RM39a.

### 3.5 Checkpoints and resume (Q8, M4, M5, M6, m6)

- Directory: `<cache>/checkpoint/<runner-stem>__<output-stem>/` (M4), one per container call, each
  with its own `_meta.json`, so a `PROBE_RUNNER` in the same scratch never reads the main runner's
  checkpoints. A fast unit test runs two runner namespaces in one scratch.
- Files per group: `<key>.started` (written before the fit), `<key>.rds` (result or failure
  record, `saveRDS` to `<key>.rds.<pid>.tmp` then `file.rename`), and `<key>.kills` (a counter).
  The worker deletes `.started` after the rename. RDS keeps exact doubles.
- `_meta.json` (written by Python, read and echoed by R) holds the **resume key** (M5):
  - the declaration hash: sha256 of the canonical JSON of the `StudyRecord` configuration,
    margins, `failure_bound`, seeds, n and replicates (M1);
  - HEAD and the tree-clean flag. A dirty tree refuses resume unless the cache was made from the
    same dirty-file hashes (listed);
  - sha256 of the runner, the harness, every sourced adapter and the Dockerfile; the image ID
    (`docker image inspect`);
  - the decompressed-content sha256 of `samples.csv.gz`, `truth.csv` and `seeds.csv`;
  - n, replicates, the group-key list, the failure-namespace list.
  A mismatch refuses resume and names each differing field.
- Start-up: take a lock file (`_lock`, PID + host; refuse a live lock), delete stray `*.tmp`, read
  back each `.rds` (an unreadable one is deleted and refitted), and log "resumed: reused N groups
  (R results, F failures), refitting M".
- Final assembly always reads the checkpoints in canonical key order (the order `split()` gives;
  file order for `study_stream`), so an uninterrupted run and a resumed run share one code path.
- Storage (m6): the cache lives on a named Docker volume (`cleverly-cache-<slug>`), mounted at
  `/cache`, a Linux filesystem where `rename` is atomic and small-file I/O is fast. Python copies
  `reference-results.csv` and `failures.csv` out with `docker cp` or a final container step. The
  smoke measures checkpoint overhead at the largest group count (lmtp, 10^4 groups) and records it.
- `regenerate.py` (Q8, M5, M6, m9):
  - every `regenerate.main` run gets a persistent cache outside the repository, keyed by slug +
    declaration hash + HEAD. `--cache DIR` overrides the location. `TemporaryDirectory` goes;
  - it resumes automatically from a valid cache and prints what it reused. `--fresh` discards it;
  - the existing `python-rows.csv.gz` and `reference-results.csv` reuse paths go behind the same
    resume key; their count-only checks are deleted;
  - `samples.csv.gz` is written with `compression={"method": "gzip", "mtime": 0}` (m2, M5);
  - `--skip-reference` also carries the committed reference failure records (m9);
  - a declared run (`declared_run.py`) accepts `--fresh`, keeps the cache outside `--output`, and
    on resume requires a new empty `--output`; `run.log` records "resumed from <cache>, reused N
    groups" (M6). `testing-strategy.md` documents both.

### 3.6 Kills, retry and the systematic stop (Q2, Q7, M3)

- Kill detection: after the `mclapply` returns, a group with `.started` and no `.rds` was killed
  in flight; `.kills` is incremented. A group with neither was never started (the rest of a
  prescheduled slice). This identifies the killed group exactly, even under `preschedule = TRUE`.
- Retry pass: `study_fitter` runs in the parent, so its closure registers `groups`, `fit_one` and
  the key columns in a harness environment. `study_collect` reads it and refits every group
  without an `.rds` with `mclapply(..., mc.preschedule = FALSE)` at the memory-sized worker count
  (3.7). A group whose `.kills` reaches 2 is incomplete; the run stops naming it (Q7).
  `study_stream` does the same per chunk.
- Systematic stop: before each fit the worker checks the checkpoint directory. If the first 20
  groups in key order (per scenario where the key has one; overall otherwise) all hold failure
  records, it returns a `study_systematic` marker, and the phase stops with the first message,
  recorded as a systematic failure (Q2). Under a runner-owned `mclapply` this check is the only
  way to stop early, so it runs in the worker.

### 3.7 R worker memory (orchestrator addition, 2026-10-07)

The X15 loss: the R phase of `known_mechanism_drtmle` lost 7 of 12 workers, 2,917 of 5,000 fits.
The Docker VM runs at its default memory limit (no `.wslconfig`). `study_cores` sized 12 workers
from the input size against total VM memory, and `preschedule = TRUE` made each kill lose a whole
slice.

1. **Measured sizing.** `regenerate.py` runs a calibration before the full reference phase: the
   runner in the same image, on the first 2 groups (a calibration samples file), with
   `CLEVERLY_R_CORES=1`, so the fit runs in-process. The harness reports the process peak
   (`VmHWM` from `/proc/self/status`) and the baseline after loading packages and data.
   - per-worker memory = max(measured peak minus the shared baseline, the declared estimate
     `Reference(worker_memory_mb=...)`), times a safety factor of 1.25;
   - VM memory = min(`MemAvailable` at phase start, the cgroup limit
     `/sys/fs/cgroup/memory.max` when set), both read inside the container;
   - workers = min(granted cores, floor((0.85 * VM memory - parent footprint of the full samples)
     / per-worker memory)), at least 1.
   The calibration output is discarded (its fits are deterministic, 3.4, so the full run refits
   them). It costs two fits. A resume reuses the cached calibration when the resume key matches.
   Inside R, `study_cores` reads the result from `CLEVERLY_R_WORKER_PLAN` and keeps its old cap as
   a second bound. The three off-harness runners read `CLEVERLY_R_CORES` already, so Python passes
   the sized count there; no runner edit.
2. **Dynamic scheduling.** Every harness-owned `mclapply` (`study_stream`, the retry pass) uses
   `mc.preschedule = FALSE`, so a kill loses only the group in flight. Runner-owned calls keep their
   arguments (a runner edit is a gated hash); with `.started` markers and checkpoints written after
   each group, a kill there also loses only the group in flight, and the unstarted rest of its
   slice runs in the retry pass. The one-retry rule (3.6) then covers the killed group.
   `drtmle/run_drtmle.R` changes to `preschedule = FALSE` as part of its in-place edit (3.8), since
   that file moves anyway.
3. **Run log.** At phase start the log prints: the VM `MemTotal`, `MemAvailable`, the cgroup limit
   (or "none"), the measured and declared per-worker memory, the granted cores, the chosen worker
   count, and the binding reason (`cores`, `memory`, `declared estimate`, `CLEVERLY_R_CORES
   override`). After a kill it prints the kill and the memory it read. `testing-strategy.md`
   recommends a `.wslconfig` memory limit for the study machine and names this log line; RM39a
   does not edit the user's machine configuration.

### 3.8 The three off-harness R runners stay off the harness (B1)

Moving them onto the harness fails `test_every_file_a_runner_sources_is_hashed_by_its_own_manifest`,
which has no ledger route. So each runner is edited **in place**, with no new `source()`:

- an inline copy of the harness pieces each needs: the origin classifier and its allow-list (read
  from the same env var), invalid-row check, seeds from `seeds.csv`, the checkpoint write with
  `.started`, the resume read, the kill counter, the retry pass, failure records, and the systematic
  stop. About 120 lines each. Inline, not sourced, and not `sys.source`/`eval(parse())` (that would
  evade the gate).
- The parity contract keeps holding: no new `source()`; the "replication" refusal stays; the
  `inherits`/`is.data.frame` check stays; the published row is unchanged.
- Drift between the inline copies and the harness: a new fast test pins a set of marker strings
  (the classifier's skip list, the record columns, the checkpoint file names) in all four files.
- `ctmle3_oat` and `ctmle_selector` copy the runner into the image (`COPY`), so the image is
  rebuilt; the Dockerfiles do not change, so they need no ledger row.
- **Feasibility gate (RM39a step 0, stop-and-report):** before any edit, the determinism smoke
  (5.3) runs the three current runners twice at 3 groups with different global RNG states and
  core counts (1 and 2). `ctmle3_oat` fits `tmle3` with `Lrnr_glm` (the sl3 task makes origami
  folds, which `Lrnr_glm` does not use); `drtmle` gets supplied folds through `install_folds`;
  `ctmle_selector` seeds itself. If any runner's bytes differ, adding the per-group seed is
  result-determining for it. **Stop and report to the orchestrator** before planning further
  (decision B1).

### 3.9 Provenance [a] (e)

| source | recorded hash | manifests | ledger row judgement (each names its byte-identity witness) |
| --- | --- | --- | --- |
| `tests/canonical/study_harness.R` | `63defdd8...9878` | 45 (49 occurrences) | result-neutral: with no failure, no kill and no resume, the new harness writes the same `write.csv` bytes in the same order. Witnesses: the fixture old/new test and the two real-runner witnesses (5.4) |
| `ctmle3_oat/run_ctmle3_oat.R` | `13621c43...603a` | 1 | result-neutral: same fit call and row; witness: old/new runner on 3 groups in its image |
| `ctmle_selector/run_ctmle.R` | `d8567c5d...b486` | 1 | same |
| `drtmle/run_drtmle.R` | `d3e38140...b885` | 1 | same, plus `preschedule = FALSE`: each group is fitted from its own inputs, so scheduling moves no byte |
| Dockerfiles | unchanged | -- | no row |

No study is regenerated. X15's and X17's in-flight runs use the old harness; their manifests will
record `63defdd8...`, and the one harness row covers them (Q9, m10). Before RM39a merges, check
whether X15 or X17 edited `study_harness.R`; if so, reconcile the hashes first. After RM39a
merges, X15/X17 merge `origin/main` before their PRs (stacked-branch trap). The X15 run that lost
2,917 fits is not rescued by RM39a; it re-runs under X15's own plan.

---

## 4. RM39a: the summary step's failure accounting [a]

### 4.1 Declaration and records (Q3, Q4, M12, m3)

- `StudyRecord.failure_bound: Mapping[str, float]` (implementation -> maximum failure share),
  default empty = 0 for every implementation; validated `0 <= b <= 0.05` (Q3). Declared before the
  run in the declaration commit, never raised after a run.
- The manifest records `configuration.failure_bound` **only when non-empty**; a fast test asserts
  "equal when declared, absent otherwise" (the `accepted_reference_failure` pattern). No committed
  manifest moves.
- Artifacts, each written only when non-empty, each hashed by the manifest iff it exists:
  - `failures.csv`: one row per failure record, expanded to cells
    (`implementation, scenario, estimand, replicate, group_key, attempt, class, call, message, seed`);
  - `failure-accounting.csv`: per cell, the failure count and rate per implementation, the bound,
    `dropped_replications` (the union for a paired cell), each gated statistic's complete-case
    value and its worst-case value and the imputation that produced it, the gate result, and a
    `reason` (`within bound`, `bound exceeded`, `worst case fails`, `failures not accountable`).
    The informative-failure witness (4.4) sits here, labelled descriptive (m7).
- `replicates.csv.gz`, `summary.csv`, `performance-tests.csv`, `equivalence.csv` and
  `properties.csv` keep their schemas. Their `passed` column takes the accounting gate; the reason
  lives in `failure-accounting.csv` (M12).
- A study with a comparator: `method-benchmarking.md` recommends declaring 0.01 before its first
  run. At bound 0 one comparator failure is a red cell that stays red until a re-declared run
  (m3). Existing studies, including X15/X17 regenerations, stay at 0.

### 4.2 Reconciliation

- `validate_replicates`: the per-cell count becomes `successes + expanded failures ==
  record.replicates`, and the union of success and failure replicate ids is exactly
  `0..R-1`. A short cell with no `failures.csv` still refuses.
- `paired_wide`: `tolerated_drops` is removed. Complete pairs feed the complete-case statistic;
  `dropped` is the union of both sides' failures, reported in `dropped_replications`. The paired
  sample can lose up to twice the per-implementation bound; the docs state it (m8).
- The gate (Q1): a cell is red when `failed > floor(bound * requested)` for any implementation, or
  when any worst-case evaluation (4.3) fails. Red, not refused. The red-cell rule routes it.

### 4.3 No gain from a failure: worst-case rules (B2)

The complete-case verdict must pass, **and** every leg must pass under every imputation in its
candidate set. A leg is one statistic against one edge of its rule. Legs are imputed
independently, which is conservative against a joint imputation.

| statistic | candidate imputations for the k failed values | why it is the worst case |
| --- | --- | --- |
| indicator rates: coverage, rejection, simultaneous coverage, and the efficiency control's disjunction | every split j = 0..k of the failures as the favourable and the unfavourable outcome | exact for any rule on the count, including two-sided bands and disjunctions. k+1 Clopper-Pearson evaluations |
| bias interval and the standardized bias (`standardized_bias_verdict`, `inference.py:168-194`); the paired mean difference with `mean_margin = paired_difference * pooled_sd` (`comparison.py:318-327`) | every split j = 0..k between the survivor min and max, with the margin's scale (SD, pooled SD) **held at its complete-case value** (`scale=` exists) | the interval endpoints are convex or concave in the imputed values, so their extremes over the box lie at vertices, which the statistic's symmetry reduces to j. Holding the scale stops imputation from widening the margin |
| spread statistics: SE ratio, efficiency ratios, spread slopes, calibration excess | every split j = 0..k between the survivor min and max, **plus** all failures at the survivor mean; for the SE numerator, the failed SE at the survivor min and at the survivor max | the sample variance is maximized at a vertex and minimized at the survivor mean, so both edges of a two-sided band are attacked |
| reference-side failures in non-inferiority legs (`rmse_ratio`, `coverage_difference`, calibration excess in `comparison._bounds`) | the reference's best case: estimate = truth, covered = 1; for its SE leg, the spread rule above on the reference side | the best reference case is the hardest bar for the subject and needs no range assumption |
| subject-side failures in those legs | the rows above | as above |
| families with no rule: necessity displacement, warning rate, fold policy, contraction ladders | none | the cell is red with reason `failures not accountable` (Q1: red, not refused) |

Bootstrap intervals are recomputed for each candidate with the same stream. The vertex argument is
exact for the point statistic and for t-type intervals; for a bootstrap percentile interval it is
the same enumeration, and the docs say so. Cost: only cells with failures, k <= 5% of R; the
rate legs are cheap; spread and bias legs cost (k+2) bootstraps per edge, run in parallel.

The docs keep the limit (B2.7): range-bounded imputation assumes a failed value lies within the
observed range; the declared bound limits that blind spot. The rate rule and the reference
best-case rule need no such assumption. Complete-case pairing estimates the difference given that
both succeeded, which is biased in an unknown direction under informative failure; the worst-case
rules bound it, the complete-case pass alone does not (m8).

### 4.4 Informative-failure witness

For a paired cell, the surviving implementation's error and coverage on the other side's failed
replicates against its other replicates (Mann-Whitney, Fisher exact). Descriptive only, labelled
so in the artifact and the docs: with k <= 5% of R it has almost no power (m7).

---

## 5. RM39a tests

### 5.1 Fixture

`tests/canonical/harness_fixture/` with `run_fixture.R` (sources the harness) in an existing
pinned image (the `tmle3` image), 12 groups, two key shapes (replicate-only and scenario+replicate).
Controls by env var: `CLEVERLY_FIXTURE_FAIL=<key>` raises inside a fake package namespace
(an environment registered as a namespace for the test), `CLEVERLY_FIXTURE_STOP=<key>` raises from
runner code, `CLEVERLY_FIXTURE_KILL=<key>` kills the fork (`tools::pskill(Sys.getpid(), 9)`),
`CLEVERLY_HARNESS_STOP_AFTER=k` exits after k checkpoints. Driver
`python -m tests.canonical.harness_fixture.smoke` writes committed outputs (LF) and a fixture
manifest of the harness, fixture runner and image sha256s.

Separation (m11): the old/new complete-run identity fixture draws **no** random numbers (the old
harness does not seed). The Q5 resume fixture is a separate run whose runner draws random numbers
inside each fit.

### 5.2 Tests

| test | tier | asserts |
| --- | --- | --- |
| recordable failure | smoke + fast reads output | exit 0; 11 results + 1 failure record with key, class, call, message, seed; summary step reports 1 failure; bound 0 -> red, not refused |
| runner-code stop | smoke | `CLEVERLY_FIXTURE_STOP` stops the phase; no failure record; checkpoints kept |
| `study_fitting_failure` | smoke | a marked runner stop is recorded |
| kill and retry | smoke | one kill -> retried -> complete; `.kills`=1; a key killed twice -> incomplete stop naming it |
| prescheduled kill | smoke | under `preschedule = TRUE`, a kill loses only the in-flight group; the unstarted slice runs in the retry pass |
| systematic stop | smoke | first 20 groups failing -> stop with the first message |
| resume bit-identity | smoke | `STOP_AFTER=5`, resume, sha256 equal to an uninterrupted run; for `study_fitter` and `study_stream` (across a chunk boundary), with the RNG-drawing fixture |
| stale checkpoint | fast + smoke | each resume-key field changed alone -> refuse naming it |
| namespacing | fast | two runner namespaces in one scratch do not read each other |
| lock and torn file | fast | a live lock refuses; a truncated `.rds` is refitted |
| complete-run old/new identity | smoke | old harness mounted from the git blob `63defdd8...` (read with `git show`, never written over the working file) vs new harness: identical bytes |
| fixture manifest gate | fast | current sha256 of `study_harness.R`, the fixture runner and the image ID equal the fixture manifest (M8) |
| memory plan | smoke + fast | the calibration reports `VmHWM`; the worker count follows the formula on fixed inputs; the run log carries every field of 3.7.3; a fake low `MemAvailable` lowers the count |
| invalid rows | fast (Python) + smoke | non-finite, `std_error <= 0`, inverted interval -> `invalid_result` record |
| accounting gate | fast, synthetic rows | `failed == floor(b*R)` passes, `+1` red; removing the gate (monkeypatch) fails the test |
| worst-case mutation controls (B2.6) | fast, synthetic | each must be red under rev 2 and **pass** under the rev-1 rule (min/max only, survivor-scaled margin, extremes for the reference): (1) a two-sided SE-ratio band broken only through its upper edge (survivor-mean imputation); (2) an efficiency control broken only at an intermediate split; (3) a bias cell that passes min/max only because the SD-scaled margin grew; (4) an RMSE non-inferiority cell that passes only because reference failures sat at the extremes; (5) a coverage cell whose failures sit on misses |
| no-rule family | fast | a necessity cell with one failure -> red, `failures not accountable` |
| reconciliation | fast | `failures.csv` and success ids cover `0..R-1` exactly; a missing `failures.csv` with a short cell refuses; manifest hashes `failures.csv` iff it exists |
| existing artifacts | fast | every committed study still validates and recomputes byte-identically |

### 5.3 Determinism smoke (M7, B1 gate)

Per runner (47 harness runners, 3 off-harness runners, 6 root runners and the probes): 3 groups,
run (i) on the old code at 1 and 2 cores and (ii) on the new code with two different `seeds.csv`.
All four outputs must match byte for byte. Results go into the fixture manifest. Cost: one image
build per container family (about 11), small runs, one at a time, under 4 GB. A runner that fails
cannot claim result-neutrality or resume identity: stop and report.

### 5.4 Real-runner identity witnesses (M8)

Old harness (git blob) vs new harness, 3 groups, identical `write.csv` bytes, for one
`study_fitter` runner (`tmle3/run_tmle3.R`) and one `study_stream` runner
(`lmtp_regimes/run_study.R`). Their hashes enter the fixture manifest.

### 5.5 Existing tests that change (M9)

| test | change |
| --- | --- |
| `test_canonical_runner_parity.py` `RUNNERS` | widen to every file that calls `study_collect` or `study_stream` (root runners, probes) plus the three off-harness runners |
| `test_a_missing_replication_stops_the_run` | unchanged assertion; the count stop keeps "replication". Add: "a failure is recorded with its key, and the count check still stops an incomplete group" (static markers) |
| `test_the_runner_checks_what_a_worker_returned` | unchanged; add the `.started`/`.kills` markers to the static check |
| `test_every_file_a_runner_sources_is_hashed_by_its_own_manifest` | unchanged; RM39a adds no `source()` |
| new inline-copy drift test | the marker strings of 3.8 in the harness and the three runners |
| `test_method_evidence.py:185-194` artifact set | the six names plus `extra_artifacts`, plus `failures.csv` and `failure-accounting.csv` iff present |
| `TestPublishedVerdicts`, `test_published_summaries_are_recomputed_from_the_replication_rows` | recompute reads `failures.csv` when present |
| `test_evidence_framework.py:391` | `tolerated_drops=1` test replaced by the union-drop and gate tests |

---

## 6. RM39b: the Python phase [b]

- `tests/studies/evidence/replication.py`: `fit_replicates(keys, fit_one, *, n_jobs,
  checkpoint, implementation)`. Default-deny exception policy (B3.1, Q6):
  1. re-raise first: `CapabilityError`, `MethodConfigurationError`, `KeyboardInterrupt`,
     `SystemExit`, `MemoryError`, `TypeError`, `AttributeError`, `NameError`, `ImportError`,
     `AssertionError`. Checked before any `ValueError` rule, because the first two subclass
     `ValueError`;
  2. record: `DataError`, `LongitudinalError`, `numpy.linalg.LinAlgError`, `FloatingPointError`,
     `ZeroDivisionError`, `OverflowError`, and a plain `ValueError`/`RuntimeError`/
     `ConvergenceWarning`-promoted error whose **innermost traceback frame** is in `numpy`,
     `scipy`, `sklearn` or `statsmodels`;
  3. everything else re-raises. A plain `ValueError` raised inside `cleverly.*` is a bug.
  Checkpoints: pickle per replicate (exact floats) under the run cache, the same resume key, lock
  and namespacing. The systematic prefix runs the first 20 replicates of every cell first, then
  the rest (result-neutral: each replicate depends only on its seed) (M3.iv).
- `CoverageStudy` (M11, B3.2): a public change in `src/cleverly/validation/simulation.py`.
  `run_replication` applies the same policy (the policy lives in `cleverly.validation`, and the
  tests' helper imports it); `CoverageStudy` gains an optional `checkpoint=` hook (a
  `ReplicationCheckpoint` protocol: `load(replicate)`, `save(replicate, outcome)`). Docstrings
  (numpydoc), the changelog, and the user-guide validation page. `run_cells` and
  `generate_property_rows(n_jobs=..., checkpoint=...)` plumb the cache explicitly, not through an
  env var.
- Hand-rolled property loops: route through `fit_replicates`; `replicate_row`/`control_row` take
  `failed`; each hand-rolled family declares a module-level `FAILURE_BOUND` (M12).
  `property-failures.csv` (only when non-empty) keeps each failure's class and message.
- `require_complete` becomes `require_accounted` with the 4.2 rules; property verdicts apply 4.3.
- `zepid_cvtmle/run_zepid_cvtmle.py` (gated, recorded `52208a9c...bdb`): `fit_replicates`
  inline-equivalent (it is a reference source; keep it self-contained), one ledger row with a
  byte-identity witness in its image.
- Byte identity for migrated modules: compare decompressed `python-rows` content or the final
  `replicates.csv.gz` (written with `mtime: 0`), not `python-rows.csv.gz` bytes (m2). Smoke two
  studies at tiny counts against `main`.
- Order: the helper and `CoverageStudy` first, then the common drivers, then the rest.

---

## 7. Files to change

**RM39a:** `tests/canonical/study_harness.R`; `ctmle3_oat/run_ctmle3_oat.R`,
`ctmle_selector/run_ctmle.R`, `drtmle/run_drtmle.R` (in place); new
`tests/canonical/harness_fixture/` (runner, smoke driver, outputs, fixture manifest);
`tests/canonical/regenerate.py` (`Reference` fields `failure_namespaces`, `worker_memory_mb`;
calibration; seeds file; resume key; volume; retry; exit handling; `--fresh`; `mtime: 0`;
`--skip-reference` failures), `tests/canonical/declared_run.py`, the study modules' `Reference(...)`
declarations (Python, not gated); `tests/studies/evidence/{registry,schema,pairing,comparison,
property_verdicts,inference,manifest}.py` and a new `failures.py` (accounting); tests in 5.2/5.5;
`tests/canonical/provenance-revisions.md` (four rows); `docs/development/method-benchmarking.md`
(replace :30-31 and the `reporting` sentence at :229-237; add the bound rule, bound-0 consequence,
fallback ban, range assumption, union drop), `docs/development/testing-strategy.md` (resume,
`--fresh`, the memory log line, `.wslconfig`), possibly `docs/technical-reference/method-evidence/how-to-read.md`
(the two new artifacts); `docs/roadmap.md` (8); prose ledger.

**RM39b:** `tests/studies/evidence/replication.py`, `properties.py`, the `draw_and_fit` and property
modules, `src/cleverly/validation/simulation.py`, its docs and changelog,
`zepid_cvtmle/run_zepid_cvtmle.py`, one ledger row, tests.

## 8. Roadmap row (RM39a edits the merged text)

Corrections (m12): the summary step reports counts and rates in `failure-accounting.csv` (Q4), not
in `summary.csv`; a killed group is retried once, then stops (Q7); the resume key adds the
declaration hash, HEAD and the clean flag, `truth.csv` and `seeds.csv` (Q8); part (d) lists the
Q6 classes and the recorded classes; part (e) replaces "Do not regenerate a study" with "No study
is regenerated, because the edits are result-neutral; a runner that fails the determinism smoke
stops the row"; part (c) adds the four worst-case rules; add the memory sizing (3.7); the three
runners stay off the harness (B1); one word per term (section 2). On RM39a delivery the R-phase
acceptance leaves the file and the row keeps only part (d) for RM39b, under the same ID and anchor
(Q-d). RM39b removes the row and restores "The queue has no open row" and tier b "no open row".

## 9. Ordered checklist

**RM39a**
0. Branch from `origin/main`. Run the determinism smoke (5.3) on the **current** runners, three
   off-harness runners first. Any byte difference: stop and report (B1). Check X15/X17 for harness
   edits (m10).
1. Accounting (4) with synthetic fast tests, including all five worst-case mutation controls.
   Confirm every committed study recomputes byte-identically.
2. Harness (3.1-3.7): classifier, records, seeds, checkpoints, retry, systematic stop, memory plan.
3. Fixture and smoke; real-runner witnesses; fixture manifest gate. Commit outputs as LF.
4. The three runners in place (3.8); their witnesses; drift test.
5. `regenerate.py`, `declared_run.py`, volume, calibration, run log.
6. Provenance rows (four); `git ls-files --eol` on every added file.
7. Docs, row text (8), prose ledger; ruff, mypy, fast suite (when the machine is free), `nox -s docs`.

**RM39b** after RM39a merges: section 6, then its docs, ledger row and checks.

## 10. Rev-2 changelog

| finding | fix | PR |
| --- | --- | --- |
| B1 runner moves fail the parity source gate | 3.8: in place, no `source()`, inline copies, drift test; Dockerfiles untouched; feasibility smoke with stop-and-report | a |
| B2 imputations not worst case | 4.3: candidate-set enumeration per leg; scale held for data-scaled margins; survivor-mean for spread; reference best case; no-rule families red; five mutation controls (5.2) | a (b applies it to property families) |
| B3 bugs counted as failures | 3.3: origin-based default-deny in R, `study_fitting_failure`, per-runner decisions; 6: Python allow-list with the re-raise list first and innermost-frame rule; `CoverageStudy` policy | a (R), b (Python) |
| M1 body contradicts decisions | Q7 in 3.6, Q8 in 3.5, Q5 in 3.4 (no exemptions), Q6 in 6; declaration hash defined in 3.5 | a, b |
| M2 failure unit | 2, 3.1: group key, expansion to cells, systematic prefix by groups | a |
| M3 retry and systematic stop mechanics | 3.6: `.started` markers, parent-registered closure, retry pass with `preschedule = FALSE`, in-worker systematic check; 6: prefix-first ordering in Python | a, b |
| M4 checkpoint collision | 3.5: per runner+output namespace, own `_meta.json`, test | a |
| M5 stale key, unkeyed caches | 3.5: full resume key, `mtime: 0`, existing caches behind the key, lock, cleanup, read-back | a |
| M6 persistent cache and declared resume | 3.5: cache for every run, `--fresh`, cache outside `--output`, resume into a new `--output`, `run.log` line | a |
| M7 resume identity per runner, seed source | 3.4 seeds file; 5.3 determinism smoke for every runner | a |
| M8 smoke evidence not tied to bytes | 5.2 fixture manifest gate; 5.4 real-runner witnesses; old harness from the git blob | a |
| M9 existing tests | 5.5 table | a |
| M10 split | two PRs, tags throughout | -- |
| M11 `CoverageStudy` checkpoint | 6: `checkpoint=` hook, explicit plumbing | b |
| M12 recording | 4.1: manifest `failure_bound` iff declared; `failure-accounting.csv` with reasons; 6: `property-failures.csv`, module-level bounds | a, b |
| m1 runner inventory | 1.1 | a |
| m2 `python-rows` not byte-stable | 3.5 `mtime: 0`; 6 compare content | a, b |
| m3 bound 0 permanent red | 4.1 and the docs; recommend 0.01 for new comparator studies | a |
| m4 other invalid rows | 3.3 `invalid_result` | a |
| m5 fallbacks | 3.3 and the docs | a |
| m6 bind-mount I/O | 3.5 named volume; overhead measured | a |
| m7 witness power | 4.4 descriptive label | a |
| m8 paired union, conditional estimand | 4.2, 4.3, docs | a |
| m9 `--skip-reference` | 3.5 | a |
| m10 X15/X17 interaction | 3.9 | a |
| m11 fixture separation | 5.1 | a |
| m12 row text | 8 | a |
| Orchestrator: R worker memory (X15 lost 2,917 of 5,000 fits) | 3.7: measured calibration and declared estimate against the container's available memory; dynamic scheduling in harness-owned calls and `.started` markers elsewhere; run-log fields; drtmle to `preschedule = FALSE`; memory tests | a |

## 11. Risks

- **The determinism smoke fails for a runner** (most likely `ctmle3_oat` through sl3/origami, or
  a `future`-based lmtp path). Then RM39a cannot claim result-neutrality for that runner. Stop
  and report (B1).
- **Origin classification gaps.** A package can call back into runner code (a learner wrapper
  defined in an adapter), so a package error can surface in a `R_GlobalEnv` frame and be fatal.
  That errs on the safe side (fatal, not counted). The fixture covers both directions.
- **Calibration under-estimates** a fit whose memory grows with the replicate (rare large draws).
  The 1.25 factor, `MemAvailable` and the kill-retry cover moderate error; a second kill stops
  the run with the memory log line, not a silent loss.
- **Worst-case cost** for large k on bootstrap legs. Bounded by k <= 5% of R; only cells with
  failures pay it.
- **Named volume lifetime**: `docker volume rm` by an operator loses the cache, not the results.
- **Inline copies drift** from the harness: the marker test catches structural drift only.

## 12. Open questions for the orchestrator

- Q-a. `ltmle_few_cluster`'s warning-to-error promotion stays fatal in RM39a (a promoted `ltmle`
  warning then stops the phase as today, without losing checkpoints). Mark it recordable instead,
  which is a runner edit and changes which fits publish?
- Q-b. The comparator namespace allow-list per runner (3.3.3). Should learner packages
  (`SuperLearner`, `glmnet`, `sl3`, `origami`) count as recordable origins, or only the
  comparator package itself?
- Q-c. The memory safety factors (1.25 per worker, 0.85 of available memory). Acceptable, or
  should a study declare them?
- Q-d. On RM39a delivery, keep ID RM39 for the Python remainder (plan) or open a new ID for RM39b?
- Q-e. The determinism smoke covers about 56 runners in about 11 images. Run it in RM39a step 0
  (an hour or two, one process), or sample one runner per image first?

---

## Orchestrator decisions (2026-10-07)

- Q1: at the default bound of 0, a failure gives a red cell, not a refused run. The red-cell
  rule routes it: diagnose, fix a genuine defect and re-run, or report it.
- Q2: yes. Stop the phase when the first 20 replicates of a cell all fail. Record the stop
  as a systematic failure with the first error message.
- Q3: the maximum declarable bound is 0.05, and the typical value is 0.01. The bound is
  declared before the run and is never raised after it.
- Q4: write separate failure files (`failures.csv`, only when a failure exists). The published
  schema stays unchanged.
- Q5: strict. Every replicate seeds itself from its declared seed. The resume test asserts byte
  identity on a fixture whose runner draws random numbers, so an unseeded draw fails it.
- Q6: re-raise, rather than record, these exceptions: CapabilityError, MethodConfigurationError,
  KeyboardInterrupt, SystemExit and MemoryError, and programming errors (TypeError,
  AttributeError, NameError, ImportError, AssertionError). A bug must never become a counted
  failure. Record only numerical and fitting failures. List the recorded classes explicitly.
- Q7: retry a killed worker once, automatically. A second kill marks the replicate incomplete,
  and the run stops with a clear message.
- Q8: `regenerate.py` resumes automatically from valid checkpoints whose declaration hash and HEAD
  match. It prints what it reused, and `--fresh` discards the checkpoints.
- Q9: implement RM39 now. X15's and X17's in-flight study runs continue under the current
  harness. The provenance-revisions rows cover their harness hashes when RM39 lands. The RM39 PR
  merges when it is ready and needs no study re-run.

## Orchestrator decisions (plan review, 2026-10-07)

- B1: keep the three runners (`run_ctmle3_oat.R`, `run_ctmle.R`, `run_drtmle.R`) off the harness.
  Give them per-replicate isolation and checkpointing in place, plus provenance-ledger rows. Do not
  regenerate studies. If an in-place edit cannot keep the runner-parity test passing without a
  regeneration, stop and report before implementing.
- B2: adopt the reviewer's worst-case rules:
  - rates: check every split j = 0..k of the failed replicates;
  - bias: hold the scale at its complete-case value;
  - spread statistics: check every split, plus imputation at the survivor mean;
  - reference-side failures in non-inferiority legs: use the reference's best case.
  Give each rule a mutation control.
- B3: record only an explicit list of failure classes.
  - Python: check the re-raise list before any `ValueError` rule, and judge a plain `ValueError`
    by the module that raised it.
  - R: record an error only when package code raised it. Runner code marks a stop as recordable
    on purpose; every other stop still halts the phase.
- M10: split the work into two PRs. RM39a covers the R phase and summary accounting. RM39b covers
  the Python phase, including a `CoverageStudy` checkpoint hook (M11). RM39a goes first.
- M1-M9, M12 and all minors: fix them as the review proposes. The RM39 roadmap row is already
  merged (#272), so its text corrections ride in RM39a: the "Do not regenerate" wording, and Q4, Q6,
  Q7 and Q8.
- Late addition (2026-10-07): R worker memory in RM39a. Size workers by measured per-worker peak
  (calibration or declared estimate) against the VM's actual memory; schedule dynamically
  (`mc.preschedule=FALSE` or chunking) so a kill loses only the fit in flight; report the VM limit,
  worker count and reason in the run log. Folded into 3.7.

## Orchestrator decisions (rev 2 questions, 2026-10-08)

- Q-a: keep the promoted `ltmle_few_cluster` warnings fatal. RM39 does not change which fits
  publish.
- Q-b: count the learner packages as recordable origins (SuperLearner, glmnet, sl3, origami and the
  other learners the images install) as well as each comparator package. Name them in one explicit
  allow-list, kept in a single place.
- Q-c: use the defaults 1.25 per worker and 0.85 of available memory, set in the harness. A runner
  may declare an override with a stated reason. A study does not have to declare them.
- Q-d: RM39b keeps the RM39 ID as part b. The RM39 row leaves the roadmap only when both parts
  have merged.
- Q-e: run the full determinism check on the three runners edited in place, and on every runner
  that draws random numbers (grep for set.seed, sample, sl3, origami, cvFolds and similar). Skip
  the runners shown to be deterministic, and list them with that evidence. Step 0 is a machine-heavy
  job, so it runs in the machine queue, never alongside a study.

## Orchestrator decisions (rev 2 re-review, 2026-10-08)

- Split into three PRs, in order:
  - RM39a1, resilience only. Every error is still fatal. It covers B5 memory sizing (calibrate in
    a forked child, read private memory from /proc/self/smaps_rollup, calibrate on the heaviest
    scenario per M9), dynamic scheduling, per-fit start markers, the killed-worker retry loop that
    lowers concurrency (M10), checkpoints and resume (M7, M8 keying and liveness), the int32-safe
    seeds (m1), and the step-0 determinism check by an empirical .Random.seed probe per runner
    (M5).
  - RM39a2, failure recording and summary accounting.
  - RM39b, the Python phase.
- B4: classify by stage, not by namespace, for every runner. An error raised while inside the
  declared comparator-fit stage is recordable. Every other error is fatal. The runner wraps the
  comparator call in a `study_stage` helper, which the harness provides; the in-place runners
  carry a byte-identical copy that the drift test checks. A bug inside the stage, such as a bad
  learner name, fails every replicate, so the 20-replicate systematic stop and the declared
  failure bound catch it. Document that limit. The tmle3 family and the ctmle runners get the
  helper and ledger rows. This lands in RM39a2.
- M1: add the reference-side worst case for the calibration-excess leg to the candidate set, with
  a mutation control.
- M2: red_cells.py must recompute verdicts including the failure accounting, not raise on it.
- M3: give every study hook a failure-accounting rule. A missing row is a failure and never a
  pass.
- M4: the drift test compares each shared function's text byte for byte.
- M6 and M7: resolve them as the review proposes.
- Fold Q-b, Q-c and Q-e into the plan body (m9), and fix all the minors.
