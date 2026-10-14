# RM39b1 implementation review

Branch `claude/rm39b-2cuzj7` at `dbd8f27`, against `origin/main` at `227cf50`. Read-only review
of `git diff origin/main...HEAD`, plan rev 2 (`RM39b-plan.md` section 14 and decisions OQ1-OQ5),
the plan review, and the inventory.

## Verdict

**Not ready to merge, but close.** The accounting core is sound. I found no way for a recorded
failure to escape a bound, to be counted twice against one bound, or to turn a red cell green.
I found no misclassified study: every module marked independent builds its reference input from
the draw, and none reads the fit. The checkpoint key covers the git state, so stale checkpoints
cannot cross a code change.

One finding blocks the merge (F1: the fast suite is red on a claimed witness that does not
exist). Three MEDIUM findings need a fix or an explicit decision:

- F2: one study's probe stops the run on a single failure.
- F3: the subject row check absorbs a study defect.
- F4: the reference-input failure path has no witness.

### What I verified and found sound

| area | evidence |
| --- | --- |
| bound per side | `_rows` (`failures.py:813-866`) writes one bound leg per side that failed. `over` is set from all of them, so the paired gate is red when either side exceeds its own `allowed()`. `test_a_subject_over_its_own_bound_is_red_on_the_paired_cell` is a real mutation control |
| induced losses | `_own` (`failures.py:533-546`) relabels `paired_input_missing` to the subject. `drop_duplicates` then merges it with the subject record it mirrors, so it is not counted twice. The reference truth cell takes the legs with `k` = induced and bound count 0 (OQ1). `test_an_induced_reference_loss_counts_against_the_subject` has a relabel mutation control |
| no rescue | `correct_performance` and `correct_paired` only turn cells red. Accounting never turns a complete-case red into green |
| worst case per leg | truth row: bias takes vertex splits (the convex max is at a vertex), coverage `j=0` is exact, and the SE ratio is the a2 enumeration. Paired: RMSE puts the subject at its farthest survivor and the reference at the truth, which is exact under the range assumption. Coverage difference and superiority put the subject at `covered=0` and the reference at `covered=1`, which is exact. Similarity takes vertex splits over the union. Calibration takes the product of `(k_s+2)` and `3(k_r+2)` candidates |
| alignment | `paired_legs` uses one `order` array for both sides. `fill` writes only the positions that side lost. `_paired_payload` reindexes `wide` to `range(R)`, so a replicate both sides lost is present as NaN |
| independent/dependent | 29 modules pass `reference_input`. In each one, `_replicate` (or `weighted_longitudinal_common.replicate` with `cross_fit=False`) calls `_reference_input(key, drawn)` before the fit, so the sample cannot depend on the fit by construction. Every module that builds its sample from the fit passes no `reference_input`, which is the conservative direction. The multi-scenario keys (`cde`, `point_survival`, `point_survival_policies`) pass `cell_of=";".join` |
| checkpoint key | the scratch directory is `digest(run_key)`, and `run_key` includes `git_state()` (HEAD plus the digest of a dirty diff and untracked files), `n`, `replicates` and the versions. `--cache DIR` refuses a foreign stamp. `--fresh` and `--refresh-python` `rmtree` `checkpoints/` |
| kill path | joblib `TerminatedWorkerError` subclasses `concurrent.futures.process.BrokenProcessPool` (checked in the venv, joblib 1.6.0). With a checkpoint directory, `_pool` forces `n_jobs >= 2`, so no fit runs in the driver |
| zEpid copy | the lists equal the classifier's lists minus the `cleverly` classes, plus `zepid`, and the parity test pins their order. The runner's own `RuntimeError`s (`assert_native_split_identity`, the plug-in count) are raised from runner frames, so they stay fatal |
| tests run | `test_replication`, `test_python_phase_failures`, `test_failure_accounting`, `test_zepid_runner_failures`, `test_data_dependent_fit_failures` and `test_simulation_summary` all pass |

## Findings

### F1. HIGH: the zEpid ledger row cites a witness that does not exist, and the fast suite fails

