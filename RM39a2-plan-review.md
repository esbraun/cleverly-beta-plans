# RM39a2 plan review (rev 1 of `RM39a2-plan.md`)

Reviewer: plan-review subagent, 2026-10-11. Code read at `origin/main` `f1840adc` in
`/home/claude/cleverly-tmle` (read-only). No R or Docker was run. One light Python probe was run
(`canonical_cde_tmle.draw_and_fit(replicates=1, n=200)`, and the same for three other studies) to
confirm sample columns.

**Verdict: revise before implementation.** Three blockers: the declared-run copy step drops the
new files (B1), the calibration-excess candidate set is narrower than binding M1 and can let a
reference failure buy a pass (B2), and the record format cannot carry `tmle_cde`'s scenarios, the
plan's own worked example (B3). Nine majors, most with small concrete fixes. The R handler choice
(exiting `tryCatch`) is sound, but its stated rationale is wrong (m8).

---

## Blockers

### B1. A declared run never publishes `failures.csv` or `failure-accounting.csv`

- Evidence: `tests/canonical/declared_run.py:89` copies exactly
  `(*ARTIFACT_NAMES, *study.STUDY.extra_artifacts, *RECORD_FILES)` from the scratch `--output`
  into the study directory (`:107-110`). The plan keeps `ARTIFACT_NAMES` unchanged and says
  "`declared_run.py`: no change" (plan section 3, last two bullets). Every publishing run of a
  registered study is a declared run.
- Failure: a declared run with one failure writes both files into `output`, and
  `write_manifest` hashes them. `publish_run` copies the manifest but not the two files. The
  committed `manifest.json` then names two files that do not exist beside it.
  `test_method_evidence.py:186-197` (`test_the_manifest_hashes_every_published_result`) reads
  each hashed file and fails, and the reconciliation in the fast tier (plan 9, "existing")
  cannot read `failures.csv`, so a short cell refuses. The plan's own tests never exercise
  `publish_run` with a failure, so CI on the a2 PR stays green and the first real failure in a
  later study breaks its publication.
- Second half: `_regenerate` writes into `out`, which is the study directory itself for a plain
  `regenerate` run (`regenerate.py:722`, default `--output here`). A stale `failures.csv` or
  `failure-accounting.csv` from an earlier run survives a clean rerun. The manifest no longer
  hashes it, but a test that "reads `failures.csv` when present" reads it.
- Fix: (a) `_regenerate` deletes both optional files from `out` before it writes anything;
  (b) `publish_run` copies each optional file that exists in `output`, and deletes it from
  `here` when it does not; (c) define one tuple `OPTIONAL_ARTIFACT_NAMES` in `regenerate.py`
  and use it in the driver, `publish_run`, the manifest test and `test_declared_run.py`; (d) add
  `test_declared_run.py` cases: a run with a failure copies both files, and a clean rerun over
  a directory holding stale ones removes them.

### B2. The calibration-excess candidates do not span the attainable reference ratio range (binding M1)

- Evidence: plan 4.4, row "paired row, calibration excess (M1)": the reference's failed SEs at
  each vertex split, its inference estimates **at the survivor mean only**, plus a root that
  varies one common failed SE "clipped to the survivor range". Binding M1 (RM39-plan 4.5) uses
  "the attainable reference ratio range `[r_min, r_max]` from the vertex and mean candidates",
  where the lower end needs the *estimates* at their vertex splits (largest SD), and a root
  candidate that reaches ratio 1 "or the closest attainable". The calibration statistic is
  `abs(s - 1) - abs(r - 1)` (`comparison.py:225-232`). Its worst case for the subject puts the
  reference ratio `r` as close to 1 as the range allows.
