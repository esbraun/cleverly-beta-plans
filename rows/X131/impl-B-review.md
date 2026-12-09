# X131 Part B implementation review

Reviewer: independent implementation review (Opus, medium effort), 2026-12-06.
Subject: cleverly-tmle `claude/project-thread-a3gr5k`, `git diff 7fec4e78 b2998041` (HEAD
`b29980416387752ada0c9b2885b6150fe97c6a38`), against `rows/X131/plan-B.md` (header reads "Rev 3";
reviewed as the rev the caller names as 4) sections 1-4, 6, 7, and, for the pilot driver, the
"Interaction sizes" paragraph of section 5 and `rows/X131/brief-b-p0.md`.

## Verdict

**Merge-ready after fixes.** The statistic, the split, the studentization, the one-sided p-value,
the arm coding, the seed derivation and the registry gating are correct, and the fast tests pass.
Three things need fixing first. Two shipped components can be broken with every test still
passing: the verdict's direction and the censoring run's array selection. The third is
time-critical: the P0 driver writes wrong sample seeds into its merged records. Fix it before the
P0 runner starts from the brief's pinned commit `b2998041`.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 3 |
| minor | 6 |
| nit | 7 |

## Commands run (quoted outputs)

All runs used `/home/user/cleverly-tmle/.venv/bin/python` with `OMP_NUM_THREADS=1`. Scratch work
was under `.../scratchpad/implB` and has been deleted. `git status --short` was empty after every
mutation and at the end.

1. `pytest -q tests/unit/test_local_calibration.py --durations=8` gave
   `24 passed, 1 warning in 20.76s`. The slowest test took 3.39 s, so the module is within the
   plan's "under 20 s" items.
2. `pytest -q -n 4 tests/unit/test_censored_pit.py tests/unit/test_survival_calibration_continuous_design.py tests/unit/test_survival_calibration_continuous_registry.py tests/unit/test_study_provenance.py tests/unit/test_test_tiers.py tests/unit/test_docs_map.py tests/unit/test_summary_coverage.py`
   gave `395 passed, 2 warnings in 76.79s`. Part A's design and registry tests still pass after the
   laws-module edit.
3. `pytest -q -n 4 tests/unit/test_estimator_contract.py -k "backend or Backend"` gave `44 passed`.
4. `pytest -q -n 4 tests/unit/test_documentation_prose.py tests/unit/test_documentation_links.py tests/unit/test_documentation_api.py`
   gave `7476 passed, 13 warnings in 25.20s`.
5. `ruff check` and `ruff format --check` on the changed modules reported `All checks passed!` and
   `39 files already formatted`. `mypy` on `diagnostics.py`, `_pit.py` and `_continuous.py`
   reported `Success: no issues found in 3 source files`.
6. Mutation harness. Each mutation was applied in place, `test_local_calibration.py` was run, and
   the file was restored:

   | mutation | result |
   | --- | --- |
   | M1 `split_rows` returns `order, order[: n // 2]` (train holds the test rows) | killed (`test_the_split_is_the_documented_one`) |
   | M2 studentize with `ddof=0` | killed (`test_the_statistic_matches_a_hand_computation`) |
   | M3 `p = Φ(t)` in place of `1 − Φ(t)` | killed (hand computation) |
   | **M4 `passed = p < LOCAL_LEVEL` (verdict direction inverted)** | **survived: `24 passed`** |
   | M5 arm code flipped (`1 − code`) | killed (`test_the_arm_reaches_the_reading_as_the_fit_s_code`) |
   | **M6 the local censoring run reads the survival arrays** | **survived: `24 passed`** |
   | **M7 `permute_x` made a no-op** | **survived: `24 passed`** |
   | M8 the `seed=` argument ignored | killed (`test_a_cross_fitted_fit_reports_both_readings`) |
   | M9 "where" deciles sorted by observed rather than predicted deviation | killed (`test_the_where_table_puts_the_miss_where_it_grows`) |
   | M10 both curves share one split (index dropped from the seed) | survived. The plan does not require distinct splits, so this is not a finding |
   | M11 `LOCAL_MIN_ROWS = 100` | killed (`test_too_few_rows_withhold_the_test`) |
   | M12 no `clone` per bin | survived. This mutant is equivalent: each bin's fit is predicted before the next refit, so not a finding |
   | M13 in-sample guard dropped | killed (`test_an_in_sample_fit_withholds_the_test`) |
   | M14 "where" covariates read from the wrong rows | killed (where-table test) |