- Where: `tests/canonical/provenance-revisions.md:82` and `tests/unit/test_method_evidence.py:94-136`.
- Scenario: the new row ends "Witness: the `b1` rows of `determinism.csv`". `determinism.csv` holds
  no `b1` row and no `zepid` row (checked with grep). The test now reads the step from the
  judgement, so it requires `(b1, run_zepid_cvtmle.py, 7afb1a36...)`. I ran
  `pytest tests/unit/test_method_evidence.py -k determinism_witness`. It **fails** with:
  `['tests/canonical/zepid_cvtmle/run_zepid_cvtmle.py at 7afb1a366193 (b1)']`. The fast-tier gate
  is red on this branch. The ledger also states a result-neutral claim that no run has shown. The
  claim includes "at one core the fits run in the parent process instead of a one-worker pool",
  which changes the execution context of each fit.
- Fix: run `python -m tests.canonical.harness_fixture.determinism stage --runners
  zepid_cvtmle/run_zepid_cvtmle.py --base 227cf50b --step-name b1` in Docker (the queued local
  item). Commit the rows before merge. Do not weaken the test or reword the row to dodge it. If
  the witness cannot run before merge, the PR cannot merge green.

### F2. MEDIUM: a subject failure at replicate 0 of a continuous scenario stops `canonical_mar_arm_indexed_cvtmle`

- Where: `tests/studies/canonical_mar_arm_indexed_cvtmle.py:461-475` (`reference_artifacts`),
  `:487-504` (`account_failures`), and
  `tests/canonical/tmle_mar_arm_indexed_cvtmle/probe_scale_workaround.R:152-153`.
- Scenario: the study is dependent (no `reference_input`, `:430-442`). A recordable failure or an
  `invalid_result` on `(continuous scenario, replicate 0)` leaves that sample out of
  `samples.csv.gz`. The driver then calls `reference_artifacts` (`regenerate.py:1154-1163`)
  before any accounting. The R probe selects `samples$replicate == 0`, finds no rows, and calls
  `stop("the probe replication of %s is missing")`. `reference.run` fails and the whole run stops.
  `account_failures` says the gap "counts as a coverage gap", and `unwritten_samples` exists for
  that purpose. That path is unreachable. One recordable failure in one replicate stops the run,
  which is the outcome RM39 exists to prevent. Review item B1.4 chose "record the probe gap as a
  failing audit row". The implementation records nothing because it never gets there. The unit
  test (`test_an_unwritten_sample_is_counted_for_the_probe`) tests only the helper.
- Fix: choose one of the following.
  - In `reference_artifacts`, read which continuous scenarios lack a replicate-0 sample. Skip the
    probe for them (or skip the call when none remain) and return the rows it produced, so the
    coverage audit counts the gap.
  - Make the probe take the lowest surviving replicate. This is a gated R edit that needs a ledger
    row and a witness.

  In either case, add a driver-level test in which replicate 0 fails, with a stub reference that
  mimics the probe's refusal.

### F3. MEDIUM: the subject row check records a `covered` disagreement as `invalid_result`, which absorbs a study defect

- Where: `tests/studies/evidence/replication.py:157-162` (`invalid_rows`), applied to every
  primary loop through `fit_primary` (`_RowCheck`, `:572-578`).
- Scenario: the subject's `covered` column is computed by the study's own row builder (for
  example `int(low <= reference <= high)`), never by `cleverly`. A disagreement between `covered`,
  the interval and the `truth` column can only come from study code, such as a truth joined wrong
  or a covered flag computed against a different truth than the one published. Before b1,
  `validate_replicates` refused it as fatal: its docstring says the identity exists to catch "a
  mis-joined truth column" (`schema.py:120-125`). Now `_fit` turns it into a recorded
  `invalid_result`. The replicate is dropped and charged to the bound. A sporadic defect then
  publishes as a fitting failure. A constant defect is caught only by the 20-prefix stop. OQ5
  scoped `invalid_result` to "non-finite estimate, inference_estimate or std_error, non-positive
  std_error, or ci_lower > ci_upper". The covered rule goes beyond the decision. For the
  comparator (a2 2.4, and the zEpid copy) the rule records the comparator runner's own output,
  which is the a2 contract. For the subject it hides the harness. This is CLAUDE.md's "study
  sanity check absorbed" case.
- Fix: drop the `covered` rule from the subject's check. For example, give `invalid_rows` a
  `covered=False` switch that `fit_primary` uses, or raise a fatal error on it inside `_fit`.
  Leave `validate_replicates` to stop the run. Keep the parity test for the zEpid copy as it is.
  Update the `subject rows` row in `method-benchmarking.md` and the roadmap b1 acceptance row so
  they list only the OQ5 rules.