- Failure: take a reference with survivor `mean SE / SD = 1.10`, SE range [0.9, 1.3], and k = 5%
  failures. With the estimates at the survivor mean, SD shrinks by about `sqrt(0.95)`, so every a2
  candidate keeps `r` near 1.12 or above, and the clipped root cannot reach 1. Estimates at the
  extremes raise SD to about 1.18 and bring `r` to about 0.92, so `r = 1` is attainable. The a2
  set leaves `calibration_excess_upper` near -0.12 plus its Monte Carlo width. The binding set
  moves it to about 0 plus the width, which can exceed a 0.05 margin. Under a2 the cell passes,
  and under the binding rule it fails. A failure buys a pass whenever the reference's survivors
  over-state their SE. Section 12 does not list this deviation.
- Also: the SE vertex splits in the a2 set are redundant for the full-sample ratio, because the
  ratio reads the SEs only through their mean, which is linear in `j`.
- Fix: candidates = `{common failed SE in {survivor min, survivor max, root}} x {estimates at
  the survivor mean, estimates at each vertex split j = 0..k}`, and the root solves for the SE
  at the estimate configuration that brackets 1 (min-SE/max-SD below 1, or max-SE/mean-SD above
  1). This costs about `2(k + 2)` bootstraps. Mutation control (6) must include a reference with
  survivor ratio above 1 whose cell passes under the a2-rev-1 set and fails under the corrected
  set.

### B3. A frame without a `scenario` column yields a record with no scenarios; `tmle_cde` is one

