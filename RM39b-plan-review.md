# RM39b plan review (rev 1)

Plan: `RM39b-plan.md` rev 1. Code: `cleverly-tmle` at `227cf50b`. Binding context: `RM39-plan.md`
section 5 and its orchestrator decisions (Q1-Q9, B2, B3, M1-M3, Q-d, rev-2/rev-3 decisions),
`RM39a2-plan.md` rev 2 and its decisions. Every line reference below is at `227cf50b`.

Verdict: **not ready**. One blocker (B1) breaks the central claim of section 6, that the
reference fits every replicate the subject failed. Seven majors are design gaps in the kill
retry, the hooks and claims, the paired gate, the public checkpoint API, the witness schema,
the zEpid witness, and the identity check. The statistical extension (section 7) is sound in
principle and needs no new proof, with two clarifications (M2).

## Section 2 claims, verified

| claim | verdict |
| --- | --- |
| `utils/parallel.py:29-52` `map_parallel` | correct. Note the serial branch at `:43`: `jobs == 1 or len(items) <= 1` runs in the **parent** (relevant to M3) |
| `simulation.py:681-768` `run_replication`, `:770-821` `run` | correct (`except Exception` at `:762`) |
| `properties.py:224-285` `run_cells`, `:471-527` `require_complete`, callers `:582`, `property_verdicts.py:634`, `repeated_crossfit_properties.py:201` | correct |
| primary workers "No `try`"; shapes P1/P1'/P2 | correct, but the worker bodies are not draw-then-fit for at least 23 studies (B1) |
| `regenerate.py:810-843` `_python_phase`, `run_key` `:338-346` | correct |
| `failures.py:181-186` subject refusal; `:794-815` `paired_accounting` reference only (`:805`) | correct |
| `run_zepid_cvtmle.py:114-131` | correct |
| `regenerate.py:924-940` `_reference_failures` | correct |
| E3 loops catch `Exception` | correct (`few_cluster_crossfit_properties.py:128-134`, `clustered_few_cluster_properties.py:224-233`); both also turn a non-finite estimate into a failure by raising a study-module `ValueError` (see m9) |
| `exceptions.py` hierarchy | `CapabilityError`, `DataError`, `MethodConfigurationError` subclass `ValueError` (`:37`, `:50`, `:54`); `LongitudinalError` subclasses only `CleverlyError` (`:41`); `NotFittedError` subclasses `RuntimeError` (`:58`). Rule ordering in plan section 3 is right; `NotFittedError` falls to rule 4 (fatal) through the exact-class test, which is the intended outcome and needs a test (m1) |
| `numpy.linalg.LinAlgError` | subclasses `ValueError` (numpy 2.5.4 in the venv); rule 2 catches it by `isinstance` before rule 3, fine |
| `sklearn.exceptions.NotFittedError(ValueError, AttributeError)`, `InvalidParameterError(ValueError, TypeError)` | rule 1 catches both through `AttributeError` / `TypeError`, fine |
| statsmodels | not a dependency of `cleverly` (`pyproject.toml:32-40`); only the zEpid image installs it (`zepid_cvtmle/requirements.txt`, 0.14.1) |

## Blocker

### B1. The reference sample depends on the subject fit in at least 23 primary workers

Plan section 6: "Samples and truths come from every key's `drawn`, so the reference fits every
replicate, including those the subject failed." Section 0 and section 7's driver test repeat it.
It is false for a large share of the paired studies. Their worker builds the reference's input
from the subject's fitted result, so no sample exists for the reference when the subject fit
raises:

| reference input taken from the subject fit | sites |
| --- | --- |
| fold assignment (`result.folds.assignment` / `result.nuisance.folds.assignment`) | `canonical_cvtmle.py:363`, `canonical_clustered_tmle.py:278`, `canonical_crossfit_longitudinal_msm.py:268`, `canonical_longitudinal_mtp.py:530`, `canonical_ltmle_competing.py:350`, `canonical_ltmle_competing_crossfit.py:107`, `canonical_ltmle_crossfit.py:261`, `canonical_ltmle_survival_crossfit.py:281`, `canonical_mar_natural_course_cvtmle.py:266`, `canonical_stochastic_categorical_ltmle.py:339`, `clustered_crossfit_ltmle.py:257`, `categorical_longitudinal_common.py:321` and `weighted_longitudinal_common.py:161` (and every study that uses these two helpers), `canonical_ctmle_selector.py:289` (`selection_fold`) |
| fitted nuisances handed to the comparator | `canonical_drtmle.py:465-467`, `canonical_known_mechanism.py:361-362`, `canonical_known_mechanism_drtmle.py:251-255`, `canonical_ctmle_oat_per_arm.py:437`, `canonical_mar_arm_indexed_cvtmle.py:393,402`, `canonical_mar_attributable.py:700-701`, `canonical_mar_natural_course.py:274` (`reference_sample(frame, result, ...)`), `canonical_multi_arm_drtmle.py:309-310`, `canonical_stratified_drtmle.py:330-332` |