### F4. MEDIUM: no witness for the reference-input failure path. It vanishes when no fit fails

- Where: `tests/canonical/python_phase_identity.py` (whole file), `replication.py:333-341`
  (`_substitute`), and every independent module's `_reference_input`.
- Scenario: the identity check runs only the success path. A dump with any failure exits with
  `SystemExit` (`:52-53`). The failure path differs from the success path in two ways. It
  **redraws** the key (`_substitute`), and the success path builds its sample from the original
  draw. A failed key therefore gets `on_failure(key, draw(key))`. Nothing shows that, for any of
  the 29 independent studies, the failure-path sample and truth rows equal the bytes the success
  path would have written. Plan rev 2 B1 required "the identity script shows its bytes equal the
  triple's". A non-deterministic draw would make the reference fit a different sample than the
  subject's published draw for that replicate, and the pairing would silently compare different
  data. Examples of such draws: one that reads mutable module state, or a cached law object that
  a failed fit mutated in place. The structural argument (`_replicate` calls `_reference_input`
  first, verified for all 29) covers the shape but not redraw determinism. The toy end-to-end test
  uses a toy draw only. CLAUDE.md requires a nonzero witness for a component that vanishes at the
  truth.
- Fix: add a `--force-failure R` mode to the identity script. It monkeypatches the module's fit
  to raise `numpy.linalg.LinAlgError` on replicate `R`, then requires `samples.csv` and
  `truths.csv` to equal the no-failure dump byte for byte, and `rows.csv` to equal it minus the
  failed key's rows. Run it over the 29 independent studies at 2 replicates, and commit the log
  with the identity log (see F11).

### F5. LOW: `replay_committed` hides a replicate that newly fails

- Where: `tests/canonical/replay_committed.py:115-122`.
- Scenario: `lost` is the union of the replicates the subject fails **now** and the replicates the
  committed run recorded. A code change that makes a previously fitted replicate fail is printed
  as "skipping the failed replicates" and dropped from both sides, so the replay reports no
  drift. Detecting such drift is the replay's purpose.
- Fix: skip only the committed run's lost replicates. Count a replicate that failed now but has
  a committed row as a mismatch, for example with an infinite drift or a separate refusal.

### F6. LOW: `DirectoryCheckpoint` reuses outcomes across studies that share seeds

- Where: `src/cleverly/validation/simulation.py:950-970` (`CoverageStudy.run` seed check) and
  `DirectoryCheckpoint` (`:196-275`).
- Scenario: the only guard is the seed of the stored outcome. A user reruns a study into the same
  directory with the same `seed` after changing `n`, the estimator, the learners or the DGP. Every
  replication then loads from disk and none is refitted, with no warning. This is a public API
  (exported, documented with an example). The docstring says only that "a second study with other
  seeds is refused".