- Evidence: `study_fit_group` stores `scenarios = if ("scenario" %in% names(frame))
  unique(frame$scenario) else NULL` (`study_harness.R:328-330`). The `tmle_cde` sample has no
  scenario column. The probe gave `['replicate', 'W', 'A', 'Z', 'Y', 'Delta', 'qn_z0_a0', ...]`,
  built at `tests/studies/canonical_cde_tmle.py:210-211` (only `replicate` is inserted). Its
  runner hard-codes the two scenario names inside `fit_one` (`tmle_cde/run_study.R:12-13`),
  groups by replicate (`:64`) and collects with `key = c("scenario", "replicate")` and
  `expected = 2L * length(groups)` (`:72-80`). Plan 2.5 ("a record holding scenarios `{a, b}` ...
  adds two keys") and plan 4.2 `expand` ("the estimands `record.scenarios` declares for each
  scenario in the record") both assume the record names the scenarios. RM39-plan 4.3 makes the
  same false claim.
- Failure: one `tmle_cde` failure gives a record with an empty `scenarios`. In R,
  `failed_keys` is 0 or 1 where 2 are missing, so `study_collect` refuses with the count stop and
  the run is lost. If R were patched, the Python `expand` would yield no rows and
  reconciliation would refuse. The plan's flagship example is the case it does not handle.
- Fix: (a) R: count by groups, not by record expansion. `keys_per_group = expected /
  length(ids)` must be an integer (assert it), and `observed + keys_per_group * n_failed ==
  expected`. That holds for `tmle_cde` (2) and every other runner (1). (b) The record writes
  `scenarios = "*"` when the frame has no scenario column. (c) Python `expand` maps `"*"` to every
  scenario `record.scenarios` declares. (d) Add a fixture shape "no scenario column, two output
  scenarios per group, key `c(scenario, replicate)`" to 7.1, and a Python test.

---

## Majors

### M1. A fitting failure in a calibration group still kills the run

- Evidence: `study_calibrate_group` runs `fit_one` through `study_fork` with no failure branch
  (`study_harness.R:341-361`). `study_fork` re-raises a child's error in the parent (`:143-148`).
  `_calibrate` raises on any non-zero calibration exit (`regenerate.py:522-527`). Calibration fits
  the first group of every scenario with that group's own declared seed (`:244-255`), so a
  deterministic stage failure recurs on every rerun.
- Failure: if `g000000001` (or the first group of any scenario) fails inside the stage, every
  run of the study dies in calibration. That is the X15 loss again, and it contradicts Q-f ("no
  comparator family loses a run to a single fitting failure"). The plan never mentions
  calibration.
- Fix: in calibration, catch `study_fitting_failure` in the fork, log it, and try the next group
  of the same scenario, up to 20 tries (the systematic prefix). If 20 fail, stop with the
  `systematic` message. Apply the same rule to the stream's first-chunk calibration. Add a fixture
  case `calibration_failure`.

### M2. The stage witness cannot see an adapter edit

- Evidence: `determinism.py:run(old=True)` freezes only the runner and, when `target.root ==
  CANONICAL`, the harness (`harness_fixture/determinism.py:241-259`). Every other sourced file
  comes from the working tree through `-v {target.root}:/fixture:ro` (`:249`). Plan 7.2 reuses
  this tool ("run its code and harness at the base commit").
- Failure: for the six edited adapters (`lmtp_crossfit`, `lmtp_policy`,
  `lmtp_held_survival`, `lmtp_competing`, `lmtp_point`, `ltmle_regimen`), both the "base" and the
  "head" runs mount the head adapter. The witness compares new against new. About 30 recorded
  hashes (section 6) would then cite a witness that never ran the old bytes, so their
  result-neutral judgements are unsupported.
- Fix: `stage` freezes every `.R` file in `reference.files(here)` (runner and every
  `extra_files` entry) at `--base` and mounts each one over `/fixture/<name>`. Record the sha256
  of every frozen and every head file in the `a2` row, so the row shows which bytes it compared.

### M3. Study hooks: countable hooks are left red, three MAR hooks still lose the run, and hook reds escape the red-cell ledger

- Evidence:
  - Plan 4.5 gives every hook study a `failures not accountable` row whenever a failure exists,
    and no study defines `account_failures` in a2.
  - The drtmle-family hooks are per-row and trivially countable. `canonical_drtmle.py:494-541`
    builds one `fit-diagnostics.csv` row per implementation, scenario and replicate, and
    `scientific_failures` (`:545-563`) returns the failing rows. Binding M3 (RM39-plan 4.5)
    says "each hook gate counts each failed group's missing rows as failing its audit", and
    keeps `failures not accountable` for a hook that *cannot* count rows.
  - Two MAR hooks raise on short reference rows. `canonical_mar_attributable.py:757-764` and
    `canonical_mar_natural_course.py:322-327` compare the probe's replicates with the reference's
    surviving replicates and raise `RuntimeError`. The probes run the same fits with no stage
    (`tmle_mar_natural_course/probe_scale_workaround.R:51,156-158`), so a deterministic failure
    also kills the probe.
  - `red_cells.red_rows` (`red_cells.py:597-668`) reads only truth, paired and property rows.
    Plan 4.7 adds the accounting gate to truth and paired rows only.
- Failure:
  - In `mar-attributable`, `mar-natural-course` and (for replicate 0) `stacked-mar-arm-indexed-cvtmle`,
    one reference failure still loses the run, which contradicts Q-f and Q-i.
  - In the four hook studies registered as `reporting` (`canonical_drtmle.py:111`,
    `canonical_multi_arm_drtmle.py:88`, `canonical_composite_drtmle.py:122`,
    `canonical_weighted_ltmle_crossfit.py:44`), a hook accounting-red row is printed and
    committed. `red_cells.findings` never sees it, so no owner is required. A missing
    replicate then passes the owner rule unaccounted.
- Fix:
  - Define `account_failures` for the fit-diagnostics family (a missing reference row is a
    failing score-audit row).
  - Restrict the MAR probes' expected set to `survivors ∪ failed` and skip failed replicates in
    the probe input (Python filters the samples before `reference.run`), or keep their run loss
    and say so in the docs (orchestrator question Q1).
  - Give hook accounting rows a `RedKey` kind (`accounting`, keyed by `table/leg`) so that
    `findings` requires an owner for them.

### M4. An R memory or stack exhaustion inside a stage becomes a recorded failure

- Evidence: `study_stage` converts every `error` that escapes `expr` (plan 2.1). In R, "cannot
  allocate vector of size ...", "vector memory exhausted (limit reached?)" and "C stack usage ...
  is too close to the limit" are ordinary `simpleError`s. Binding Q6 makes `MemoryError` fatal on
  the Python side. In R, a1 sizes workers by measured memory (`study_worker_plan`,
  `study_harness.R:178-201`), so under pressure, allocation errors cluster on the heaviest fits.
- Failure: an environmental failure is counted as a fitting failure and recorded, not retried.
  Because the heaviest draws are the ones dropped, the failures are informative. The bound and
  the worst case then absorb what is a machine problem.
- Fix: before it converts, `study_stage` re-raises an error as `study_fatal_error` when its
  message matches `^cannot allocate|vector memory exhausted|C stack usage|memory exhausted`.
  Better still, treat it as a kill: write no checkpoint and leave `.started`, so the a1 retry
  loop halves the workers. Add a fixture case. Orchestrator question Q2 asks which of the two.

### M5. Existing verdict invariants break, and the plan's test section does not say how

- Evidence:
  - `test_method_evidence.py:338-344` asserts `passed == bias_equivalent & coverage_valid &
    se_calibrated`. A correction that sets `passed = False` alone breaks it.
  - `:354` asserts `dropped_replications.eq(0).all()`.
  - `:355-366` asserts the paired `passed` formula and a `np.select` conclusion list that has no
    `unaccounted`.
  - `:249-251` calls `validate_replicates(rows, record=study)` with no failures, so a short cell
    refuses.
  - Plan 9 says only "`TestPublishedVerdicts` and the recompute test read `failures.csv` when
    present".
- Failure: the first committed study with a failure fails five fast tests. The likely patch,
  "read `gate_passed` from `failure-accounting.csv` and AND it in", trusts the very file it should
  check. A stale or hand-edited accounting file would then pass, because the manifest hash shows
  only what was written.
- Fix: name each assertion and its new form in plan 9. In the fast tier, recompute the
  accounting from `replicates.csv.gz` and `failures.csv`, at least the bound and the Student and
  Clopper-Pearson legs exactly, and the bootstrap legs at `rtol`, since the stream seeds make
  them deterministic. Then compare the result with `failure-accounting.csv`, and AND that
  recomputed gate into the three invariants.

### M6. The bound-0 wording invites raising the bound after a run has shown failures

- Evidence: plan 8 docs: "the bound-0 consequence (one failure is a red cell until a
  re-declared run)". Binding Q3 says the bound "is declared before the run and is never raised
  after it". The AGENT-BRIEF red-cell rule says "never buy a pass with budget or margins". Seeds
  are fixed per replicate (`regenerate.py:499-510`), so a re-run reproduces the same
  deterministic failures.
- Failure: a reader re-declares `failure_bound = 0.01` after a run showed failures and re-runs.
  The same failures recur, now within the bound, and the cell turns green. That is a margin
  bought after the result.
- Fix: the docs say that a red accounting cell follows the red-cell rule. Diagnose the failure;
  fix a genuine comparator or runner defect and re-run under a fresh declaration; or report it.
  A study whose run has shown failures may not raise its bound. A bound is declared only for a
  study that has not yet run under it. The `failure_bound` manifest test (equal when declared)
  already forces the regeneration; the docs must name the ban.

### M7. Contract assertions inside today's re-signal scope become recordable

- Evidence: `tmle3_cvtmle/run_tmle3_cvtmle.R:27-29`: `fit_cv` asserts that the task folds equal
  the supplied folds (`stopifnot`), and every `fit_cv` call sits inside the local `stage(...)`
  (`:106-135`). Plan section 5 says the tmle3 family's "local `stage(` calls become
  `study_stage(` with the same labels" while the "alignment and fold `stopifnot`s" stay outside.
  Both cannot hold. More generally, `expr` is lazy (plan 2.1), so any runner promise first forced
  inside a stage moves its stops into the recordable class. Two examples: the adapter arguments
  `learners_outcome` and `control = lmtp_control(...)` are first forced inside `cf_tmle`
  (`lmtp_policy_adapter.R:138`, called from `stochastic_categorical_ltmle_runner.R:114-127`), and
  `categorical_ltmle_runner.R:89`'s `density_ratios` (with the stops at `:50-59`) is safe only
  because the adapter first forces it at `lmtp_crossfit_adapter.R:168`, after the
  `cf_density_ratios` stage.
- Failure: a fold-contract violation, which is a harness or Python bug, is recorded. If it is
  constant, the systematic stop catches it. If it is intermittent, it counts against the bound.
- Fix: move the `stopifnot` out of `fit_cv` (split `fit_cv` into "task and fold check" outside
  and "fit" inside). State the rule: a stage expression calls only comparator functions on
  already-evaluated locals, and `force()` every adapter argument at adapter entry, outside any
  stage. Add a parity check that no runner-defined function name appears inside a
  `study_stage(` argument. The `stage-probe` truth-join case (7.3) then witnesses it.

### M8. The fixture smoke list is not sufficient for the gate it feeds

- Evidence: plan 7.1 lists ten cases. `test_harness_fixture.py` is the only CI evidence of R
  behaviour (`tests/unit/test_harness_fixture.py:1-13`). Plan 9 adds no fact assertions to it.
- Missing cases:
  1. B3 shape: no scenario column, two keys per group.
  2. A failure inside `study_stream`, with a failures file from a stream, a failure checkpoint
     resumed across a chunk boundary, and a systematic prefix that spans two chunks.
  3. M1: a calibration-group failure.
  4. The ltmle shape: a warning promoted by a calling handler *outside* the stage, raised at a
     site inside an inner `try()`. It must be fatal.
  5. "Every group failed" with fewer than 20 groups.
  6. A failure written under a runner-owned `mclapply(preschedule = TRUE)`, under a one-core
     `mclapply`, and on the solo second attempt after a kill (`attempt = 2`). These are the B7
     paths.
  7. The in-place `study_finish` path, with and without a failure. It needs a fixture variant,
     because three gated runners use it.
  8. `invalid_rows` with `NA` endpoints, which exercises R's `NA` logic (m5).
  9. A stale `<output>.failures.csv` deleted before a run.
  10. M4, if adopted.
- Fix: add these cases, and add one fact assertion per case to `test_harness_fixture.py`.

### M9. Provenance: the instruction would create duplicate ledger keys, and the plan drops the parent's per-file counts

- Evidence: `_revisions()` asserts that one `(source, recorded)` key appears once
  (`test_method_evidence.py:76-79`). The plan says "Every other edited runner and adapter: one
  row per distinct recorded hash" (plan 6). Recount at `f1840adc`, over every
  `tests/canonical/*/manifest.json` `reference_sha256`:

  | edited file | distinct recorded (manifests) | existing ledger rows | action |
  | --- | --- | --- | --- |
  | `study_harness.R` | 1: `63defdd8` (48) | 1 | update `current`, extend the judgement. No study records `8726ba2c` |
  | `ctmle3_oat/run_ctmle3_oat.R`, `ctmle_selector/run_ctmle.R`, `drtmle/run_drtmle.R` | 1 each | 1 each | update 3 |
  | `lmtp_crossfit_adapter.R` | 3: `9ec0c76f` (1), `7f5d2b66` (6), `6ea0d48d` (7) | 2 | update 2, add 1 |
  | `lmtp_competing_adapter.R` | 2: `c4f5d807` (1), `4dc2ae00` (1) | 1 | update 1, add 1 |
  | `ltmle_regimen_adapter.R` | 2: `03f1b3d2` (1), `d0edd452` (10) | 1 | update 1, add 1 |
  | `lmtp_policy_adapter.R` (4), `lmtp_held_survival_adapter.R` (1), `lmtp_point_adapter.R` (3) | 1 each | 0 | add 3 |
  | `tmle_cde/run_study.R` (`ace28808`), `tmle_learned_weighted/run_study.R` (`2ed957cb`) | 1 each | 1 each | update 2 |
  | 28 other runners with an in-file stage (section 5: tmle3 x5, multi-arm x2, drtmle-family x6, tmle x4, tmle MAR x3, ltmle x2, ife x3, npcausal x2, `point_survival_runner.R`) | 1 each | 0 | add 28 |

  Total: 34 new rows and 10 updated rows. Each updated row's judgement must cover both the
  earlier edit and the a2 edit. `lmtp_mtp_adapter.R`, `lmtp_weighted_glm_adapter.R`, both point
  adapters, `multi_arm_helpers.R` and the five root runners without an in-file stage are not
  edited and get no row.
- Also: no fast test reads `determinism.csv` (`grep determinism tests/unit` is empty). A ledger
  judgement that cites an `a2` witness row is not gated against it.
- Fix: put the table above in plan 6, and add one fast test. For every ledger row whose
  judgement cites RM39a2, a `determinism.csv` row with step `a2` names the source, verdict
  `identical`, and the head sha256 equal to the row's `current`.

---

## Minors

- **m1. The RM19 wrapper silently drops a recorded failure.**
  `tests/diagnostics/rm19_one_sided_increment/count_rounds.R:15` sets only
  `CLEVERLY_R_NO_RETRY=1`. Its count check compares round counts with the output rows (`:50-56`).
  A recorded failure writes no count and no row, so the check passes on fewer draws. Fix: a
  switch `CLEVERLY_R_NO_RECORD=1` that makes `study_stage` re-raise unchanged, set by the wrapper.
  Alternatively, the wrapper refuses when the failures file exists.
- **m2. Disposable smokes source the lmtp adapters without the harness.**
  `lmtp_crossfit/smoke.R:3`, `smoke_clustered.R:3`, `smoke_competing.R:10-11` and
  `smoke_weighted.R:3-4` source `lmtp_crossfit_adapter.R` without the harness. After a2,
  `study_stage` is undefined there. `smoke_weighted.R` is a hashed `extra_file` of
  `weighted_lmtp_ltmle`. Fix: make them source the harness, or have the adapter define a
  pass-through when `study_stage` is absent (`if (!exists("study_stage")) ...` is not drift-test
  safe, so prefer the harness source).
- **m3. `study_finish` must preserve each in-place tail's bytes and strings.**
  - `drtmle/run_drtmle.R:635`, `ctmle3_oat/run_ctmle3_oat.R:612` and
    `ctmle_selector/run_ctmle.R:629` write with `write.csv` default `na = "NA"`, unlike
    `study_collect`'s `""`.
  - `ctmle3_oat` counts rows (`5L * length(groups)`, `:610-611`), not keys.
  - `"returned no result"` must stay in `run_drtmle.R` (`test_rm19_...py:1171`).
  - A stop naming "replication" must stay within 200 characters of `stop(`
    (`test_canonical_runner_parity.py:226-235`).

  Fix: give the signature `na` and a row-or-key count, and keep the strings.
- **m4. The systematic re-check on a stream resume.** Plan 2.3 says `study_startup` re-checks
  on a resume, but in `study_stream` `study_startup` runs before any id is known
  (`study_harness.R:628-631`). Fix: the parent checks the prefix at the start of each chunk, from
  `head(c(every, ids), 20)`.
- **m5. `study_invalid` covers only part of `validate_replicates`.**
  - Plan 2.4 says it covers "the rules `validate_replicates` refuses today". It omits the
    `covered` indicator, the coverage identity, `n`, truth constancy and plausible coverage
    (`schema.py:137-206`). A row that breaks those still stops the Python step after the whole R
    phase.
  - In R, `NA > x` is `NA`, and `if (any(...))` on it errors outside the stage, which is fatal
    with a confusing message.

  Fix: correct the claim, use `isTRUE`/`which` semantics, and add the coverage-identity rule, so
  that a row that fails it is recorded and does not wait for the Python step.
- **m6. Studies whose truth varies by replicate.** For a study with
  `truth_varies_by_replicate`, the SE-ratio spread is the error, not the inference estimate
  (`performance.py:174-182`). The candidates must impute errors there. Plan 4.4 says "inference
  estimates".
- **m7. Descriptive paired columns mix replicate sets.**
  `rmse_ratio`, `coverage_difference`, `se_ratio_difference`, `subject_calibration_excess` and
  the two screens come from per-implementation `summaries` (`comparison.py:316-330`). With a
  reference failure, the subject uses R rows and the reference uses R - k. Fix: compute them on
  the complete pairs, or document the difference in `how-to-read.md`.
- **m8. Docs and rationale.**
  - Plan 2.1 and section 12 justify the exiting handler by saying that "a calling handler
    would fire on an error an inner `try()` then handles". In R, the handler stack is searched
    from the innermost entry, and an inner exiting handler (`try`) ends the search. An outer
    calling handler is never called for that error. The choice is still right (both forms
    behave the same for escaped and re-signalled errors), but the docs must not repeat the wrong
    reason.
  - Also update `method-benchmarking.md:236-240` ("without permitting failed replications", and
    the artifact list), not only `:30-31` and `:231-234`.
- **m9. The point adapters.** Plan 2.6 says the point-adapter pair "takes the stage with
  identical text". Section 5 and the inventory (A9, A10) say they hold no comparator call and
  take no stage. Delete the 2.6 paragraph.
- **m10. Line references in plan section 1.** The drtmle tail is `run_drtmle.R:615-638`, not
  `:536-552`. `validate_replicates` starts at `schema.py:111`.
- **m11. Q-i "with a test".** Q-i requires a test that `ltmle_few_cluster`'s promoted warnings
  stay fatal. The plan offers only the generic `stage_fatal_class`. Fix: a parity check that
  every `withCallingHandlers(..., warning = ...)` promotion in a comparator file
  (`ltmle_regimen_adapter.R:82-90`, `ltmle_few_cluster/run_study.R:35-53`) calls
  `study_fatal_error`, plus M8 case 4.
- **m12. `failures.csv` content.**
  - Replace `\r` as well as `\n` in `message` and `call`.
  - Paths, PIDs or temp names in messages make the file non-reproducible across reruns. That is
    acceptable, but say so.
  - `--skip-reference` must parse the `;`-joined `replicates` (always one value, by
    `study_seed_for`, `study_harness.R:243-246`; assert it).
- **m13. Cell counts in claims and documents.**
  - `claims.py:117` publishes `replicates` as `record.replicates`, the requested count. A
    document that quotes it for the reference overstates the number of fits.
  - `_score_audit_aggregates` (`claims.py:150-175`) assumes "both sides audit the identical
    replications".

  Fix: add `reference_failures` and `failure_rate` aggregates, and route documents to them.
- **m14. The stage-probe design (7.3).**
  - A `glm.fit` raise inside SuperLearner, `sl3` or `origami` is often absorbed by the
    package's own `try()`, and the fit completes with other numbers.
  - In the ltmle runners, the absorbing package's warning is promoted to `study_fatal_error`, so
    the probe reads "fatal" for a runner that records.
  - The probe needs three outcomes (`recorded`, `fatal`, `absorbed`) and a positive control (the
    trace's hit count for the chosen group is printed, so "not reached" is distinct from
    "absorbed").
  - `R_PROFILE_USER` is read by `Rscript` (no image passes `--vanilla`; the ENTRYPOINTs at
    `ctmle3_oat/Dockerfile:23`, `ctmle_selector/Dockerfile:15` are plain `Rscript /opt/...`), but
    the user profile runs before the default packages attach. Use `trace("glm.fit",
    where = asNamespace("stats"), print = FALSE, ...)`, not a bare `trace(glm.fit)`.
  - The truth-cut case must assert the truth-join message. For a stream runner, `expected` comes
    from the truth file (`categorical_ltmle_runner.R:163`), so a cut truth file also moves the
    count.
  - Likely "not reached" targets: npcausal (`sl.lib = "SL.glm.interaction"` inside SuperLearner,
    `npcausal_incremental/run_study.R:70`) and ltmle if `speedglm` is present. Prefer two traces
    per runner: the comparator's entry function (must record) and the deep `glm.fit` (records or
    absorbs).
