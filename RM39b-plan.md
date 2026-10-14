# RM39b plan: the Python phase records a fitting failure (rev 2)

Row: `docs/roadmap.md#rm39-keep-a-study-run-alive-through-a-failed-replicate`, part b. Parent
plan: `RM39-plan.md` (rev 3.2) section 5 and its orchestrator decisions (Q1-Q9, B3, Q-d). The a2
plan (`RM39a2-plan.md`, rev 2) is the model for the shape of records, accounting and artifacts.
This file makes section 5 an implementation plan against `origin/main` at `227cf50b` (RM39a2
merged as #281). Where this file and `RM39-plan.md` section 5 disagree, this file holds, and
section 12 lists each difference with its reason. Binding decisions are not re-opened: Q1-Q8,
B2, B3, M1-M3, Q-d.

Branch: `claude/rm39b-2cuzj7` in `esbraun/cleverly-tmle` (the session's pinned branch, in place of
`agent/beta-rm39b`).

## 0. What b delivers, in one paragraph

A numerical or fitting error in a `cleverly` fit costs one replicate, not the run. Every Python
replicate loop of a registered study goes through one helper, `fit_replicates`. The helper
classifies an exception in the worker by the Q6/B3 lists, records the recordable ones in the a2
record shape, checkpoints each finished replicate under the a1 resume key, retries a killed
worker once, and stops on a systematic prefix. The summary step accounts for subject failures
with the a2 bound and the worst-case rules, extended to the subject side of the paired legs.
`CoverageStudy` applies the same classifier (today it swallows every `Exception`) and gains a
checkpoint hook. The zEpid runner records its own failures in the R harness's file shape. With no
failure, every artifact is byte-identical to today and no new file is written.

## 1. Two PRs (proposal; question Q-b1 in section 11)

The inventory (section 13) counts 62 primary `draw_and_fit` loops and 58 property loops (48
hand-rolled `map_parallel` loops, 9 `run_cells` studies, 3 mixed, 2 shared generators). One PR
would touch about 140 files. The split follows the a1/a2 precedent: each part stands alone and
leaves every artifact byte-identical.

| PR | scope | stands alone because |
| --- | --- | --- |
| **RM39b1** | `replication.py` (`fit_replicates`, checkpoints, kill retry, systematic prefix); the shared classifier in `src`; `CoverageStudy` policy and checkpoint hook; every primary `draw_and_fit` loop; the driver's Python-phase records; subject-side accounting in `failures.py`; zEpid runner; docs; roadmap status | a property loop still treats every error as fatal (as today); `run_cells` still refuses a failed replicate through `require_complete` |
| **RM39b2** | every property loop through `fit_replicates`; `failed_replicates` stamped by the helper; `FAILURE_BOUND` per property module; `require_complete` -> `require_accounted`; property worst-case legs; `property-failures.csv` and `property-failure-accounting.csv`; red-cell ledger; the RM39 row leaves the roadmap | builds on b1's helper and records |

Default if the orchestrator prefers one PR: the same work in the same order on one branch, with
b2's steps after b1's in one PR.

## 2. What ships today (verified at `227cf50b`)

| where | behavior |
| --- | --- |
| `src/cleverly/utils/parallel.py:29-52` `map_parallel` | joblib `Parallel(n_jobs, prefer)` with `delayed`; serial when `n_jobs == 1` or one item; tuple payloads splatted; results in input order |
| `src/cleverly/validation/simulation.py:681-768` `run_replication` | draw, fit and record build in one `try`; `except Exception` returns `ReplicationFailure(replicate, seed, error_type, message)` |
| `:770-821` `CoverageStudy.run` | `map_parallel(self.run_replication, ...)`; raises only when every replicate failed |
| `tests/studies/evidence/properties.py:224-285` `run_cells` | one `CoverageStudy` per cell; drops failures and stamps `failed_replicates = result.n_failed` |
| `:471-527` `require_complete` | refuses any `failed_replicates > 0` or short cell; called by `summarize_cells` (:582), `property_verdicts._at_verdict_budget` (:634), `repeated_crossfit_properties.py:201` |
| primary `draw_and_fit` (62 loops) | `map_parallel(_replicate, payloads)`; worker draws, builds the sample frame and truth row, fits, returns `(sample, truth, rows)` (shape P1), a truth list (P1'), or rows only (P2). No `try` |
| `tests/canonical/regenerate.py:810-843` `_python_phase` | caches `samples.csv.gz`, `truth.csv`, `python-rows.csv.gz` in the scratch keyed by `run_key` (:338-346); all-or-nothing; a rows-only study is never cached |
| `tests/studies/evidence/failures.py:181-186` `reconcile` | refuses a subject failure: "Python-phase failures arrive with RM39b" |
| `failures.py:794-815` `paired_accounting` | reference failures only (`lost["implementation"] == record.reference`) |
| `tests/canonical/zepid_cvtmle/run_zepid_cvtmle.py:114-131` | `ProcessPoolExecutor.map(_fit_one, groups)`; no `try`; asserts `len(rows) == len(groups)`; no failures file |
| `regenerate.py:924-940` `_reference_failures` | reads `<output stem>.failures.csv` when present, for any interpreter |
| property loops with own failure handling | `few_cluster_crossfit_properties.py:124-134`, `clustered_few_cluster_properties.py:215-233` catch `Exception` and count `failed_replicates`; eight `failure_probe` functions catch for a probe only |

## 3. The classifier (`src/cleverly/validation/_failures.py`, new, private)

`recordable(error: BaseException) -> bool`, in this order (Q6, B3, m11):

1. `KeyboardInterrupt`, `SystemExit`, `MemoryError`, `CapabilityError`,
   `MethodConfigurationError`, `TypeError`, `AttributeError`, `NameError`, `ImportError`,
   `AssertionError`: False. Checked first, because the two `cleverly` classes subclass
   `ValueError`.
2. `DataError`, `LongitudinalError`, `numpy.linalg.LinAlgError`, `FloatingPointError`,
   `ZeroDivisionError`, `OverflowError`: True.
3. A `ValueError` or `RuntimeError` whose class is exactly one of the two (not a subclass), and
   whose innermost traceback frame's module (`frame.f_globals["__name__"]`) is `numpy`, `scipy`,
   `sklearn` or `statsmodels` or a submodule: True.
4. Everything else: False.

- Chain rule (m11): only the exception itself is read. `__cause__` and `__context__` are ignored,
  so `raise DataError(...) from e` is a `DataError`, and a library `ValueError` re-raised by
  `cleverly` as `RuntimeError(...)` without `from` reads `cleverly` frames innermost and is fatal.
- Known limit (m11, documented): a library check that detects an upstream `cleverly` bug (a
  `check_array` on a NaN that `cleverly` produced) is recorded by the detecting module. The
  systematic stop and the bound limit it.
- `failure_call(error) -> str`: `module:function` of the innermost frame, for the record.
- Imports of `CapabilityError`, `MethodConfigurationError`, `DataError`, `LongitudinalError`
  are verified at implementation against `cleverly.exceptions` (or wherever they live); a class
  that does not exist is a plan error to report, not to invent.
- The classifier runs inside the worker (m11), because joblib re-raises in the parent with joblib
  frames innermost.

## 4. `CoverageStudy` (public API, `src/cleverly/validation/simulation.py`)

- `run_replication`: the draw moves out of the `try` (a law error is fatal). The fit, `_select`
  and the record build stay inside. `except Exception as error`: if `recordable(error)`, return
  `ReplicationFailure`; else re-raise. `_select`'s `KeyError`/`TypeError` and a record build's
  `AttributeError` now raise, which is what the comment at `:556-560` and the docstring of
  `_select` already argue for.
- `ReplicationFailure` gains `call: str = ""` (the innermost frame). Numpydoc updated.
- `ReplicationCheckpoint` (runtime-checkable `Protocol`, exported from `cleverly.validation`):
  `load(replicate: int) -> tuple[ReplicationRecord, ...] | ReplicationFailure | None` and
  `save(replicate: int, outcome) -> None`. `save` is called in the worker process right after the
  replicate finishes, so an implementation must be picklable. Members are plain methods, so the
  Python 3.11 `isinstance` trap (AGENT-BRIEF) cannot arise.
- `CoverageStudy(..., checkpoint: ReplicationCheckpoint | None = None)`: `run` loads every
  replicate first, sends only the missing ones to `map_parallel`, and merges in replicate order.
  The seed of a loaded outcome must equal the planned seed, else it refuses ("checkpoint holds
  replicate i under another seed").
- Docs: changelog entry (behavior change: a non-recordable exception now raises), the user-guide
  validation page section on failed replications, numpydoc for the new parameter and protocol,
  one example with an in-memory dict checkpoint (fast tier, explicit learners).
- Tests (`tests/unit/test_simulation*.py`): each class of the three lists, the subclass ordering
  (a `CapabilityError` raises although it is a `ValueError`), the innermost-frame rule with a
  real `numpy` raise and a `cleverly`-raised `ValueError`, the `from` chain rule, a draw error
  raises, checkpoint resume gives equal records, a seed mismatch refuses.

## 5. `fit_replicates` (`tests/studies/evidence/replication.py`, new)

```python
def fit_replicates(
    keys: Sequence[Hashable],
    fit_one: Callable[[Hashable, Any], Any],
    *,
    draw: Callable[[Hashable], Any] | None = None,
    n_jobs: int,
    label: str,
    implementation: str,
    cell_of: Callable[[Hashable], str],
    replicate_of: Callable[[Hashable], int],
    seed_of: Callable[[Hashable], int | None] = lambda key: None,
    checkpoint: Path | None | Literal["ambient"] = "ambient",
) -> Outcomes
```

- Worker (module-level, picklable): if a checkpoint holds the key, return it. Else write
  `<id>.started`, call `drawn = draw(key)` (outside any classification: a draw error is fatal),
  then `value = fit_one(key, drawn)`. A recordable exception from `fit_one` becomes a `Failure`
  (a2 record fields: `group_id`, `scenarios` = `cell_of(key)`, `replicates` =
  `replicate_of(key)`, `attempt`, `class = "fitting_failure"`, `stage = label`, `call`,
  `message` with `\r`/`\n` replaced, `seed`). Any other exception propagates. The worker saves
  `(drawn, value)` or `(drawn, failure)` with `pickle` to `<id>.pkl` (write to a temp name, then
  `os.replace`), deletes the marker, and returns it.
- `<id>` is `sha256(canonical(key))[:20]` (`regenerate.canonical`).
- `Outcomes`: `drawn` (one per key, in key order, `None` when `draw` is None), `values` (the
  successes, key order), `failures` (a `DataFrame` with `FAILURE_COLUMNS`, `implementation`
  filled), and `succeeded(key)`.
- Systematic prefix (Q2): keys are partitioned by `cell_of`; the first 20 keys of each cell in
  key order run first, as one `map_parallel` call; if every key of some cell's prefix failed, it
  raises `SystematicFailure` (a `RuntimeError`) naming the cell, `label` and the first message.
  The remaining keys run as a second call. Results are reassembled in key order, so the output is
  the one `map_parallel` call's output (each replicate depends on its own seed only). A cell with
  fewer than 20 keys never triggers; the bound covers it.
- Every key of every cell failed: `RuntimeError("every replicate of <label> failed; first: ...")`.
- Checkpoint root: `checkpoint="ambient"` reads `replication.CHECKPOINT_ROOT`, a
  `contextvars.ContextVar[Path | None]` that `regenerate.main` sets to
  `<scratch>/checkpoints` for the duration of the run (the scratch path is already
  `runs_root()/slug/digest(run_key)[:12]`, the a1 resume key, m8). Outside the driver it is
  `None`: no checkpoint, no marker, and a kill is fatal as today. An explicit `Path` wins. The
  directory is `<root>/<implementation>/<label>/`; a `label` reused within one run refuses.
- Kill retry (Q7, a1 3.5): with a checkpoint directory, a `joblib` `TerminatedWorkerError` or a
  `BrokenProcessPool` is caught. Keys with a marker and no `.pkl` are killed. Each killed key runs
  once more, alone, in a fresh `ProcessPoolExecutor(max_workers=1)` (never in the parent), then the
  rest resume at `max(1, n_jobs // 2)`. A key killed twice stops the run with "replicate <key> of
  <label> was killed twice" (an `incomplete` stop). Without a checkpoint directory the error
  propagates. `--fresh` already deletes the scratch phase; it also deletes `checkpoints/`.
- A `MemoryError` is fatal (Q6), unlike R's memory-exhaustion-as-kill: a Python `MemoryError` is
  raised in the worker, not a kill; the run stops and names the key.
- Warnings: unchanged; the helper does not filter them.

Tests (`tests/unit/test_replication.py`): no-failure output equals `map_parallel`'s; a recorded
failure keeps the draw and yields one record with every field; a non-recordable error propagates
with its original class from a joblib worker; the systematic stop fires at 20 and not at 19; a
checkpoint resume skips fitted keys (counted by a side-effect file) and returns equal outcomes; a
killed worker (`os._exit` in the worker on the first attempt, keyed by a marker file) is retried
alone and the run completes; a key killed twice stops; a duplicate label refuses; the ambient root
is `None` outside `main`.

## 6. Primary `draw_and_fit` migration (b1)

- Each worker splits into `draw(key) -> (sample_frame, truth)` (P1; a truth list for P1'; `None`
  for P2) and `fit_one(key, drawn) -> rows`. The bodies move unchanged; only the boundary is new.
  Shared helpers (`canonical_cvtmle.fitted_rows`, `multi_arm_common.draw_and_fit`,
  `categorical_longitudinal_common.draw_and_fit`, `weighted_longitudinal_common.draw_and_fit`,
  `_learned_rule_law.draw_and_fit`) migrate once and carry their users.
- `label="primary"`, `implementation=STUDY.implementation`, `cell_of` = the scenario,
  `replicate_of` = the replicate, `seed_of` = the module's own seed function where one exists.
- Return value: `PhaseResult(rows, samples=None, truths=None, failures=None)` (new dataclass in
  `replication.py`) replaces the triple and the bare frame. Samples and truths come from every
  key's `drawn`, so the reference fits every replicate, including those the subject failed
  (pairing drops it later, as in a2).
- Callers: `regenerate._python_phase`, `replay_committed.py:108`, `learned_rule_run.py:87`,
  `declared_run` (through `main`), and any test that unpacks a triple (found by grep at
  implementation).

## 7. The driver and the summary step (b1)

- `_python_phase`: stores `failures` in `_Phase.subject_failures` and caches it as
  `python-failures.csv` beside `python-rows.csv.gz` when non-empty. A cached phase reads it when
  present. A rows-only study now caches its rows too (its scratch was always keyed).
  `_claim_scratch` lists `python-failures.csv` and `checkpoints/` among the cached names.
- `recorded = concat(subject_failures, reference_failures)` sorted by implementation and group id;
  every existing consumer (`validate_replicates`, the three accounting calls, the write of
  `failures.csv`, the manifest) receives it.
- `failures.reconcile`: the subject refusal (`:181-186`) is deleted. Everything else holds.
- `failures.truth_accounting`: unchanged; it already applies the subject rules (m13) to any
  implementation's truth cell.
- `failures.paired_accounting` and `paired_legs`: accept failures of either side. For a cell,
  `failed_subject`, `failed_reference` and their union. Candidates (B2, extended by symmetry):

  | leg | subject failures | reference failures (a2, unchanged) |
  | --- | --- | --- |
  | similarity | vertex splits of the paired difference over the union, pooled-SD margin held | same |
  | RMSE ratio | subject errors at the survivor error farther from 0 (j = 0 or k at the vertex) | reference best case: estimate = truth |
  | coverage difference, coverage superiority | subject `covered = 0` | reference `covered = 1` |
  | calibration excess | subject failed SEs at the survivor max with estimates at the survivor mean, and at the survivor min with estimates at each vertex split (the a2 truth-row SE-ratio rule) | a2 B2 candidate set |

  A replicate both sides failed takes the subject's worst and the reference's best. The
  informative-failure witness is computed for each side whose failures are non-empty; with both,
  the witness columns hold the subject's witness and a second accounting row per leg carries the
  reference's (the `implementation` column says which).
- `hook_accounting`: unchanged; it already counts any failure.
- `red_cells`, `claims.py`, `document.py`: no change expected; a test runs a synthetic subject
  failure through `red_rows` and `findings` and requires an owner row.
- Tests: reconciliation accepts subject records; mutation controls, each red under b1 and green
  under the complete-case rule: (s1) an RMSE non-inferiority cell that passes only because the
  subject's failed replicates were its worst; (s2) a coverage-difference cell whose subject
  failures sat on misses; (s3) a calibration cell that passes only because a subject failure
  sat at a spread extreme; (s4) a cell with both sides failing on one replicate. A driver test runs
  a toy study end to end with one subject failure: `failures.csv` holds it, the reference still
  fitted that replicate, the paired row reports one dropped replication.

## 8. zEpid runner (b1)

- `run_zepid_cvtmle.py` gains `_recordable(error)`: a self-contained copy of section 3 (the image
  installs zEpid, not `cleverly`). Its class lists name only exceptions importable in the image:
  the `cleverly` classes are absent (zEpid cannot raise them), so the copy keeps rules 1, 2
  without the `cleverly` names, and 3 with `zepid` added to the library modules (Q-b: the
  comparator package counts as a recordable origin).
- `_fit_one` wraps the fit and record build; a recordable error returns a record dict in the R
  harness's file columns (`FAILURE_COLUMNS` minus `implementation`), `attempt = 1`, `stage =
  "zepid fit"`. `main` writes successes to the output and the records to
  `<output stem>.failures.csv` only when one exists, and its count check becomes
  `rows + failures == groups`. `_reference_failures` already reads that file for any
  interpreter, so the driver needs no change.
- A parity test asserts that the copy's lists equal `cleverly.validation._failures`' lists minus
  the `cleverly` classes, plus `zepid`.
- Provenance: `run_zepid_cvtmle.py` is a gated reference file (`52208a9c...bdb`). One ledger row,
  result-neutral, with an old/new witness: the runner at `227cf50b` and at the PR head on 3
  replicates of the study's own inputs in its image, identical bytes. That run needs Docker, so it
  goes to the Study queue for the local thread (section 10).
- Kill retry and checkpoints for zEpid: none. a1 (n21) keeps a Python reference on the
  one-container path with its stamped `reference-results.csv`; one zEpid fit takes seconds.
  Section 12 records the deviation from "the isolation ... of parts a1 and a2".

## 9. Byte identity (b1 and b2)

- A script `tests/canonical/python_phase_identity.py` (not a fast test): for each registered
  study, run `draw_and_fit(replicates=2, n=<declared n or 200, whichever is smaller but at least
  the study's floor>, n_jobs=4)` in two venvs, the base worktree at `227cf50b` and the head, and
  compare samples, truths and rows with `pandas.testing.assert_frame_equal(check_exact=True)`.
  The cloud runs it in the background (Python only). Every study must read `identical`; a
  difference stops the row and is reported. The log is committed to the plans repo as
  `RM39b1-identity.log`.
- b2: the same script gains a property mode for the modules with a `budget=` argument (at budget
  2) and for `run_cells` studies through their `sampling_batches()` at 2 replicates per cell.
  Modules without either are covered by the structural rule (the worker body is unchanged and
  `fit_replicates` returns `map_parallel`'s list without failures, which `test_replication.py`
  asserts).
- Both PRs: the fast suite's recompute tests read the committed artifacts unchanged.

## 10. Order of work and the Study queue (b1)

1. Classifier, `CoverageStudy`, their tests and docs.
2. `replication.py` and its tests.
3. `failures.py` subject-side legs, the driver, the toy end-to-end test.
4. Migrate the five shared helpers, then the remaining primary loops, grouped by shape; run each
   touched module's fast tests after each group.
5. zEpid runner, parity test, provenance row with "witness pending".
6. Identity script; run it in the background against the base worktree.
7. Docs: changelog, `docs/user-guide` validation page, `method-benchmarking.md` (a Python fitting
   failure is recorded under the class lists; the stage is the `fit_one` call; the draw is
   fatal), `testing-strategy.md` "Resume a study run" (Python checkpoints and `--fresh`),
   `how-to-read.md` (`failures.csv` may hold subject records), roadmap part b split into b1
   (delivered) and b2 (open). Prose ledger, `nox -s docs`.
8. ruff, mypy, fast suite (background). Push; open the PR.
9. Queue for the local thread: zEpid old/new witness (one Docker image, minutes).
10. Opus high implementation review; remediation; CI green; merge. Then b2 from the new main.

## 11. Questions for the orchestrator

- Q-b1: two PRs (b1, b2) as in section 1? Default: yes.
- Q-b2: subject-side worst cases in section 7 are the a2 subject rules applied by symmetry. They
  are stricter than complete-case pairing and need no new proof. Adopt? Default: yes.
- Q-b3: the ambient checkpoint root (section 5) instead of an explicit `checkpoint=` argument on
  every `draw_and_fit` and `generate_property_rows` (about 120 signatures). An explicit `Path`
  still wins. Default: ambient.

## 12. Differences from `RM39-plan.md` section 5

| section 5 | here | why |
| --- | --- | --- |
| one PR `agent/beta-rm39b` | b1 and b2 on the session branch | about 140 files; each part stands alone byte-identically (Q-b1) |
| classification in a `ValueError` rule "judge a plain `ValueError` by the module that raised it" | rule 3: exact `ValueError` or `RuntimeError`, innermost frame | B3 wording; a subclass of `ValueError` defined elsewhere is not "plain" |
| no stage | the draw is outside classification, `fit_one` inside | the sample must reach the reference after a subject failure, and a law error is a bug (the a2 stage rule) |
| `generate_property_rows(n_jobs=..., checkpoint=...)` plumbs the cache | the ambient root, explicit `Path` wins | Q-b3 |
| zEpid gets a1/a2 isolation | records only; no checkpoints or kill retry | a1 n21 keeps the Python reference on the one-container path; fits take seconds |
| property verdicts apply 4.5 | b2 | split |

## 13. Inventory at `227cf50b` (summary; full lists in the PR body)

| shape | count | examples |
| --- | ---: | --- |
| P1 triple worker | 35 | `canonical_tmle._replicate` (:280-293), `canonical_drtmle`, `canonical_mar_tmle` |
| P1' truth-list worker | 15 | `canonical_ltmle`, `canonical_longitudinal_mtp`, two common helpers |
| P2 rows only | 12 | `canonical_full_refit_bootstrap`, `default_bands`, `fitted_rows` users, `_learned_rule_law` |
| property A: `run_cells` only | 9 | `canonical_properties`, `multi_arm_drtmle_properties` |
| property B: batch plus a side loop | 3 | `multi_arm_tmle_properties`, `ctmle_oat_per_arm_properties`, `repeated_crossfit_properties` |
| property C: thin adapters over 2 generators | 4 | `categorical_ltmle*`, `weighted_ltmle*` |
| property E1 plain | 35 | `drtmle_properties`, `mar_tmle_properties` |
| property E2 plain plus a probe | 7 | `point_survival_properties` |
| property E3 own failure counting | 2 | `few_cluster_crossfit_properties`, `clustered_few_cluster_properties` |
| property E4 stratified | 4 | `stratified_tmle_properties` |

E3's `except Exception` counting is replaced in b2 by the classifier; its committed rows record
`failed_replicates = 0`, so nothing moves.

## 14. Rev 2: the plan review (`RM39b-plan-review.md`), folded

Every finding is adopted. Where this table and sections 0-13 disagree, this table holds.

| finding | fix | where |
| --- | --- | --- |
| B1 reference input from the subject fit | the worker split keeps today's body: `draw(key)` returns only the raw draw `fit_one` needs (frame and truth); `fit_one(key, drawn)` returns today's triple (reference sample, truth row, rows) unchanged. A module declares `REFERENCE_INPUT_FROM_FIT` (the 23+ studies of the review's table, recounted by an AST scan committed as `RM39b-inventory.md`). Independent module: a failed key's reference sample and truth row come from `reference_input(key, drawn)`, a function factored out of today's body, and the identity script shows its bytes equal the triple's. Dependent module: a failed key leaves `samples.csv.gz` and `truth.csv`, and the driver writes one induced reference record per failed key (class `paired_input_missing`, stage `subject fit`, message names the subject's group id). `canonical_cde_tmle`'s fit-before-sample body is reordered and witnessed. `tmle_mar_arm_indexed_cvtmle`'s probe (replicate 0): `probe_audits` records the probe gap as a failing audit row when replicate 0 failed (no R edit). Two toy end-to-end tests: independent and dependent | 6, 7 |
| M1 hooks, claims and probes | `hook_accounting` splits rows by implementation with that side's bound, and refuses a `None` label; `account_failures` of `canonical_drtmle`, `canonical_multi_arm_drtmle`, `canonical_composite_drtmle` and `canonical_mar_arm_indexed_cvtmle` count the fits each audit's side lost; `learned_rule_cvtmle*` keep `failures not accountable` (stated); `claims.py` splits `subject_failures` and `reference_failures`, and the score-audit pairing accepts subject-failure keys; `probe_audits` reads reference records only. Pattern hunt over `failures.py`, `claims.py`, `red_cells.py` for `record.reference` and `missing_fits`. One synthetic subject-failure test per hook study and one claims recompute test | 7 |
| M2 both sides fail | paired gate red when `subject_failed > allowed(subject)` or `reference_failed > allowed(reference)`; aligned construction over the index sets S-only, R-only, both (each side real where it survived, filled where it failed); calibration excess takes the product of the subject's `k_s + 2` and the reference's `3(k_r + 2)` candidates, cost stated (1,452 bootstraps per cell at 20 + 20); RMSE takes one candidate (all subject fills at the survivor farthest from truth). Controls s5 (misalignment), s6 (product), s7 (bound attribution). Docs name the subject-side fills and the range assumption | 7 |
| M3 kill retry | with a checkpoint directory every fit runs in a joblib worker: `Parallel(n_jobs=max(2, jobs))`, never the parent (results are invariant to `n_jobs`, `test_parallel_invariance.py`). Retry through joblib (cloudpickle), not `ProcessPoolExecutor`. Per-key `.kills` counts beside the marker: at start, each stale marker adds one kill and is cleared, with `.tmp` files; a key with a kill runs alone; a kill while alone stops the run. Tests at `n_jobs=1` and 2, with a closure `fit_one` and a lambda `cell_of`, comparing the retried value with an uninterrupted run | 5 |
| M4 checkpoint example | `DirectoryCheckpoint(path)` ships in `cleverly.validation` (one file per replicate, atomic `os.replace`); the protocol docstring says `save` runs in a worker; the example uses a temporary directory; `run_replication` has no checkpoint I/O (a private wrapper saves); test at `n_jobs=2` | 4 |
| M5 witness | one row per (table, cell, leg); `ACCOUNTING_COLUMNS` gains `subject_failed`, `reference_failed`, `witness_reference_error_on_subject_failed`, `witness_reference_error_on_shared`; `failed` stays the union; `how-to-read.md`, `method-benchmarking.md` | 7 |
| M6 zEpid | `determinism.py` gains a Python branch of `stage` that mounts the frozen and head runner and compares bytes; the RM39a2 witness test accepts the step a ledger row names; the runner gets the 20-group systematic prefix and the every-group-failed stop; `group_id` is `g%09d` over the sorted groups, `seed` is `NA`; a stub-`zepid` behavior test. Checkpoints and kill retry: decision OQ3 | 8 |
| M7 identity | `fit_replicates(..., _prefix=...)` private; the script sets it to 1 so the two-call split runs at 2 replicates, for every study; five studies of different shapes also run at 21 replicates with the real prefix; the full caller list (review M7) migrates, and `replay_committed` joins on surviving keys | 6, 9 |
| m1 | classifier tests: library `ValueError` subclass fatal, `NotFittedError` fatal, a numpy C error under a `cleverly` frame fatal, a joblib-re-raised error fatal, a Cython frame's module read; limits documented | 3 |
| m2 | decision OQ4 | 3 |
| m3 | decision OQ5 | 5 |
| m4 | `cell_of` returns the `;`-joined scenarios of a multi-scenario key (`canonical_cde_tmle`, `canonical_point_survival_policies`); the systematic cell is that set | 5, 6 |
| m5 | `--refresh-python` and `--fresh` delete `checkpoints/` (`shutil.rmtree`); P2 caches its rows under its own predicate; the run prints reused checkpoints per label | 7 |
| m6 | checkpoints are gzip-compressed (level 1) pickles of the fit output; `drawn` is not stored (the draw is a pure function of the key and is redrawn on resume) | 5 |
| m7 | `key_id` hashes `(implementation, label, cell_of(key), replicate_of(key))` with a local digest; no import of `tests.canonical` | 5 |
| m8 | doc targets: `docs/api/sensitivity-validation.md`, `docs/api/object-index.rst`, `docs/technical-reference/validation-methods.md`, `docs/architecture-invariants.md:478-482`, `method-benchmarking.md`, `testing-strategy.md`, the roadmap; no changelog file exists (the PR body carries the behavior change for the release notes) | 10 |
| m9 | b1 docs say only the primary phase records; E3's non-finite rule is a b2 decision, taken under OQ5's rule | 1 |
| m10 | the root is resolved in the parent from the driver's `_ACTIVE` context and passed to the workers as a `Path`; no second context variable | 5 |
| m11 | `seed` writes `NA` when unknown; `stage = "cleverly fit"`, and the label goes in `group_id` as `<label>/r%09d` | 5 |

### Orchestrator decisions (rev 2, 2026-10-12, taken by the row's cloud session under the progression rule)

- OQ1: an induced reference loss counts against the subject's bound in the paired gate. The
  reference's truth cells apply the worst-case legs to it but not the bound (the loss is not the
  reference's failure). The reference's bound covers its own failures only.
- OQ2: a Python `MemoryError` in a worker is a kill: no checkpoint, the marker stays, the key
  retries alone at half the workers, and a second one stops the run. Parity with a2 Q2. It is
  never recorded.
- OQ3: zEpid keeps the one-container path (a1 n21, already binding): records, the systematic
  prefix and the every-group-failed stop, with the driver's stamped `reference-results.csv` as
  its resume. The roadmap's part b acceptance row is corrected to say so.
- OQ4: yes. `super_learner.py:257` ("every learner in the library failed to fit") and
  `tmle.py:1687` (the realised split collapsed to one fold) raise `DataError`: both are caused by
  the data. Each gets a test. Other `RuntimeError` sites stay as they are.
- OQ5: a subject row with a non-finite `estimate`, `inference_estimate` or `std_error`, a
  non-positive `std_error`, or `ci_lower > ci_upper` is recorded as `invalid_result` (a2 2.4
  rules, shared code), and the systematic stop catches a constant cause.
- Q-b1, Q-b2, Q-b3: adopted as defaulted.