- Fix: write a fingerprint file on first save (`n`, `n_replicates`, the seeds, `label`, the
  estimand and truth keys, and the estimator's `repr`) and refuse a mismatch on load. At minimum,
  state in the docstring that only the seed is checked.

### F7. LOW: claims count induced losses as the comparator's failures

- Where: `tests/studies/evidence/claims.py:158-167`; `failures.missing_fits` (`:1134-1146`).
- Scenario: in a dependent study, one subject failure yields `subject_failures = 1` and
  `reference_failures = 1`. The second comes from the `paired_input_missing` record, which the
  gate charges to the subject (OQ1). `failure_rate` then reads as the comparator's own failure
  rate. The comment ("each side has its own bound") suggests the number is bound-relevant, and
  for the reference it is not. No doc page cites these aggregates today, so nothing published is
  wrong yet.
- Fix: exclude `PAIRED_INPUT_MISSING` from `reference_failures` and `failure_rate`, and add
  `reference_inputs_missing` if the count is wanted.

### F8. LOW: two mutation controls the plan requires are missing (s3, s5)

- Where: `tests/unit/test_failure_accounting.py:542-593` and `TestSubjectFailures` generally.
- Scenario: `test_the_calibration_leg_crosses_the_two_sides_candidate_sets` asserts candidate
  counts and the leg's name only. No test has a calibration cell that passes on its complete
  cases and fails only because a subject failure sits at a spread extreme (s3). No test places a
  subject-only failure and a reference-only failure at different replicates and asserts the
  bootstrap rows stay paired (s5). The subject-only positional check exists, but a mixed case can
  regress unseen, for example by reverting the reference to a2's `filled(survivors, k, truth)`,
  which appends at the end. The code is aligned today (one `order` array), so the risk is a
  future regression.
- Fix: add s3 (a verdict flip) and s5 (subject loses `i`, reference loses `j != i`). Spy on
  `bootstrap` and assert that position `p` holds the same replicate on both sides.

### F9. LOW: a `MemoryError` outside `fit_one` is fatal, not a kill

- Where: `tests/studies/evidence/replication.py:305` (draw), `:326` (validate), `:341`
  (`_substitute` redraw), and the checkpoint `pickle.dump` at `:355-356`.
- Scenario: OQ2 and `method-benchmarking.md` ("A `MemoryError` in a worker is a kill") cover only
  the `fit_one` call. A large draw or redraw that exhausts memory raises `MemoryError` in the
  worker, which propagates as fatal. The marker stays, and the next run counts it as a kill.
- Fix: wrap the whole of `_fit` (draw, fit, validate, substitute) in the `MemoryError` to
  `os._exit(MEMORY_EXIT)` translation when a directory is set, or narrow the doc sentence to "in
  the fit".

### F10. LOW (partly inferred): classifier edges a study can hit

- `LongitudinalError` is recorded wherever it is raised (`_failures.py:45-52`), and some sites
  are configuration refusals rather than data refusals. One example is
  `longitudinal/sequential.py:2105`, "horizon {horizon} is outside 1..n_times". A configuration
  error fails every replicate. The 20-prefix stops it only in a cell of 20 or more replicates. In
  a smaller run (`--replicates 10`) it is refused by "every replicate failed" or, per cell, by
  `reconcile` after the reference phase. This fails closed but wastes the reference run (plan
  review n4 accepted the same for R).
- Inferred, not exercised: a library error raised inside a nested joblib call within a `cleverly`
  fit reaches the worker with `joblib` frames innermost, so it is fatal. The same error at inner
  `n_jobs=1` is recorded. Plan review m1(d) asked for a test and a documented limit, and
  neither exists. The `_failures` docstring documents only the `check_array` limit.
- Fix: document both limits next to the m11 limit. Optionally, split `LongitudinalError` call
  sites that are configuration refusals into `MethodConfigurationError`.

### F11. NIT: the inventory and the identity evidence

- `RM39b-inventory.md` omits `canonical_composite_drtmle`. That module is independent: it passes
  `reference_input`, and its sample comes from the oracle law in `comparator_columns`.
- The identity evidence exists only in the session scratchpad (`identity-*/`, `ida-*.log`). It
  covers 65 study directories, all at `r2`. Plan section 9 asked for `RM39b1-identity.log` in
  the plans repo, which is absent. Plan M7 asked for five studies at 21 replicates with the real
  prefix, and no such run exists. The prefix-1 run does exercise the two-call split, so the
  substance holds. Commit the log, and say in the inventory that it covers the branch heads that
  were merged, not `dbd8f27` itself.

### F12. NIT: small mismatches

- `replication.py:486` tests `len(head) == SYSTEMATIC_PREFIX` while the first call ran `prefix`
  keys. Any `_prefix` other than 20 therefore disables the systematic stop. This is harmless for
  the identity tool, but name it in the `_prefix` comment.
- The zEpid `invalid_result` records `call = "none"`, and the Python phase writes `""`.
- `method-benchmarking.md` says "the first 20 ... Python replicates, of one scenario". For a
  multi-scenario key the cell is the `;`-joined set.
- `architecture-invariants.md` names the private `cleverly.validation._failures.recordable` in a
  reader-facing page.

### F13. Information, not a defect: no study declares a failure bound

`grep failure_bound tests/studies/*.py` finds none, so `allowed()` is 0 for every
implementation. Under b1, any subject failure finishes the run, but every cell it touches reads
`bound exceeded`, and a gated study then refuses publication. The roadmap's "costs one replicate,
not the run" holds for the run, not for the verdict. A study must declare a bound before its run
for a failure to be survivable. That is the a2 rule, and the docs might say it once on the
b1 page.