7. Exact-null size on the shipped array path. This was 400 draws of the test module's
   `_null_draw` (n = 1000, covariate-dependent event and censoring), `_pit.local_reading` with
   `default_regressor()`, 4 processes:
   ```
   survival reject 0.0575 mean 0.003 sd 1.02
   censoring reject 0.0375 mean -0.043 sd 1.051
   seconds 99
   ```
   Both rates are within Monte Carlo error of 0.05 (SE about 0.011), and `t` is N(0, 1) to this
   precision.
8. Probe of the public function on the test module's cross-fitted fit:
   ```
   seed 0 t -0.6888427948391459 0.057767337850758764 passed None reason: No calibration covers this configuration, so the numbers are descriptive and the report states no verdict.
   after load t True
   seed -1 -> ValueError expected non-negative integer
   seed 1180591620717411303424 -> 0.4966873748114347 1180591620717411303424
   explicit default: False the verdict is calibrated with the default regressor
   n=199 ['too few rows to split: the local test needs at least 200', 'too few rows to split: the local test needs at least 200']
   n=200 [(100, 100, True), (100, 100, True)]
   no-estimator seeds 387698488 917326257
   ```
   `after load t True` means a reading is reproduced after `result.save()` and `cleverly.load()`.
9. Pilot driver smoke. `run --smoke --count 2 --jobs 3` took 17 s (3 chunks, 2.5 to 8.8 s per key).
   A rerun logged `todo=0 of 3`. Then `merge --count 2` and `summary` were run. The summary printed
   `"next": 0.55` for all three laws and copied `INT55` as `"selected": 0.55, "pilot": true`. The
   merged record:
   ```
   {'sample_seed': dtype('float64'), 'fit_seed': dtype('int64')}
   CINT@0.55__000-002.parquet uint64
   CINTc@0.55__000-002.parquet uint64
   INT55c@0.55__000-002.parquet int64
   16529396875106975744 16529396875106974903      # merged value vs part_a.sample_seed(...)
   ```
10. `python -m tests.docs_impact --base 7fec4e78` ended in `FAIL`. Its MISSING rows are
    `docs/user-guide/refutation.md`, `n_test`, `permute_x` and `same_half`. Every other routed page
    is `ok`.

## Findings

### Major

**MJ1. The licensed verdict has no test, and inverting it passes the suite.**
`src/cleverly/survival/diagnostics.py:1149` holds `passed = reading.p_value >= LOCAL_LEVEL`. The
only test that touches `passed` on the default path is `test_an_empty_registry_states_no_verdict`
(`tests/unit/test_local_calibration.py:465`), which checks `None`. Mutation M4 (`<`) survives. The
`scope_sentence` assignment and the `reason = resolution.sentence` branch are also untested.
CLAUDE.md asks for a deliberate-mutation control for any sign that can disappear. Remediation: add
a test that monkeypatches `interpretation.resolve` to return a licensed resolution for
`censored_pit_local`. Read one reading built to reject (the witness record swap of
`test_the_arm_reaches_the_reading_as_the_fit_s_code` gives `t > 3`, so it should give
`passed is False`) and one null reading (`passed is True`), and assert `scope_sentence` is the
resolution's sentence. Also assert that the `resolve` call receives
`CENSORED_PIT_LOCAL_INSTRUMENT`, the curve, and a configuration whose kind is the local kind.

**MJ2. The censoring run's array selection is duplicated and untested.**
`diagnostics.py:1113-1116` repeats Part A's selection (`:675-678`) and does not reuse it, although
plan section 3 says "reusing its array selection". No test reads the local censoring reading
against the retention arrays. Mutation M6, which points the censoring run at the survival arrays,
survives, and so would a swap of `retention_at_time` and `retention_through_time`. The study cannot
catch this either: per plan 5, its F and O cells call `_pit.local_reading` with arrays from
`part_a.fit_arrays`, not `local_calibration(result)`. Remediation:
1. Factor one `_curve_arrays(record, curve)` helper used by both `_reading` and `_local_reading`.
2. Add a test that `local_calibration(crossfit)[1].statistic` equals
   `_pit.local_reading(record.retention_at_time, record.retention_through_time, ..., "censoring", _covariate_matrix(crossfit), seed_unset(default_regressor(), model_seed), split_seed).statistic`,
   with the seeds derived as `_local_seed` does. Do the same for `[0]` with the survival arrays.
   This also pins the seed derivation end to end.

