# RM45 plan: three library defects found by X42a

Source: `_x42/notes.md` items 1, 3 and 4. Library at origin/main 4e0f34ef.

## Defect 1: `support().to_frame()` raises IndexError on the sequential baselines

- Root cause: `src/cleverly/validation/longitudinal.py:290` (`LongitudinalDiagnostics.to_frame`)
  reads `row.epsilon[position]` for `epsilon_names = ("epsilon",)`. An untargeted baseline node
  (`SequentialGComputation`, `SequentialIPW`) has `step.fluctuation is None` and no SDR row, so
  `_longitudinal_stagewise` stores `epsilon=()` (line 636-641) and `converged=True`. The SDR branch
  of `to_frame` already omits the targeting columns, but only when every row has an SDR row.
- Fix: a fit with no fluctuation has no `epsilon` and no `converged` value, so the frame omits both
  columns, as the SDR frame does. A zero would claim a fluctuation that never ran, and
  `converged=True` would claim a solver verdict that never existed. When rows mix (not produced by
  any fit today) the missing cells are `nan` and `None`.
- `_longitudinal_stagewise` stops inventing `converged=True` for a node without a fluctuation.
  `LongitudinalStageRow.converged` becomes `bool | None`.
- Tests (`tests/unit/test_longitudinal_support_frame.py`): `to_frame()` on gcomp and IPW results,
  binary and categorical treatment, has no `epsilon` and `converged` columns and the other columns
  equal `.rows`; LTMLE keeps `epsilon` and `converged`; SDR keeps its five columns and none of the
  two. Deliberate-mutation control: the LTMLE frame's `epsilon` equals the fluctuation of the fit
  (nonzero witness), so a frame that drops the column for every fit fails.
- Docs: `LongitudinalDiagnostics` docstring; `docs/technical-reference/sequential-baselines.md`.

## Defect 2: `dataclasses.replace` raises on a declared design

- Root cause: `LongPanel.__post_init__` (`src/cleverly/study.py:1257`) stores
  `treatment_probabilities` as a tuple of pairs, and calls `.items()` on its input. `replace`
  passes the stored tuple back to `__init__`, so every `replace(panel, <any field>)` on a declared
  panel raises `AttributeError`, not only the field itself.
- The same pattern holds in three siblings: `PointTreatment` (`probability_columns` returns `None`
  for the stored tuple, so `DataError`), `TimeToEvent` (same), `LongitudinalTreatment`
  (`_node_probability_columns` and `_censoring_probability_columns` refuse the stored tuples,
  so `DataError`). `event` of `LongPanel` already round-trips.
- Fix: make each normalizer idempotent. A private helper reads a stored tuple of pairs back as the
  mapping it came from, and every `__post_init__` applies it before the existing check. The
  the constructor now also accepts the tuple of pairs a design stores (the form `replace` hands back), so the public input forms widen. Pairs that repeat a key, or hold an unhashable key, raise `DataError`, because a mapping cannot say them. The docstrings list the pairs form.
- Tests (`tests/unit/test_design_replace.py`): for each of the four designs, `replace(design)` with
  no change equals the design, and `replace` of each field that has a normalized storage form
  (`treatment_probabilities`, `censoring_probabilities`, `event`, `baseline`, `time_varying`,
  `times`, `treatment`, `grid`, `causes`, `adjustment`, `strata`) gives the design built directly
  with that value. A replaced `LongPanel` fits identically to one built directly.
  A mutation control: a replaced mapping changes the declared mechanism the fit reads.
- Docs: none beyond the docstrings (no reader-facing page states the limit).

## Defect 3: a `LongPanel` with no baseline covariate is refused

- Finding: this is not specific to the long layout. `LongitudinalData._build`
  (`src/cleverly/longitudinal/data.py:1306`) refuses `baseline=()` for the wide frame,
  `from_long_panel` and `TimeToEvent` alike, and `tests/unit/test_longitudinal_data.py:773` pins
  it. The brief said the wide layout works with `baseline=()`; it does not (checked).
- Why: below `_build`, `check_covariates` (`src/cleverly/data/validate.py:511`) refuses a fit
  with no covariate as `implementation_gap` and names X63. X63 part (c) in `docs/roadmap.md` is
  "a fit with no covariates: an intercept-only nuisance design", and X65 part (g) depends on it.
  I removed the `_build` guard on a scratch edit and the fit then stopped at `check_covariates`,
  so the guard is the front door of a library-wide scope limit, not a stray longitudinal check.
  Lifting it needs an intercept-only design for every learner and the X63 acceptance checks, which
  is a feature and not a remediation.
- Decision: keep the behaviour. `_build` raises `DataError` with `reason=IMPLEMENTATION_GAP`,
  `roadmap="X63"` and a message that says what is missing. No new X id: X63 part (c) already
  holds the request. Its text names the longitudinal layouts.
- Tests: the refusal on the wide frame, the long panel and `TimeToEvent` carries the code and the
  roadmap id; the refusal fires before any learner.
- Docs: `docs/roadmap.md` X63 part (c); `docs/user-guide/longitudinal.md` "What the reader
  refuses"; `docs/technical-reference/scope-and-refusals.md` ("Not written yet").

## Checks

ruff format and check, mypy, `python -m tests.prose` (then `--update` and `accepted:` reasons),
`nox -s docs`, targeted tests, the fast suite. No study should move: the edits touch the support
frame, design normalization and a refusal message, none of which a registered study reads for a
result.

## Outcome (2026-10-15)

- Library commit 77c9ac3b on claude/project-thread-eimhlw. All three defects fixed or named.
- Defect 3 decision: kept as a refusal and named `implementation_gap` with roadmap X63 part (c). No
  new X id was needed, because X63 (c) already holds "a fit with no covariates" and X65 (g) depends
  on it. The brief's premise that the wide layout accepts `baseline=()` was wrong: `_build` refuses
  it on every layout, and `check_covariates` refuses the point-treatment fit the same way.
- Checks: ruff format and check clean, mypy clean (123 files), `tests.prose` clean after one
  judged row (evidence.md paragraph-length, an unjudged finding already on main), sphinx `-W`
  build (run as `sphinx-build` because `nox` is not installed and installs need a network) gave
  183 warnings, all intersphinx labels and glossary terms from the offline sandbox. Fast suite:
  23057 passed, 460 skipped, 1 failed. The failure is
  `tests/e2e/test_ctmle.py::TestDownstreamMachineryStillWorks::test_but_oat_reports_the_table_from_its_own_fits[per_arm]`.
  It fails identically on origin/main 4e0f34ef, so it is not an RM45 effect: the per-arm
  outcome-adaptive `describe()` sentence now ends with "No stacked interval (X58) ..." after
  commit 50f039e4, and the test compares the old sentence.
- No registered study reads the changed paths: no module under `tests/studies` calls the
  longitudinal `support().to_frame()`, `LongitudinalStageRow.converged`, or `replace` on a design,
  and the new normalizer branch runs only on a tuple of pairs, which was refused before.

## Review follow-up (2026-10-15)

The review's SHOULD-FIX is done: `_stored_pairs` raises `DataError` for a repeated or unhashable key, and `tests/unit/test_design_replace.py` pins both on every affected design, including the nested and censoring forms. The `LongitudinalDiagnostics` docstring now names IPSI and the mixed-row fill. The merge of origin/main (db00dea1) removed the stale `evidence.md` ledger row, because main split that paragraph.
