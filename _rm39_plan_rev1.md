# RM39 plan: keep a study run alive through a failed replicate (rev 1)

Row: remediation priority 0.1, tier b, details `#rm39-keep-a-study-run-alive-through-a-failed-replicate`
(`docs/roadmap.md` on `agent/beta-rrunner` at `71cb1202`, PR #272, roadmap-only, NOT merged).
User request (verbatim): "Add to the roadmap a top priority fix to the R phase and R runner so we
don't have problems like this anymore (Re losing a replicate)".
Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rrunner`, branch `agent/beta-rrunner`,
from `origin/main` at `5149315d` (PR #270). Own venv `.venv` (3.13, `-e .[dev,docs]`).

Local helper (not committed): `_rrunner_failed_scan.py` (the artifact scan of section 6).

---

## 1. What ships today (verified 2026-10-07)

### 1.1 Reference phase (R and the zEpid Python comparator)

| where | behavior |
| --- | --- |
| `tests/canonical/study_harness.R:55-82` `study_fitter` | tryCatch per replicate -> `study_error` object (index, label, message). Does not raise in the worker |
| `study_harness.R:94-114` `study_refuse_failures` | `stop()` on ANY `study_error`, all messages joined |
| `study_harness.R:116-174` `study_stream` | chunked read; `mclapply` per chunk (:165); `study_refuse_failures(batch)` after each chunk (:166) -> first failing chunk kills the phase; finished batches only in memory (:167) |
| `study_harness.R:176-205` `study_collect` | refuses killed workers (non-data-frame, :182-190), any `study_error` (:192), short replicate count (:195-199); ONE `write.csv` at :201 |
| runners sourcing the harness (`mclapply` + `study_fitter` + `study_collect`) | ltmle family (5), tmle3 family (5), drtmle_composite/mar/mar_multi_arm/stratified, multi_arm_* (3), tmle_cde/weighted/learned_weighted/mar/mar_attributable/mar_natural_course(_cvtmle)/mar_arm_indexed_cvtmle |
| runners using `study_stream` | lmtp_ltmle, lmtp_ltmle_msm, lmtp_ltmle_survival, lmtp_ltmle_competing (`chunk_lines=512000`), lmtp_clustered_ltmle, lmtp_clustered_tmle, weighted_lmtp_ltmle, lmtp_regimes, lmtp_shift, stochastic_regimes, npcausal_incremental, npcausal_stratified_incremental. These are the longest runs |
| runners OUTSIDE the harness | `ctmle3_oat/run_ctmle3_oat.R` (tryCatch re-raises :84; `try-error` stop :95-96; COPY'd into image, Dockerfile :21/:23), `ctmle_selector/run_ctmle.R` (re-raise :101, stop :115-116, in-worker `set.seed(7919*match(scenario)+replicate+1)` :100; COPY'd, Dockerfile :13/:15), `drtmle/run_drtmle.R` (no tryCatch; stop on non-data-frame :121-122), `zepid_cvtmle/run_zepid_cvtmle.py` (`ProcessPoolExecutor.map` :127-128; first exception propagates) |
| runner-level warning->error | `ltmle_few_cluster/run_study.R:35` `withCallingHandlers` turns every ltmle warning into an error. Under RM39 that becomes a failure record, not a phase stop. Keep it (it is the study's declared semantics), but note it can raise the failure rate |
| `tests/canonical/regenerate.py:93-135` `Reference.run` | `docker build` and `docker run ... check=True`; mounts scratch at `/work`, repo root at `/fixture:ro` for mounted runners; stdout not captured; no retry |
| `regenerate.py:264-279` `_reference_rows` | reuses `reference-results.csv` from `--cache` only if it holds every replicate and the n; otherwise raises "incompatible replications" (no partial resume). Without `--cache` the scratch is a `TemporaryDirectory` (:354-356) and a crash loses everything |
| seeds | samples are drawn in Python (`tests/studies/evidence/seeds.py:26 replicate_seed(record, scenario, replicate)`); most R runners consume no randomness. Seeded-in-worker runners: ctmle_selector, stochastic_regimes (`20260902+replicate`), npcausal (`10000*replicate+7`, + stratum). `lmtp_competing_adapter.R:97` sets and restores a fixed seed |

### 1.2 Python phase

| where | behavior |
| --- | --- |
| 65 `draw_and_fit` modules under `tests/studies/` | fits mapped with `cleverly.utils.parallel.map_parallel` (joblib). One exception propagates and kills the phase; `python-rows.csv.gz` is written only at the end (`regenerate.py:236-240`) |
| property studies via `run_cells` (`tests/studies/evidence/properties.py:224-285`) | `CoverageStudy` (`src/cleverly/validation/simulation.py:118 ReplicationFailure`, `:762 except Exception`) records failures; `failed_replicates = result.n_failed` travels on every row |
| hand-rolled property loops (`replicate_row`/`control_row`, `properties.py:320-409`) | hard-code `failed_replicates=0`; a raise kills the phase. 9 property modules have a local `except` (clustered_few_cluster, crossfit_longitudinal_msm, few_cluster_crossfit, longitudinal_mtp, point_survival(_crossfit,_policies), policy_point_mtp, stochastic_categorical_ltmle) -- audit each: some catch narrow errors only |

### 1.3 Summary

| where | behavior |
| --- | --- |
| `tests/studies/evidence/schema.py:112 validate_replicates` | refuses non-finite estimates/SEs, and any (implementation, scenario, estimand) cell whose row count != `record.replicates` |
| `tests/studies/evidence/pairing.py:43 paired_wide` | pivot on replicate; drops incomplete pairs but raises if `dropped > tolerated_drops` (default 0; only a unit test passes 1) |
| `tests/studies/evidence/comparison.py:209, :304` | the two `paired_wide` callers (bounds; mean difference). `equivalence.csv` already has `paired_replicates` and `dropped_replications` columns |
| `tests/studies/evidence/properties.py:471 require_complete` | refuses any property cell with `failed_replicates>0` or `len != requested`; docstring argues a lost replicate makes a bias claim easier |
| precedent | `tests/studies/canonical_full_refit_bootstrap.py:61 FAILED_REPLICATE_CAP = 0.01`, `full_refit_bootstrap_properties.py:358-386`: a declared cap; above it the positive cell publishes `bootstrap_conditional` and fails. Reuse that shape |
| policy text | `docs/development/method-benchmarking.md:30-31` ("Fail the run on a dropped or unsuccessful replication") and `:229-237` (`reporting` "does not permit missing replications"; "run ... the declared study without permitting failed replications") |

---

## 2. Design

### (a) Per-replicate isolation (R)

1. `study_harness.R`: replace the `stop()` path with records. New internal `study_failure(label, key, message, stage)` returning a one-row data frame with columns
   `implementation, scenario, replicate, stage, kind, message, r_seed` (`r_seed` NA unless the runner reports one; `kind` in `error` / `killed`). The Python side joins `sample_seed` from `replicate_seed(record, scenario, replicate)` -- no need to ship seeds into R.
2. `study_fitter`/`study_stream` keep their tryCatch; they no longer call `study_refuse_failures`. A `study_error` becomes a failure record. Add `warning=` NOT caught (warnings remain warnings unless the runner promotes them, as ltmle_few_cluster does).
3. Killed workers (non-data-frame, non-`study_error`, e.g. OOM fork kill): NOT recorded as failures. They are transient by nature. The phase writes everything else, writes a `reference-incomplete.json` naming the missing keys, and exits with a distinct status (e.g. 3). `regenerate.py` maps exit 3 to "resume with the same `--cache`" and stops. A resume refits only those keys. This keeps a container hiccup from becoming a counted failure, and keeps a deterministic error from being retried forever.
4. Systematic-failure stop: if the first `STUDY_SYSTEMATIC_PREFIX = 20` replicates of a (scenario) cell ALL fail (in key order, evaluated as results arrive), stop the phase with the messages. Rationale: a configuration or image defect, not a draw. Open question Q2 on the number.
5. `study_collect(results, expected, output, versions, key, na)` keeps its signature (so most runners do not change bytes). It writes the success rows exactly as today (same `rbind` order, same `write.csv` arguments), plus `<output-stem>.failures.csv` ONLY when at least one failure exists. Replicate-count check becomes `successes + failures + incomplete == expected`, with the incomplete branch as in 3.
6. Move the four outside runners onto the harness:
   - `run_ctmle3_oat.R`, `run_ctmle.R`: source `/fixture/study_harness.R`; switch their Dockerfile from `COPY` + baked ENTRYPOINT to the mounted-runner path (`mount_runner=True` in the study's `Reference`). `run_ctmle.R` keeps its in-worker seed and reports it as `r_seed`.
   - `run_drtmle.R`: source the harness, `study_fitter` + `study_collect`.
   - `run_zepid_cvtmle.py`: Python equivalent (shared helper of (d)), wrap `_fit_one`, write the same failure CSV.

### (b) Resumable reference phase

1. Checkpoint directory `/work/checkpoint/` (inside the `--cache` scratch). Each worker, after its replicate finishes, writes `<scenario>__<replicate>.rds` (success data frame or failure record) via `saveRDS` to a temp name then `file.rename` (atomic on one filesystem). RDS, not CSV: exact doubles, so the final `write.csv` sees the same values whether they came from memory or a checkpoint.
2. `checkpoint/_meta.json` written at phase start: sha256 of the runner, the harness, every sourced adapter, the Dockerfile, the image ID (`docker image inspect` from Python, passed via env `CLEVERLY_REFERENCE_IMAGE`), the samples file and the truth file, plus `expected` and the key list. A resume compares; any difference -> refuse with the differing names (stale checkpoint). The R side reads the hashes Python passes in an env/JSON file -- R needs only `digest`-free comparison of strings, so Python computes all hashes.
3. On start, list completed keys; fit only the rest. `study_stream` skips completed replicates while reading chunks (still reads the file; fitting is the cost).
4. Final assembly ALWAYS goes through the checkpoints, in the canonical key order (the order `split()` produced for `mclapply` runners; file order for `study_stream`). An uninterrupted run and a resumed run then share one code path -> byte-identical by construction; the resume test proves it.
5. `regenerate.py`: declared runs always get a persistent scratch (default `--cache` under the study's run directory or `%LOCALAPPDATA%`/`.cache/cleverly-runs/<slug>/<declaration-commit>`); `_reference_rows` no longer refuses a partial cache -- it re-invokes `Reference.run`, which resumes. `reference-results.csv` is written only when complete.
6. Randomness audit: a resume is bit-identical only if each replicate's result depends on its own inputs alone. Seeded-in-worker runners satisfy this. Runners with no seed must not consume RNG (harness header asserts this today). Add a fast-tier static check: every runner that calls a known RNG-consuming function (`sample`, `runif`, `rnorm`, `SuperLearner`, `cv.glmnet`, `lmtp_*` with `folds` unset...) either seeds inside the worker or is listed with a reason. Open question Q5 on how strict.

### (c) Declared failure accounting in the summary

1. `StudyRecord` gains `failure_bound: Mapping[str, float]` (implementation -> max failure share), default empty == 0 for every implementation. Validate 0 <= b < 0.05 (Q3). Declared in the study module before the run (the declaration commit), like margins. Property cells: `PropertyCell.failure_bound` default 0, same rule.
2. Failure count gate (deterministic, not an estimate): a cell passes the accounting only if `failed <= floor(bound * requested)` for each implementation. With the default 0, any failure turns the cell red (no longer a refusal), and the red-cell rule routes it. Existing studies: nothing moves (no failures).
3. Schema:
   - `replicates.csv.gz` stays success-only, same columns (`REPLICATE_COLUMNS`).
   - New artifact `failures.csv` (columns `implementation, scenario, estimand, replicate, sample_seed, r_seed, stage, kind, message`), written ONLY when non-empty. The fast tier requires it whenever a cell's success count is below `record.replicates`, and requires `successes + failures == replicates` exactly per (implementation, scenario, estimand). Absence == zero failures, so no committed manifest gains an artifact and no study needs regenerating.
   - `summary.csv` already has `replicates` (= successes used). `equivalence.csv` already has `paired_replicates` and `dropped_replications`. Keep these schemas. Put the failure counts/rates and the gate result per cell in `failures.csv`'s companion `failure-accounting.csv` (written only when failures exist) and fold the gate into `passed`. Q4: whether to instead add columns (that is a published-schema change -> result-determining -> regenerate all studies; recommend NOT).
4. `validate_replicates`: replace the exact count check with `successes + recorded failures == replicates`; non-finite estimates remain a refusal UNLESS the runner converted them into a failure record (an R fit that returns NaN must be recorded as a failure with `stage="non-finite"`; the harness checks finiteness of `estimate`, `std_error` before checkpointing).
5. `paired_wide`: replace `tolerated_drops` with the declared accounting: inner join on replicates where both succeeded; `dropped` == union of failures; the gate is (2). Remove `tolerated_drops` (no compat).
6. `require_complete` -> `require_accounted`: same consistency checks, failures allowed up to the bound; the replicate-id check becomes "success ids + failure ids == 0..requested-1 exactly once".
7. No gain from a failure (conservative, explained in the roadmap):
   - Indicator rates (coverage, rejection, simultaneous coverage): impute each failed replicate as the outcome AGAINST the cell's claim. Direction from role and family: positive coverage cell -> not covered; type-I cell -> rejected; power cell -> not rejected; a control cell that must FAIL its rule -> imputed in the direction that helps the rule pass (i.e. against the control's required failure: e.g. an invalid-inference control expected to under-cover -> covered). Implement as a per-family table in `property_verdicts.py` beside the existing family rules; a family with no declared direction refuses a nonzero failure count.
   - Continuous statistics (bias interval, SE ratio, RMSE ratio, paired mean difference, efficiency, spread slope): compute on complete pairs AND under the two range-bounded extreme imputations (each failed replicate set to the cell's observed min, then max, of the surviving values; for paired cells the failed side takes the extreme and the surviving side keeps its value). The cell passes only if all three pass. Cheap: the bootstrap reruns twice only for cells with failures.
   - Informative-failure witness (report, not gate): for a paired cell, compare the surviving implementation's error (and coverage) on the other side's failed replicates against its non-failed replicates (Mann-Whitney / Fisher exact), written to `failure-accounting.csv`.
   - Why not "test independence" as the gate: the failed side's outcome is unobserved, and with a bound of a few failures the test has no power. Conservative imputation needs no assumption; the bound limits the range-bounded case's blind spot (a failure whose value lies outside the observed range).
8. Docs: rewrite `method-benchmarking.md` lines 30-31 and 229-237 to the declared-bound rule; `testing-strategy.md` gains the resume command; `docs/technical-reference/method-evidence/how-to-read.md` names `failures.csv` (check what that page promises). Prose ledger.

### (d) Python phase and Python comparator

1. New shared helper `tests/studies/evidence/replication.py`:
   `fit_replicates(keys, fit_one, *, n_jobs, checkpoint_dir, implementation) -> (rows, failures)`. Wraps each call in `try/except Exception`, re-raises `cleverly.exceptions.CapabilityError` (a design defect), `KeyboardInterrupt`, and programming errors `TypeError`, `AttributeError`, `NameError` (Q6). Writes per-replicate parquet/pickle checkpoints (exact floats) under the cache. Applies the same systematic-prefix stop.
2. Migrate the `draw_and_fit` modules to it (Python module hashes are not gated; result-neutral if the same fits run in the same key order with the same seeds -> `python-rows.csv.gz` byte-identical; verify on two studies by `--skip-reference` smoke at small replicate counts against a run on `main`).
3. Hand-rolled property loops: route through `fit_replicates`; `replicate_row`/`control_row` take `failed` instead of hard-coding 0. `run_cells` keeps `CoverageStudy` (already isolates) and gains the checkpoint.
4. `run_zepid_cvtmle.py` uses the helper.
5. Blast radius: ~65 + ~40 modules. Phase it: (d1) helper + `run_cells` + the shared longitudinal/point `common.draw_and_fit` drivers (most studies route through a few common drivers -- count before starting); (d2) the remaining hand-rolled modules. Both in this row.

### (e) Provenance

| source | change | recorded hashes | action |
| --- | --- | --- | --- |
| `tests/canonical/study_harness.R` | (a)+(b) | ONE recorded hash `63defdd8...9878`, in 45 manifests (49 occurrences) | one provenance-revisions row, result-neutral: for a run with no failure and no interruption the harness writes the same `write.csv` bytes in the same row order; the new branches (failure record, checkpoint read) never execute for a committed study (section 6) |
| `run_ctmle3_oat.R`, `run_ctmle.R`, `run_drtmle.R` | move onto the harness | recorded in 3 manifests; one row per distinct recorded hash (count at implementation) | result-neutral: same fit calls, same output columns/order; byte-identity witness on a small fixture run of the old vs new runner in the pinned image |
| `ctmle3_oat/Dockerfile`, `ctmle_selector/Dockerfile` | `COPY`+ENTRYPOINT -> mounted runner | one row each | result-neutral: "a script moved from an image into a mount" (method-benchmarking.md:280 names this case). Base digest and package pins unchanged |
| any runner whose call into the harness changes | prefer NO call-site change (keep `study_collect` signature) | -- | keep at zero |
| `zepid_cvtmle/run_zepid_cvtmle.py` | wrap `_fit_one` with the shared isolation | gated: `zepid_cvtmle/manifest.json:97` records `52208a9c...bdb` | one row, result-neutral, with a byte-identity witness on a tiny fixture run in its image |
| Python modules | not gated | -- | no row (AGENT-BRIEF provenance clarification) |

Each judgement must be falsifiable: name the byte-identity witness test. Do not rewrite any recorded hash. No study regeneration.

### (f) Tests

New fixture `tests/canonical/harness_fixture/` (tiny deterministic runner `run_fixture.R` sourcing the harness; ~12 replicates; one replicate raises on a declared key via an env var `CLEVERLY_FIXTURE_FAIL=3`; an env var `CLEVERLY_HARNESS_STOP_AFTER=k` makes the harness exit after k checkpoints to simulate a crash). Runs in an existing pinned image (tmle3 or ltmle image; no new container). Driver `python -m tests.canonical.harness_fixture.smoke` writes committed outputs + a small manifest with sha256s. The fast tier reads the committed outputs (no R in CI/fast tier).

| test | where | asserts |
| --- | --- | --- |
| failing replicate | smoke + `tests/unit/test_study_harness_failures.py` | exit 0, 11 success rows, 1 failure record with message, scenario, replicate, stage; summary accounting reports 1 failure; with bound 0 the cell is red (not a refusal) |
| bound mutation control | fast tier, synthetic rows | `failed == floor(bound*requested)` passes; `+1` turns red. Also a mutation that removes the gate (monkeypatch accounting to ignore failures) must make the test fail |
| no gain from a failure | fast tier, synthetic | a cell whose survivors pass coverage but whose failures sit on misses: worst-case imputation fails it; a bias cell whose survivors pass but range-extreme imputation pushes it out: fails. Witness that the imputation direction for a control cell is reversed (nonzero witness: a control that "passes its required failure" only through favorable imputation must not) |
| resume bit-identity | smoke | run with `STOP_AFTER=5`, exit status "incomplete", resume, sha256(output) == sha256(uninterrupted output); also for `study_stream` (chunk boundary crossing) and an in-worker-seeded runner shape |
| complete-run byte identity | smoke | old harness (git blob `63defdd8...`, read from git) vs new harness on the fixture without failures -> identical bytes. This is the witness for the provenance judgement |
| stale checkpoint | smoke + fast | changed runner hash in `_meta.json` -> refuse naming the source |
| killed worker | smoke | a fixture replicate that calls `quit(status=137)`/`tools::pskill` in the fork -> phase reports incomplete (exit 3), no failure record; resume completes |
| systematic stop | fast (Python helper) + smoke | first 20 all fail -> stop with messages |
| Python helper | fast | `fit_replicates` records an exception, re-raises `CapabilityError`, checkpoints and resumes bit-identically (pickle of floats) |
| validate_replicates / paired_wide / require_accounted | fast | counts reconcile with `failures.csv`; missing `failures.csv` with short cells refuses; success+failure ids must be exactly 0..R-1 |
| existing artifacts | fast (existing `test_method_evidence.py`) | all committed studies still validate and recompute byte-identically |

Mutation proofs: in-test monkeypatch only; no source mutation of the harness on disk without a hash-verified backup; one mutation process at a time.

---

## 3. Files to change

- R: `tests/canonical/study_harness.R`; `ctmle3_oat/run_ctmle3_oat.R` + `Dockerfile`; `ctmle_selector/run_ctmle.R` + `Dockerfile`; `drtmle/run_drtmle.R`; new `tests/canonical/harness_fixture/{run_fixture.R, smoke.py, outputs...}`.
- Python harness: `tests/canonical/regenerate.py` (`Reference.run` exit-code handling, image ID/hash env, persistent scratch, `_reference_rows` resume), `tests/canonical/declared_run.py` (cache default), study `Reference(mount_runner=True)` for the two ctmle studies; `tests/canonical/zepid_cvtmle/run_zepid_cvtmle.py`.
- Evidence framework: `registry.py` (`failure_bound`), `schema.py` (`validate_replicates`, failures schema), `pairing.py` (`paired_wide`), `comparison.py`, `properties.py` (`run_cells`, `require_accounted`, row builders), `property_verdicts.py` (imputation directions), `manifest.py` (record `failures.csv`/`failure-accounting.csv` when present), new `replication.py`; the `draw_and_fit` modules.
- Tests: new `tests/unit/test_study_harness_failures.py`, `test_failure_accounting.py`, `test_replication_checkpoint.py`; update `test_evidence_framework.py` (`tolerated_drops` test), `test_evidence_property_helpers.py`, `test_study_provenance.py` if the module list rule needs `replication.py` (it is framework -> excluded).
- Docs: `docs/development/method-benchmarking.md`, `docs/development/testing-strategy.md`, possibly `how-to-read.md`; `tests/canonical/provenance-revisions.md`; `docs/roadmap.md` (RM39 leaves the file on delivery; queue back to "no open row"; tier b back to "no open row"); prose ledger.

## 4. Study re-runs

None. Every committed study has zero failures, so no verdict can move, and every gated hash change is declared result-neutral with a byte-identity witness. If the implementer finds a study that would be affected (e.g. a summary recomputation in the fast tier changes bytes), STOP and report -- that means the accounting change touched a zero-failure path.

## 5. Ordered checklist

0. Merge PR #272 (roadmap) first or carry the row in this branch.
1. Python framework (c): registry, schema, pairing, properties, verdict directions, accounting artifact; fast tests with synthetic rows (incl. mutation controls). Confirm `test_method_evidence.py` byte-identical recompute on all committed studies.
2. Python helper (d) + `run_cells` checkpoint + common drivers; smoke two studies at tiny counts for byte identity of `python-rows.csv.gz` vs main.
3. R harness (a)+(b), fixture runner, smoke driver; run smoke in the pinned image (small, < 4 GB, one process); commit outputs as LF.
4. Move the four outside runners; Dockerfile mounts; byte-identity smokes per runner on a tiny fixture.
5. `regenerate.py` resume/exit-code/persistent cache.
6. Provenance rows; `git ls-files --eol` on every added file.
7. Docs + prose ledger; ruff, mypy, fast suite, `nox -s docs`.
8. Remove RM39 from the roadmap; restore "no open row".

## 6. Verified claim: no committed artifact has a failed replicate

`_rrunner_failed_scan.py` over `tests/canonical/*/` at `5149315d`:
- 60 `properties.csv` and 61 `property-replicates.csv.gz` carry `failed_replicates`; every value is 0.
- No property cell has fewer rows than `requested_replicates`.
- 62 manifests; the only nonzero fail/error counter is the configuration constant `full_refit_bootstrap: failed_replicate_cap=0.01`.
- R tables: `study_collect` refuses short tables, and `tests/unit/test_method_evidence.py:248-251` runs `validate_replicates` (exact count) on every committed `replicates.csv.gz`.

## 7. Risks

- **Bind-mount atomic rename** on Docker Desktop for Windows (`/work` is a Windows path through WSL2): `file.rename` atomicity is likely but not guaranteed; a torn checkpoint must be detected (read-back validation of each RDS on resume; delete and refit unreadable ones).
- **Fork + file writes**: `mclapply` workers writing checkpoints concurrently -- one file per replicate avoids contention; directory listing cost at 10^4 files is fine.
- **Hidden RNG consumption** breaks resume identity for a runner that does not seed per replicate (learners with internal CV, `lmtp` folds). The randomness audit and the in-worker-seeded resume test must cover it; if a runner cannot be made per-replicate deterministic, it must refuse resume (full rerun) rather than claim identity.
- **Worst-case imputation cost/complexity**: per-family direction table must exist for every family; families without one refuse a nonzero failure count (safe default).
- **Turning "refuse" into "red"** for bound 0: a run that previously aborted now publishes a red cell. That is the intent (visible, routed), but the red-cell ledger and owner table must accept such a cell -> it needs an owner row like any red cell. Confirm with orchestrator (Q1).
- **Python helper catching too much**: catching `Exception` can hide a code defect as "failures". The systematic-prefix stop and the bound cover most of this; the re-raise list covers obvious programming errors.
- **Blast radius of (d)**: ~100 Python modules. Not gated, but must stay byte-identical; do it through shared drivers where possible.
- **Disk**: checkpoints for the largest studies (lmtp, 10^4 replicates) -- RDS of one small data frame each, a few MB total. Fine.

## 8. Open questions for the orchestrator

- Q1. Default bound 0 turns a failure into a red cell rather than a refusal. Should a declared (gated) study instead keep refusing at bound 0, and only studies that declare a positive bound get the red-cell route? (Plan recommends red cell: the run is not lost, and the red-cell rule decides.)
- Q2. Systematic-failure prefix: 20 consecutive initial failures per cell? Or a share after N?
- Q3. Upper limit on a declared bound (plan: < 0.05; typical declaration 0.01, matching `FAILED_REPLICATE_CAP`). Should new studies declare a positive bound by default?
- Q4. Accounting in separate conditional artifacts (`failures.csv`, `failure-accounting.csv`) vs. new columns in `summary.csv`/`properties.csv`/`equivalence.csv` (a published-schema change, which would make every study stale). Plan recommends separate artifacts.
- Q5. Strictness of the randomness audit for resume identity (static list vs. a per-runner resume smoke).
- Q6. Exact re-raise list in the Python helper (`CapabilityError`, `TypeError`, `AttributeError`, `NameError`, `KeyError`?). `KeyError` can be a genuine data edge case.
- Q7. Killed workers: never counted as failures (plan), or counted after one automatic retry?
- Q8. Should RM39 also give `regenerate.py` an automatic resume loop (retry the container N times on exit 3), or leave resume to the operator?
- Q9. Sequencing: RM39 is ahead of X15/X17, which are mid-flight (X15 studies running). Implement RM39 now in parallel on its own branch (no heavy CPU needed except smokes), and merge it before X15's PR, or after?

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