- **m15. A cell with no survivors disappears.** With fewer than 20 groups per scenario (smoke
  runs), every group of a scenario can fail without a systematic stop. `summarize` and
  `independent_performance_tests` then publish no row for that reference cell. Reconciliation
  passes (0 + R = R), and the accounting row points at a missing cell. Fix: refuse, or publish a
  row with `NaN` endpoints and `passed = False`.
- **m16. Branch name.** The branch `claude/project-thread-39zuwu` differs from AGENT-BRIEF and
  RM39-plan (`agent/beta-rm39a2`). This is fine for a2, which makes no declared run, but record it
  in the PR body.

## Notes

- **n1.** Candidate bootstraps take independent streams (`"failure-accounting"` plus the
  candidate index). The maximum over k + 2 noisy bounds is biased toward failing. That is
  conservative and buys no pass. Common random numbers (one seed for all candidates) would make
  the enumeration monotone and cheaper to audit.
- **n2.** A comparator's own `mclapply` grandchild killed by the OOM killer returns `NULL` with a
  warning. The downstream error is recorded, or in the ltmle families promoted and made fatal. No
  runner is flagged as forking internally today (RM39-plan n17), so this is a note for M4's
  docs.
- **n3.** `declaration_hash` moves for every record (plan 4.1). Any declared run in flight at
  merge loses its checkpoints. Say so in the PR body.