**MJ3. The P0 driver's merged records hold wrong sample seeds.**
`part_a.sample_seed` is a 64-bit unsigned value. `run_chunk`
(`tests/studies/survival_calibration_local_pilot.py:199-202`) builds each chunk with an inferred
dtype: `uint64` when a seed in the chunk is at least 2^63, and `int64` when all five are smaller.
That happens with probability 1/32 per chunk, so roughly 4 of P0's 120 chunks. `merge`
(`:280`) concatenates the chunks, and the mixed dtypes become `float64`. Command 9 shows the merged
`sample_seed` 16529396875106975744 against the true 16529396875106974903. Two consequences follow:
- the committed `p0-records.parquet` would record seeds that never drew a sample;
- `summarize`'s `distinct_seeds` (`:336`) counts rounded floats.

The brief pins the runner to `b2998041`, so this must be fixed before P0 starts, or the brief must
move to the fixed commit. Remediation:
- cast `sample_seed` to `uint64` in `run_chunk`;
- in `merge`, refuse any chunk whose `sample_seed` dtype is not `uint64`;
- in `merge` or `summarize`, recompute every row's `sample_seed` and `fit_seed` from
  `(stream, group, index)` and refuse a mismatch (this needs MN5's stream column);
- add a small unit check of `merge` on two synthetic chunks, one `int64` and one `uint64`.

### Minor

**MN1. Nothing tests that `permute_x` breaks the covariate link.**
Mutation M7 (a no-op) survives. If `permute_x` were broken, the study's M2 cell would read D1's
full power and go red as a blocker ("not shown to be covariate-borne"). That misdiagnoses a broken
control as a broken method. Separately, `_pit.py:638` permutes with
`np.random.default_rng(seed).permutation(n)`, the same permutation that `split_rows` draws for the
split. It does still decouple `X` from `c`, but it ties the control's randomness to the split.
Remediation:
- draw the permutation from a spawned child of `seed`;
- add a fast test on 8 to 16 `_treatment_draw` oracle draws: the shipped path rejects in most,
  `permute_x` in at most a few (the same shape as the 4(b) test).

**MN2. A negative `seed=` raises a raw `ValueError`.**
`local_calibration(fit, seed=-1)` raises `ValueError: expected non-negative integer` from
`SeedSequence` (command 8). The docstring (`diagnostics.py`, Raises) promises
`INVALID_DECLARATION` for a bad seed. Remediation: refuse `seed < 0` with `_invalid(...)` at
`:1225`, and add `seed=-1` to the refusal test's list.

**MN3. The conservativeness claim is stated as fact, with a mechanism that is not the plan's.**
- `docs/technical-reference/continuous-time-survival.md:748-750` says "the test is conservative,
  because each row's fitted curve was estimated without it and the leave-out error is negatively
  correlated with the row's own outcome".
- `LOCAL_CAVEATS` (`diagnostics.py:868`) prints "A correctly specified cross-fitted model's
  estimation error makes the test conservative" with every reading.

Plan 2.4 labels this an argument, "measured not proved", and so far it is measured only on an
unregistered 129-draw pilot. Its mechanism also differs: a correct model's error in a test row's
curve, fitted on training-half rows `l`, moves `c_i` against `c_l`'s noise, which `r̂` learned. A
row's own leave-out error is not negatively correlated with its own outcome. The house rule is
"missing fundamental theory blocks only the claim it affects". Remediation:
- reword both texts as a measured tendency, for example "in the pilot, correctly specified
  cross-fitted Cox fits read a mean t below 0; the study's F cells measure it";
- give the training-half mechanism, or no mechanism;
- leave the numbers to the study at registration.

**MN4. Two items plan section 1 sends to the docs are missing.**
- "Not offered: a local p-value at a chosen `x` ... the docs say why" (plan section 1). The
  technical-reference subsection does not say that no pointwise p-value is offered, or why: Zhao's
  Monte Carlo null needs a censoring model, and pointwise inference on `r̂` needs rates.
- Plan 2.2: "A covariate the fit never received is outside the test ... The docs say so." This
  appears only in the printed caveat, not in the technical reference.

Remediation: add two sentences to the subsection.

**MN5. The pilot's chunks and records carry no stream.**
`chunk_path` (`:194`) names a chunk by group and range only, and `RECORD_COLUMNS` has no `stream`
column. A `--smoke --count 5` run into the real output directory writes `<group>__000-005.parquet`
on the smoke stream. The real run would then skip that chunk, and `merge` would accept it silently.
The brief keeps smoke and real runs in separate directories, so this is a hazard, not a present
error. Remediation: add a `stream` column, and refuse in `run` (on an existing chunk) and in
`merge` any row whose stream is not `PILOT_STREAM`. Alternatively, put the stream in the chunk
file name.

**MN6. Handoff: `docs_impact` lists four MISSING rows (command 10).**
`n_test` is a public `LocalCalibration` field that the technical reference never names. Mention
it, or waive it. `permute_x` and `same_half` are private mutation literals and need waivers, and
`docs/user-guide/refutation.md` (routed by `_interpretation.py`) needs a waiver with a reason.
`nox -s docs` was not run in this review.

### Nits

**N1. `pit_reading` does not call `contributions`.**
`_pit.py:368-369` still repeats `_intervals` and `interval_bins`, while plan 3 says the two lines
are "factored out so both readings share one path". The behaviour is the same, but the code is
duplicated. `pit_reading` needs `observed` and `_mutation`, so either give `contributions` those
arguments or record why the code stays duplicated.

**N2. An explicit `regressor=default_regressor()` gets no verdict.**
The reading shows `default_regressor=False` and `OTHER_REGRESSOR_TEXT` (command 8). That is
defensible, but the docs do not say it. Either detect it (same class and `get_params()`) or state
it in the docstring.

**N3. A result with no estimator records a fresh random root seed.**
`_local_seed` (`diagnostics.py:1037`) draws one, so the withheld reading's `seed` changes on every
call (command 8: `387698488 917326257`) and does not reproduce anything. Record the explicit `seed`
when one is given, otherwise a fixed sentinel, or skip seed resolution on the withheld paths.

**N4. Test shapes differ from plan section 4 without a recorded reason.**
- Item 3 uses 20 draws at n = 300; the plan says 60 at n = 400.
- Item 5's too-few-rows and degenerate cases are tested at `split_test` level only. Through
  `local_calibration` they work: command 8 shows n = 199 withheld.
- Item 7's subtitle content is not asserted.
- Item 7's "plot result matrix gains the `LocalCalibration` source" is not done. The matrix is
  keyed by result family, and `CensoredPIT` is absent from it too, so it does not apply.

Note these in the PR body or the plan.

**N5. Prose details.**
- `docs/api/plotting.md:143-145`: the two inserted lines lose the list item's two-space
  indentation. A lazy continuation renders, but the source is inconsistent.
- `docs/user-guide/survival-exact-times.md:196`: "a table of the people whose places look least
  even" misdescribes the table. It sorts all held-out people into ten groups by how uneven their
  predicted places are, and the most uneven group is the one to read.

**N6. The regressor check accepts a class or a classifier.**
`callable(getattr(regressor, "fit"))` passes for the class `HistGradientBoostingRegressor`, which
then fails inside `seed_unset` or `clone`. It also passes for a classifier, which fails on a
continuous target. Consider `sklearn.base.is_regressor` plus an instance check. The plan only
requires fit and predict.

**N7. `names = tuple(data.names[3:])` (`diagnostics.py:1091`).**
This reads the layout of `data.names`; `data.baseline_names` already exists.

## Checks with no finding

- **Split statistic** (`_pit.py:565-668`):
  - `split_rows` gives a training half of `⌈n/2⌉` and a held-out half of `⌊n/2⌋` from one seeded
    permutation, pinned by the test against `default_rng(7)`.
  - `f_i = (c_i − w)ᵀ(r̂(X_i) − w)` is computed on the held-out half only.
  - `t = √m · f̄ / s_f` uses `ddof=1`, and `p = 1 − Φ(t)` (`stats.norm.sf`). This is one-sided and
    studentized over one direction of one split, as Kim and Ramdas Lemma 2.1 and Remark 2.4 and
    plan 2.3 require.
  - The regressor is cloned per bin and fitted on the training half only.
  - Exact-null size measured by command 7 is 0.0575 and 0.0375 on 400 draws.
  - The one-sided direction is right even for a regressor that learns the training mean: under H0,
    `E[f | D2] = 0` for any fixed `h`.
- **Withholds.**
  - fewer than 200 rows (`LOCAL_MIN_ROWS`): 199 is withheld, 200 runs 100/100;
  - zero or non-finite `s_f`: the `NO_DIRECTION_TEXT` path;
  - in-sample fits, with `IN_SAMPLE_TEXT`, `where=None`, `passed=None`;
  - `data is None`, with `NO_DATA_TEXT`;
  - no estimator, with `NO_ESTIMATOR_TEXT`.

  The texts and the order (data, then in-sample, then estimator) match plan section 1.
- **Arm coding.** `_covariate_matrix` uses `estimator._arms(data.treatment)[1]`, never the raw
  column. The test shows that string labels and 0/1 labels give identical `X`, equal to the
  oracle's 0/1 arm, and that zeroing the arm removes detection (`t > 3`, then `t < 2`). M5 is
  killed. Baseline columns are numeric by `TimeToEvent`'s validation (`data.py:129`).
- **Seeds.**
  - The root is the explicit `seed=` or the estimator's stored `random_state`. The engine always
    stores the resolved seed (`engine.py:994-998`, `:1036`).
  - `SeedSequence([root, 131, curve_index]).spawn(2)` gives the split seed and the regressor seed,
    and the regressor seed goes through `seed_unset`.
  - The reading records `seed`, and passing it back repeats the reading (test, plus command 8).
  - The reading reproduces after save and load.
  - With early stopping off, the default HGB's fit does not depend on its seed, and
    `n_iter_ == 100` at 24,000 rows is tested.
- **Registry gating.** A non-default regressor never calls `resolve`; the test patches it to
  `pytest.fail`. The default regressor calls
  `resolve(CENSORED_PIT_LOCAL_INSTRUMENT, curve, censored_pit_configuration(result, curve, local=True))`.
  Today no rows exist, so the reason is the registry's descriptive sentence (command 8). The empty
  registry gives `passed=None`. `censored_pit_configuration(local=True)` records the local kind and
  tag, and `_plain_inference` has the phrase. `_share_axis_problems` treats the local kind as a PIT
  kind (`_CENSORED_PIT_KINDS`); its test belongs to item 8, at registration.
- **Plan section 1 items 1-8.**
  - The `LocalCalibration` fields are a superset of the plan's: `n` and `covariates` are added.
  - It is exported from `cleverly.survival` and listed in `BACKEND_ROUTES` (`"field"`) and in
    `REPR_CLASSES`, with a fixture in `test_summary_coverage.py`.
  - `B = 10` is fixed.
  - The "where" table has ten deciles of `D(x)`, with predicted and observed masses and the mean
    and absolute mean of each covariate.
  - The default regressor's settings match plan item 5 exactly.
  - Refusals: longitudinal and continuous longitudinal raise `IMPLEMENTATION_GAP` naming X131;
    other results and `regressor=object()` raise `INVALID_DECLARATION`; a non-integer seed is
    refused.
- **Plan section 6.** `calibration()` dispatches a `LocalCalibration` or a tuple of them before
  the PIT path (`_diagnostics.py:524-533`). The plot draws one panel or two, and refuses `ax=` with
  the tuple, `regimen=`, `horizon=`, `cause=` and a reading with no table, all with
  `INVALID_DECLARATION`. Every other plot is untouched. No new `KINDS` entry or result class.
- **Plan section 7.** The roadmap's summary row and section, the technical-reference subsection
  and the Assessment-table pointer, `nuisance-learners.md` (which keeps the user-owns-learners
  lead), `validation-methods.md`, `api/methods.md`, `object-index.rst`, `api/plotting.md`, the
  user guides and the `calibration` dispatch are all updated. `index.md`, `evidence.md` and the
  method-evidence page wait for registration, as planned. Every other technical-reference
  statement checked against the code matches it: the 200-row floor, the "every held-out term is
  the same" withhold, the seed source, and no verdict for a non-default regressor.
- **Laws module.** `interaction_law` builds `INT55`, `INT55c` (event `gamma L1 L2`), `CINT` and
  `CINTc` (`gamma_c L1 L2` added to the censoring `eta_c` in both `draw` and `cumulative_hazards`).
  `Law.correct` is `False` for the censoring-interaction laws. The edit is float-identical for
  every Part A law: it adds `0.0`, and `INTERACTION` is unchanged when `gamma is None`. Part A's
  design and registry tests pass, and a Python module hash needs no provenance declaration.
- **Pilot driver against the "Interaction sizes" paragraph and the brief.**
  - Laws and gated runs: `INT55c`/survival, `CINT`/censoring, `CINTc`/censoring.
  - 200 keys per law and gamma; gamma ladder 0.55, 0.6, 0.7, 0.8; floor 0.85 (`>=`); otherwise
    redesign. A withheld reading counts as no rejection.
  - `INT55` is copied as 91/91 and not refitted. 120 chunks of 5 per round.
  - Chunks are written atomically (`.partial`, then `os.replace`), and a rerun skips them
    (`todo=0 of 3` in command 9).
  - `merge` refuses doubled, missing and extra chunks.
  - `summary` prints `selected`, `next` or `redesign`.
  - Streams `x131b-p0` and `x131b-smoke` are distinct from Part A's `x131-p0`, `x131-smoke` and
    `x131-<cell>`, and the group labels (`CINT@0.55`) are distinct too.
  - Each fit is Part A's estimator (ten-fold, `CoxHazard("main")` hazards, Part A's treatment
    model, the law's own `t80`).
  - The local reading goes through the public `local_calibration(result)` with the default
    regressor. Part A's global test runs on the same arrays.
- **House rules.** Docstrings are numpydoc, with frozen-dataclass fields under Parameters
  (`test_documentation_api` passes). ruff and mypy are clean. Prose and link tests pass. No
  backward-compatibility code was added. No new test module imports study code, so no tier entry
  is needed yet.

## Remediation (cleverly-tmle 578d4d32 for MJ3 and MN5, fb4ce87e for the rest)

| finding | adopted or rejected | change | note |
| --- | --- | --- | --- |
| MJ1 | adopted | `test_a_licensed_rule_prints_the_verdict` patches `resolve` to a licensed rule: the witness's survival run reads `passed is False`, its censoring run `passed is True`, both with the rule's sentence | |
| MJ2 | adopted | `_curve_arrays(record, curve)` shared by the global and the local reading; `test_each_run_reads_its_own_curve_with_the_derived_seeds` | |
| MJ3 | adopted | pilot: `sample_seed` cast to uint64, `fit_seed` to int64 per chunk; `check_records` refuses another dtype and recomputes every key's seeds in `merge` and `summary` | P0 brief repinned (plans #1370) before the runner's first chunk was used |
| MN1 | adopted | `permute_x` permutes on a child stream of the split's seed; the treatment-witness test reads it (at most 25% rejections) | |
| MN2 | adopted | a negative seed refuses with `INVALID_DECLARATION` | |
| MN3 | adopted | the caveat and the reference say "measured", with the plan's training-half argument and the pilot's mean `t` | |
| MN4 | adopted | the reference states why no pointwise local p-value is offered and that covariates the fit never received are outside the test | |
| MN5 | adopted | pilot records carry `stream`; `check_records` refuses mixed streams | |
| MN6 | already done | `docs_impact` PASS with four waivers in the PR body draft (refutation.md, `n_test`, `permute_x`, `same_half`); `nox -s docs` passed | the review read before the waivers were written |
| N1 | rejected | `pit_reading` needs the intervals' `observed` mask and its own mutations, so it keeps the two lines; `contributions` is the local path's entry | |
| N2 | adopted | docstring and reference: only `regressor=None` reads the registry | |
| N3 | adopted | the unreachable fallback seed is 0 (a result without its estimator withholds before any split) | |
| N4 | adopted | item 3 now runs the plan's 60 draws at n = 400 with the default regressor at `max_iter=20`; report-level too-few-rows and no-direction tests; the plot subtitle is checked; the plot result matrix item does not apply (it is keyed by result family) | |
| N5 | adopted | `api/plotting.md` indentation; the user guide describes the ten groups | |
| N6 | adopted | a class or a classifier refuses with `INVALID_DECLARATION` | |
| N7 | adopted | covariate names from `data.baseline_names` | |