(Found with an AST taint scan of every 3-tuple worker plus grep; the plan's inventory must
recount.) With the plan as written, a failed key's `drawn` frame lacks the fit columns, so
`pd.concat` fills `fold`/`qn*`/`gn*` with `NaN`, and the comparator either stops on a fatal
error or fits a malformed group. Also `canonical_cde_tmle.py:197-211` fits before it builds an
independent sample, so its body must be reordered, not just split ("the bodies move unchanged"
does not hold).

Fix (needs an orchestrator decision, see OQ1):

1. Inventory every primary worker with a column `reference input depends on the subject fit`
   (yes/no and the columns). Commit it to the plans repo before implementation.
2. Fold-only dependence: where the fold assignment is a deterministic function of the seed (the
   fit's own `random_state`), the implementer may compute it in `draw` with the library's fold
   builder and assert in `fit_one` that `result.folds.assignment` equals it (a fatal
   `AssertionError` on mismatch, a nonzero witness). The identity script must then show
   identical samples. Where that is not possible, treat the study as nuisance-dependent.
3. Nuisance-dependent (and unconvertible fold-dependent) studies: a subject failure removes the
   replicate from `samples.csv.gz` and `truth.csv` (the R runners derive `expected` from the data:
   for example `ltmle/run_study.R:93`, `lmtp_ltmle/run_study.R:148`, so a gap is accepted). The
   driver then writes one induced record for the reference per failed key (class
   `paired_input_missing`, stage `subject fit`, the subject record's group id in `message`).
   `reconcile` then accepts the reference's short cell. Decide which bound the induced loss
   counts against (OQ1). The reference truth cells take the m13 extremes, which is
   conservative.
4. `canonical_mar_arm_indexed_cvtmle`'s probe fits replicate 0 only
   (`tmle_mar_arm_indexed_cvtmle/probe_scale_workaround.R:28,152`). Under fix 3 a subject
   failure on replicate 0 empties the probe, and the study's `account_failures`
   (`canonical_mar_arm_indexed_cvtmle.py:478-485`, "A failed main fit removes no probe row")
   becomes false. Choose the lowest surviving replicate (a gated R edit with a ledger row and a
   witness) or record the probe gap as a failing audit row.
5. Section 7's toy driver test must have two variants: an independent study (the reference fits
   the subject-failed replicate) and a dependent one (the replicate leaves both sides and the
   induced record appears).

## Majors

### M1. Hooks, claims and probes read every failure as a reference failure

Plan section 7 says "`hook_accounting`: unchanged; it already counts any failure" and
"`red_cells`, `claims.py`, `document.py`: no change expected". The code says otherwise:

- `failures.hook_accounting` labels every hook row with `implementation = str(record.reference)`
  and the reference's bound (`failures.py:842-850`). A subject failure is charged to the
  reference. A study with no reference (`learned_rule_cvtmle.py:72`, `reference=None`, which has
  an `extra_artifacts` hook at `:154`) gets rows labelled `"None"` with bound 0.
- The `account_failures` hooks encode the a2 assumption that only the reference fails:
  `canonical_drtmle.py:567-583` and `canonical_multi_arm_drtmle.py:393-405` ("The solver audit
  reads the subject only, which records no failure in a2", `missing` only for the score audit);
  `canonical_composite_drtmle.py:350-355` ("`fit-exits.csv` reads the subject only, so a
  reference failure leaves it whole", `missing={}`). A subject failure removes a solver or
  fit-exit row, and the audit still passes. That breaks M3 ("a missing row is a failing row").
- `learned_rule_cvtmle` and `learned_rule_cvtmle_boundary` have an `extra_artifacts` hook and no
  `account_failures`, so one subject failure is `failures not accountable` (red). That may be
  intended; the plan should say so or add the hook.
- `claims.py:157-160` publishes `reference_failures` and `failure_rate` from `missing_fits` over
  all records, so subject failures are quoted as reference failures.
- `claims.py:263-274` (`_score_audit_aggregates`) raises "the subject and reference score audits
  are not paired" when the subject lacks a key the reference has: it allows only reference
  failures. A drtmle-family subject failure then raises in the claim recompute.
- `failures.probe_audits` (`failures.py:979-990`) counts a failed replicate that the probe still
  holds as a gap of `R`. It reads all implementations. Today its two users are dependent studies,
  so after the B1 fix the reference row is absent as well; still filter it to the reference to
  remove the trap.

Fix: give `hook_accounting` an `implementation` per hook family (or split rows by
implementation, with the subject's bound for subject failures), and refuse a no-reference
study's hook row labelled `None`. Update the four `account_failures` functions so each audit
counts the fits that side lost (`missing_fits` restricted to the implementation the audit reads).
Split `claims.py` aggregates into `subject_failures` and `reference_failures`, and let the score
audit pairing accept subject-failure keys. Filter `probe_audits` to reference records. Add a
test per hook study with a synthetic subject failure (red where a row is missing), plus a claims
recompute test with a subject failure. Hunt the pattern: every function in `failures.py`,
`claims.py`, `red_cells.py` that filters on `record.reference` or calls `missing_fits`.

### M2. Paired accounting with failures on both sides: bound, alignment, calibration product

- Bound. `_paired_payload` passes `failed=len(failed)` and `implementation=reference`
  (`failures.py:756-760`), so `_rows` compares the union count against the **reference's**
  allowance (`allowed(record, reference)`). With subject failures, a subject that declares 0.01
  and a reference at 0 turns every paired cell red on a subject failure, and the reverse lets the
  subject's failures ride on the reference's bound. Q3 bounds are per implementation. Fix: the
  paired gate is red when `subject_failed > allowed(subject)` or `reference_failed >
  allowed(reference)` (and, under B1, decide whether induced reference losses count against the
  subject, OQ1). Record both counts (see M5).
- Alignment. `paired_legs` builds the subject vector over all rows and the reference as
  "survivors then `k` fills" with `order = concat(~lost, lost)` (`failures.py:403-410`). That
  pairing is correct only when one side is complete. With a subject-only failure on replicate i
  and a reference-only failure on j, the paired bootstrap must resample aligned rows, each side
  real where it survived and filled where it failed. State the construction (index sets S-only,
  R-only, both) and add a control (s5) whose verdict changes if the rows are misaligned.
- Calibration excess. The leg is `|r_s - 1| - |r_r - 1|`. With both sides failing, the plan
  lists the subject's candidates (the a2 SE-ratio edges) and "the a2 B2 candidate set" for the
  reference, but does not say they combine as a product. Under B2/M1 enumeration the consistent
  rule is the product: `(k_s + 2) x 3(k_r + 2)` bootstraps. At k = 20 on each side that is 1,452
  bootstraps of 10,000 resamples per cell. State the product and its cost (m10 of the parent
  plan), or argue a reduction and test it.
- RMSE ratio: the plan's "j = 0 or k" is right and exact. With common random numbers each
  resample's ratio increases in each subject squared error, so all `k` failed values at the
  survivor farthest from the truth dominate every other range-bounded fill. One candidate
  suffices; keep both if it is simpler. Coverage difference and superiority with subject
  `covered = 0` are exact (monotone). The subject's SE-ratio edges (SE max with estimates at
  the mean; SE min with estimates at each vertex) bound `r_s` exactly for the point statistic
  and are an enumeration for the bootstrap, as a2 states. No new proof is needed (Q-b2: agree).
- Docs: the subject-side RMSE and calibration fills rely on the range assumption, as the a2
  bias legs do. The coverage fills do not. `method-benchmarking.md:57` ("worst case" row) must
  name the subject-side fills.

### M3. Kill retry: the parent is not protected and the retry executor cannot run the work

- `map_parallel` runs in the parent when `n_jobs == 1` or one item remains
  (`parallel.py:43-44`). The plan relies on `map_parallel` for both calls, and it resumes "at
  `max(1, n_jobs // 2)`". At 1, and whenever the second call has one key, a kill kills the
  driver. Fix: with a checkpoint directory, `fit_replicates` never runs `fit_one` in the parent
  (the a1 B7 rule "every fit forks"); use joblib with `n_jobs >= 1` forced to a process, or a
  loky executor directly.
- The retry runs "in a fresh `ProcessPoolExecutor(max_workers=1)`". Standard
  `concurrent.futures` pickles the callable with `pickle`. A lambda (the plan's own `seed_of`
  default `lambda key: None`) or a closure (`canonical_cvtmle.fitted_rows` defines the nested
  `replicate` at `:343-346`) fails to pickle, so the retry fails exactly when a kill happened,
  on a path the fast suite does not exercise with real studies. On Linux 3.11-3.13 the default
  start method is fork, and the parent holds loky and BLAS threads, so a fork can deadlock
  (3.12 warns about this; `pyproject.toml:109-112` ignores `DeprecationWarning`, so nothing shows).
  Fix: retry through loky (`joblib.externals.loky.get_reusable_executor(max_workers=1)` or
  `Parallel(n_jobs=1, backend="loky")` forced to a worker), which uses cloudpickle and the same
  worker setup (thread limits) as the first pass, so the retried replicate is byte-identical.
- Collateral kills. When loky loses a worker it terminates the pool. Every key in flight then
  has a marker and no `.pkl`, so it reads as "killed". Each such key gets its solo retry, which
  is correct, but the plan's counter must count kills per key, not per event, and a collateral
  key that later dies in a second event is "killed twice" by bad luck. Persist a per-key
  `.kills` count beside the marker (as the R harness does) and state the rule.
- Stale markers. A non-recordable exception propagates before the marker is deleted, and a
  driver killed whole leaves markers. Clear every `.started` marker (and `.pkl.tmp`) when
  `fit_replicates` starts (a1 M10).
- `MemoryError` is a Python exception in the worker, not a kill, so the plan makes it fatal.
  a2's later decision Q2 made memory exhaustion a kill for R. See OQ2.
- Tests: the kill test must run at `n_jobs=1` too (it kills pytest today), must use a closure
  `fit_one` and a lambda `cell_of` (it would expose the pickling defect), and must assert that
  the retried key's value equals an uninterrupted run byte for byte.

### M4. `ReplicationCheckpoint.save` runs in the worker, so the documented dict example loses every save

Plan section 4: `save` "is called in the worker process right after the replicate finishes, so
an implementation must be picklable", and the example uses "an in-memory dict checkpoint".
`CoverageStudy.run` sends `self.run_replication` to `map_parallel` (`simulation.py:786`). With
`n_jobs > 1` each loky worker saves into its own unpickled copy of the dict, and the parent
never sees it. The example works only at `n_jobs=1`, which teaches a pattern that fails
silently in the setting checkpoints exist for. Fix: ship a file-backed implementation
(`DirectoryCheckpoint(path)`, atomic `os.replace` writes, one file per replicate) and use it in
the example with a temporary directory; state in the protocol docstring that `save` runs in
another process. Keep `run_replication` itself free of checkpoint I/O (it is called directly by
`tests/canonical/repair_property_seeds.py:184-195`); do the load and save in a private wrapper.
Test with `n_jobs=2` that a second `run` reloads every replicate (counted by a side-effect file).

### M5. The witness proposal breaks the gate and asks for an unobservable value

Plan section 7: "with both, the witness columns hold the subject's witness and a second
accounting row per leg carries the reference's (the `implementation` column says which)".

- `cell_gates` takes `gate_passed` and `reason` from the first row of each (scenario, estimand)
  group (`failures.py:1000-1014`), and `_failures_measured` prints the first row's `failed`
  (`red_cells.py:665-682`). Two row sets per cell with different `implementation`, bound and
  `failed` make the cell's gate depend on row order.
- The a2 witness is the subject's error on the replicates the reference lost
  (`failures.py:548-551`), which is observable. "The subject's witness" for subject failures
  is the subject's error on replicates where it has no row: undefined. The observable
  analogue is the **reference's** mean error on the replicates the subject lost, and it exists
  only when the reference fitted them (not for B1-dependent studies).

Fix: keep one row per (table, cell, leg). Add columns to `ACCOUNTING_COLUMNS`:
`subject_failed`, `reference_failed`, and
`witness_reference_error_on_subject_failed` / `witness_reference_error_on_shared`. Keep
`failed` as the union for `dropped_replications`. No committed study has a
`failure-accounting.csv` (checked with `find tests -name failure-accounting.csv`), so the column
change moves no artifact. Update `claims.py` `ACCOUNTING_KEYS` if needed, `how-to-read.md`, and
`method-benchmarking.md:61` ("witness" row).

### M6. The zEpid witness has no tool, and its ledger row cannot pass the gate

- `determinism.py` targets only `Rscript` references (`harness_fixture/determinism.py:178-179`),
  so "the runner at `227cf50b` and at the PR head on 3 replicates ... in its image" has no
  command. Add a `b` step (or a Python branch of `stage`) that mounts the frozen and head
  `run_zepid_cvtmle.py` over the baked runner and compares the output bytes.
- `test_every_rm39a2_judgement_has_its_determinism_witness`
  (`tests/unit/test_method_evidence.py:91-121`) requires a `determinism.csv` row with step
  `a2` for every ledger row whose judgement says `Witness:`. A zEpid row with a `b` witness
  fails it. Extend the test to accept the step the row names (and rename it), or the row is red
  forever.
- The roadmap acceptance for part b says `fit_replicates` gives "the zEpid comparator the
  isolation, the records and the checkpoints of parts a1 and a2" (`docs/roadmap.md:116`). The
  plan delivers records only (section 8, section 12). That changes an acceptance row, which
  needs an orchestrator decision (OQ3), and the roadmap text must change with it.
- Parity: the zEpid copy gets neither the systematic prefix nor the "every group failed" stop
  that the harness has (a2 2.3, 2.5). An argument error in the runner's zEpid call, which rule 3
  now records because `zepid` is a recordable origin, fails every group. The run then reaches
  `validate_replicates`, which refuses an empty cell (`failures.py:208-209`), so it does stop,
  but late and with a misleading message. Add the "every group failed" stop and the 20-group
  prefix to `main`.
- Also specify the record's `group_id` format (for example `g%09d` over the sorted groups,
  which is how the R harness names groups) and `seed` (`NA`).
- A behavior test is missing. The parity test compares lists only. Add a fast test that
  installs a stub `zepid` module in `sys.modules` and checks that a `LinAlgError` from inside
  the stubbed fit becomes a record, and that the runner's own `RuntimeError`
  (`run_zepid_cvtmle.py:80-82`) stays fatal.

### M7. The identity check does not exercise what changed

- Section 9 runs `draw_and_fit(replicates=2, ...)`. The systematic prefix is 20 keys per cell, so
  every key runs in the first call and the two-call split never happens. Run at least five cheap
  studies of different shapes (P1, P1', P2, a multi-scenario key, a shared helper) at
  `replicates=21`, or give `fit_replicates` a private prefix-size parameter that the script sets
  to 1.
- The B1 reorder (fit before sample in `canonical_cde_tmle`), any fold precomputation, and the
  kill-retry path also need identity rows; the last can be a `test_replication.py` assertion.
- Callers that unpack the triple and are missing from section 6:
  `tests/canonical/harness_fixture/determinism.py:238-239` and the unit tests
  `test_cde_method_study.py:31,44`, `test_known_mechanism_study_design.py:175`,
  `test_point_survival_method_study.py:206`, `test_point_survival_crossfit_method_study.py:93`,
  `test_simultaneous_cell_design.py:477`, `test_study_drivers.py:72,82-89,105,125`,
  `test_weighted_tmle_method_study.py:295`, `test_learned_rule_study_harness.py:240`.
  `replay_committed.py:108` needs a failure-aware join, not only a new unpack.

## Minors

- **m1. Classifier limits need tests, not only prose.** Add cases: (a) a library `ValueError`
  subclass (sklearn's `InvalidParameterError`) is fatal; (b) `cleverly.NotFittedError`
  (`RuntimeError` subclass) is fatal, a witness for the exact-class test; (c) a `ValueError`
  that numpy raises from C code called directly by a `cleverly` frame (for example a shape
  mismatch in `np.dot`) is fatal, because the innermost Python frame is `cleverly`'s; (d) a
  library `ValueError` re-raised by joblib inside a nested parallel fit reads `joblib` frames
  innermost and is fatal; (e) a Cython frame (`sklearn.tree._tree`) reports its module name
  through `f_globals`. Document (c) and (d) next to the m11 limit.
- **m2. `cleverly`'s own data-dependent failures stay fatal.** `super_learner.py:257` ("every
  learner in the library failed to fit") and `tmle.py:1687` (a fold split that collapsed) raise
  a plain `RuntimeError` from `cleverly` frames, so under B3 they stop the run. Both are
  data-dependent fitting failures. See OQ4.
- **m3. Invalid rows.** a2 records a non-finite or inverted comparator row as `invalid_result`
  (a2 2.4). A subject row with a `NaN` SE passes the worker and stops the run in
  `validate_replicates` after both phases. The E3 property loops already treat a non-finite
  estimate as a failure. See OQ5.
- **m4. Multi-scenario keys.** `canonical_cde_tmle.py:233-236` and
  `canonical_point_survival_policies.py:339-341` fit one key per replicate across two
  scenarios. `cell_of` must return the `;`-joined scenarios (or `*`), or `reconcile` refuses the
  second scenario's short cell. The systematic "cell" is then the scenario set. State it.
- **m5. Flags and cache.** `--refresh-python` (`regenerate.py:750`) must also discard the
  Python checkpoints, or it reuses them. `_claim_scratch --fresh` unlinks names
  (`regenerate.py:797-798`); `checkpoints/` is a directory and needs `shutil.rmtree`. The P2
  cache predicate at `:825` checks all three `_PYTHON_CACHE` files, so "a rows-only study now
  caches its rows too" needs its own predicate. Q8 asks the run to print what it reused; print
  the count of reused checkpoints per label.
- **m6. Checkpoint size.** Each `.pkl` holds `drawn` (a full sample frame). At R = 2,000, five
  scenarios and n = 5,000 that is about 10,000 files of several hundred kB on a 30 GB cloud disk.
  `draw` is a pure function of the key, so store only the fit output (plus, for B1-dependent
  studies, the fit-derived reference columns) and redraw on resume.
- **m7. Checkpoint id.** `sha256(regenerate.canonical(key))` raises `TypeError` for a key with a
  numpy integer or an object that is not a dataclass (`regenerate.py:234-264`); property
  payloads (b2) carry `PropertyCell` objects. It also makes `tests/studies/evidence` import
  `tests/canonical`. Build the id from `(implementation, label, cell_of(key), replicate_of(key))`
  with a local digest.
- **m8. Doc targets.** The repository has no changelog file (`docs/development/releases.md:44-46`
  sends readers to GitHub releases) and no user-guide validation page. The real targets are
  `docs/api/sensitivity-validation.md:54-57` and `docs/api/object-index.rst:150-153` (add
  `ReplicationCheckpoint`), `docs/technical-reference/validation-methods.md`,
  `docs/architecture-invariants.md:478-482` (a `ReplicationFailure` "for every failed draw" is
  no longer true: a draw error and a non-recordable fit error raise),
  `docs/development/method-benchmarking.md:57,61,65`, `testing-strategy.md:116`, and the
  roadmap part b table (`docs/roadmap.md:112-120`).
- **m9. b1 and b2 boundaries.** b1 docs must say that only the primary phase records failures.
  In b2, replacing the E3 `except Exception` with the classifier changes behavior: a non-finite
  estimate that E3 counts as a failure (`few_cluster_crossfit_properties.py:131-134`) becomes a
  fatal study-module `ValueError`. That is not "nothing moves"; it is a semantic choice for b2.
- **m10. Ambient root.** Resolve `CHECKPOINT_ROOT` in the parent and pass the `Path` to the
  workers. A `ContextVar` does not reach loky workers or pool threads. Consider deriving it from
  the existing `_ACTIVE` run context (`regenerate.py:398-400`) instead of a second variable.
- **m11. Failure records.** `seed_of` returns `None` for modules without a seed function; write
  it as the a2 `NA` text so `failures.read` (`keep_default_na=False`) reads one form. `stage =
  label` gives "primary" for every Python record; a2 reviewers read `stage` as the failing
  call, so consider `stage = "cleverly fit"` and keep the label in a separate field or in the
  group id.

## Notes

- **n1.** No worker body uses the global numpy RNG or holds an RNG across draw and fit (AST
  scan of `tests/studies`). The `lru_cache` and `functools.cache` sites (`bounded_cv_laws.py`,
  `canonical_clustered_tmle.py:145`, `canonical_policy_point_mtp.py:225`,
  `clustered_unequal_laws.py:168`) hold deterministic values, so worker reuse across the two
  calls cannot move a result. `tests/unit/test_parallel_invariance.py` already pins bit-equal
  fits across `n_jobs`, which supports the reassembly claim.
- **n2.** Pickling: a failure record of strings pickles everywhere. A non-recordable exception
  whose `__init__` takes keyword-only arguments cannot unpickle in the parent, and joblib then
  raises a different error; the class still stops the run, but the message changes. No
  `cleverly` exception has such an `__init__`.
- **n3.** `python_versions()` (`regenerate.py:321-335`) keys numpy, scipy, pandas and
  scikit-learn only. A joblib or threadpoolctl change between a killed run and its resume reuses
  checkpoints. That is an a1 key choice, not new to b, but b makes it bite on Python fits.
- **n4.** A cell (not a whole run) with fewer than 20 keys that fails entirely passes the
  systematic stop and is refused by `reconcile` after the reference phase. a2 m15 accepted the
  same for R.
- **n5.** The new `tests/studies/evidence/replication.py` falls under the framework exclusion of
  `tests/unit/test_study_provenance.py:40-41`, so no manifest module gap opens.
- **n6.** Section 1's b1/b2 split is sound once B1, M1 and M2 are fixed: b1 leaves property
  loops all-fatal, and `require_complete` still refuses any property failure.

## Tests: are they real witnesses?

| plan test | assessment |
| --- | --- |
| section 4: each class, subclass ordering, frame rule, `from` chain, draw error, resume, seed mismatch | good; add m1 cases and the `n_jobs=2` file-backed resume (M4) |
| section 5: "no-failure output equals `map_parallel`'s" | weak as written. Use at least 2 cells x 25 keys whose values encode the key, at `n_jobs=1` and `n_jobs=2`; add a deliberate-mutation control (reverse the second call's order) that turns it red |
| section 5: systematic stop at 20 not 19 | good; add "cell A all fail, cell B fine" (per-cell, not overall) and "19 fail then 1 success" |
| section 5: kill retry, killed twice | good idea; must run at `n_jobs=1`, with a closure `fit_one` and a lambda `cell_of`, and compare the retried value to an uninterrupted run (M3) |
| section 7: s1-s4 mutation controls | good nonzero witnesses. Add s5 (misaligned subject-only and reference-only failures, M2), s6 (calibration both sides: passes when candidates pair index-wise, red under the product), s7 (bound attribution: subject bound allows `k`, reference bound 0, cell green; red if the union is compared with the reference's bound), and a hook test per M1 |
| section 7: toy end-to-end | split into independent and dependent variants (B1) |
| section 8: parity test | structural only; add the stub-`zepid` behavior test (M6) |
| section 9: identity script | does not reach the split (M7) |

## Open questions for the orchestrator

- **OQ1 (B1).** For a study whose reference input comes from the subject fit, a subject failure
  removes the replicate from both sides. Which bound does the induced reference loss count
  against: the subject's (it caused the loss) or the reference's? And do the reference's own
  truth cells take the m13 extremes for it? Reviewer's default: count it against the subject's
  bound in the paired gate, apply the m13 extremes to the reference truth cells, and keep the
  reference's bound for its own failures only.
- **OQ2.** A Python `MemoryError` in a worker: fatal (Q6 as written, the plan) or a kill that
  retries the key alone at half the workers (a2 decision Q2 for R)? Neither records it. Reviewer:
  treat it as a kill, for parity with a2 Q2.
- **OQ3.** zEpid: accept "records only, no checkpoints or kill retry" and amend the roadmap's
  part b acceptance row, or deliver the a1 isolation for the zEpid runner as written?
- **OQ4.** Should `cleverly` raise `DataError` (recordable) instead of a plain `RuntimeError`
  for data-dependent fitting failures such as "every learner in the library failed to fit"
  (`super_learner.py:257`) and a collapsed fold split (`tmle.py:1687`)? Without this a
  SuperLearner study still loses its run to one such draw.
- **OQ5.** Record a non-finite or non-positive subject row as `invalid_result` (parity with
  a2 2.4 and with E3), or keep it fatal because a `NaN` from the package under test is more
  likely a defect?
- **Q-b1, Q-b2, Q-b3 (plan).** Agree with the defaults, conditioned on B1, M2 and m10.