- **n4.** In a2 the subject's values at the reference-failed replicates are known. State that the
  RMSE, coverage and calibration candidates restore the subject's real rows (full R) and impute
  only the reference. The similarity leg imputes the differences, per binding B2.
- **n5.** Contract stops on fit *output* stay fatal by binding (drtmle non-finite score
  `run_drtmle.R:564`; `ltmle_few_cluster` IC and SE identities `:57,:61`; the npcausal SE
  cross-check `:79`). So a single pathological draw still ends those runs. That is binding, but
  the docs' "limit" paragraph should name it.
- **n6.** Verified correct: the plan-1 line references for `study_fit_group` (`:296-339`),
  `study_retry` (`:474-534`), `study_assemble`, `study_stream` and `study_collect`; the 18 drift
  functions; the inventory's comparator and promotion lines (`ltmle_regimen_adapter.R:82-90`,
  `ltmle_few_cluster/run_study.R:35-53`); the order performance, correction, equivalence (the
  `reference_valid`/`subject_valid` read at `comparison.py:313,397`); and byte identity with no
  failure (accounting touches only k > 0, the optional files are written only when non-empty,
  and `write_manifest` adds `failure_bound` only when non-empty, `manifest.py:146-170`).
  `tests/studies/evidence/failures.py` sits under the framework prefix that
  `test_study_provenance.py:41` excludes, so it opens no module gap. The bias, coverage,
  SE-ratio-band, similarity and best-case RMSE/coverage candidate sets match B2, m13 and the
  subject-side SE-ratio rule as binding.

## Questions for an orchestrator decision

1. **Q1 (M3).** For a2, should the three MAR studies' probe hooks skip failed replicates (Python
   filters the probe samples to survivors and checks `survivors ∪ failed`), and should the
   drtmle-family hooks count a missing reference row as a failing audit row? The alternative is
   to accept default-red for every hook study and a lost run for the MAR probes in a2, with a
   named follow-up.
2. **Q2 (M4).** Should an R memory or stack exhaustion inside a stage be a kill (no checkpoint,
   retried with half the workers) or a fatal error? Recording it is not proposed.
3. **Q3 (M1).** Should calibration skip a failed calibration group and take the next group of
   the scenario, up to the 20-group systematic prefix? The alternative keeps calibration
   failures fatal, so a deterministic failure in a scenario's first group blocks every run.
