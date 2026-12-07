# X178 fix PR: implementation review 1

Reviewer: implementation-review subagent, 2026-12-07. Diff: `git -C /home/user/x178-fix diff
origin/main...HEAD` (7 WIP commits, through `64dfebe8`). Read against `F1/plan.md`, `F2/plan.md`,
`F3/plan.md`, `minors/plan.md`, `review-1.md` and findings X178-F1 to F7. Claims were checked by
running code with `PYTHONPATH=/home/user/x178-fix/src`. The scratch scripts are in `/tmp/x178-review/`
(`s1` to `s5`, plus a mutated copy in `/tmp/x178-review/mut/`). No repo file was changed.

Targeted runs on the branch: the three new modules, the three identity tests, `test_assessment_cache_budget`,
`test_evalue_part_g`, `test_equation_summaries`, `test_sensitivity_summaries` and
`test_documentation_prose` all pass. `test_summary_contract.py` has one failure (I1).

| id | severity | finding (evidence) | required change |
| --- | --- | --- | --- |
| I1 | blocker | **F5 breaks the fast suite.** `tests/unit/test_summary_contract.py::test_every_printed_number_equals_the_object[setup:simulation_undercovering]` fails: `AssertionError: ('6', [500, 5, 1, 95, ...])`. The failure note now prints `n_replicates + n_failed` (`src/cleverly/_summary/_setup.py:1154`), and that number is not a field the summary reader knows (`tests/unit/summary_fixtures/_setup_readers.py:90`). The PR's own F5 test passes, so the shared contract test was not run. | Make the declared count readable from the object. Either add a `StudyResult` property such as `n_declared` and print that, or add `n_replicates + n_failed` to the setup reader's values for `StudyResult`. Then rerun `test_summary_contract.py` and the other `summary_fixtures` consumers. |
| I2 | major | **F3: the mechanism and reduced conversions have no witness.** I removed `* span` from the `(mechanism)` row (`validation/score.py:702`) and the `(reduced)` row (`:740`) in a copy of the branch. Then 560 tests passed: `test_score_check_units`, `test_drtmle_crossfit`, `test_drtmle_fit`, `test_equation_summaries`, `test_ipsi_fit`, `test_stopping_rule_report` and `test_remainder_drtmle`. The new module covers only the fluctuation row, and only on `TMLE`. Plan F3 (R13) required two things that are missing. The first is an exact identity `row.score == record_score * scaler.range` for the fluctuation, mechanism and reduced rows on a continuous DR-TMLE fit with a span far from 1. The second is a nonzero DR-TMLE witness that fails at c = 1e5 before the fix. CLAUDE.md ("add a nonzero witness or a deliberate-mutation control") applies. The `score_initial` products (`:664`, `:717`, `:742`) are also unchecked. | Add the R13 identity test on a continuous guarded DR-TMLE fit, and on an IPSI fit for the mechanism row, at a span such as 1e3. It should check `score` and `score_initial` for every fluctuation, `(mechanism)` and `(reduced)` row. Add an iteration-capped DR-TMLE witness whose mechanism and reduced scores sit well above noise and fail at c = 1e5 without the span factor. Confirm that the mutated copy fails it. |
| I3 | major | **The X89 cache-key regression tests were deleted.** The diff replaces all of `tests/unit/test_assessment_cache_keys.py`. It removes `test_two_results_with_one_repr_key_apart`, `test_two_estimates_with_one_repr_key_apart`, `test_a_settings_object_still_keys_by_its_repr`, `test_a_result_is_a_mapping_of_its_estimates` (6 families) and `test_equal_estimates_from_another_fit_key_apart` (6 families, through `_cache_key` and `config_key`). Nothing else in `tests/` holds them (grep). They still pass on the branch: I restored main's file as `/tmp/x178-review/mut/tests/unit/test_old_cache_keys.py`, and all 15 tests pass. They pin the `_cache_token` branch that F1 kept, and the plan says "existing cache tests run unchanged". | Restore the deleted tests next to the new ones. Rename the settings-object test to match the dataclass branch (e.g. `test_a_settings_object_keys_by_its_fields`). Keep the module docstring's X89 provenance. |
| I4 | minor | **F1 sweep test is narrower than planned (R6).** `test_default_arguments_and_default_learners_key_exactly` (`test_assessment_cache_keys.py:183`) covers only the `SENSITIVITY_ROUTES` signature defaults and `default_library`. It does not cover `refute`'s bound defaults (`EquivalenceBands`, `EmpiricalInclusionRule`, which moved from repr to the dataclass branch), the diagnostics facade methods, `run_all`/`assess` argument mappings, or `SuperLearner`. So a new argument type there could stop caching silently, and pinned unseeded refits would turn into fresh draws. | Extend the sweep to the bound arguments of `diagnostics.refute()` and every routed diagnostics method, a default `run_all`/`assess` argument mapping, and a `SuperLearner` over the default library. |
| I5 | minor | **F1 still has collision paths.** All were measured with `exact_key` (`s3.py`, `s5.py`). (a) The Mapping branch stringifies keys, so `{1: x}` and `{"1": x}` (or `{None: x}` and `{"None": x}`) key equal across two requests. Only a collision inside one mapping is refused (`_assessment_cache.py:228-232`). One example is `class_weight={1: 2.0}` against `{"1": 2.0}`. (b) A polars Float64 series `[1.0, null]` and `[1.0, NaN]` key equal, because `to_numpy()` maps null to NaN. (c) A pandas `MultiIndex` keys without its level names (`.name` is `None`), so the same values under names `['x','y']` and under none key equal. (d) `np.datetime64('…','ns')` keys as the int `1577836800000000000` through `.item()` (`:202`) and equals that int. These are rare, and (a) and (d) predate the PR. They contradict the docstring's "two arguments share a key only when they hold the same content", though. | Key mapping keys by `exact_key(key)` with a type tag, or refuse non-`str` keys. Key the polars null mask, or raise `NoExactKey` when `null_count()` is nonzero. Add `names` to the index key. Tag `np.generic` scalars whose dtype is not bool, int, float or str. |
| I6 | minor | **The `np.generic` branch can escape as a bare `TypeError`.** `_exact` returns `value.item()` with no recursion (`_assessment_cache.py:202-203`). So `np.datetime64('2020-01-01')`, `np.timedelta64`, `np.complex128` and `np.bytes_` give a `date`, `timedelta`, `complex` or `bytes`, and `json.dumps` in `_cache_key` rejects them with `TypeError`. `_cached` catches only `NoExactKey`, so the request crashes instead of being computed (`s5.py`). | Pass `value.item()` back through `_exact` (which raises `NoExactKey` on the unrecognised types), or raise `NoExactKey` for those dtypes. |
| I7 | minor | **`config_key` converts `NoExactKey` at only one of its three sites.** Plan F1 step 2 (R2) named `:279`, `:287` and `:377`. Only the `_cache_token` site (`_refute_checkpoint.py:288`) converts it. `:279` (an ndarray with a structured `hasobject` dtype, or an `np.generic` scalar, see I6) and `:385` (`_normalize(np.asarray(weights or cluster))` on an object array holding, e.g., `Timestamp`s) can still raise a bare `NoExactKey`/`TypeError` instead of the module's `CapabilityError`. | Wrap those calls in the same `_refuse(...)` conversion, or give `config_key` one wrapper around `_normalize`. |
| I8 | minor | **Common inputs silently stop caching.** Any pandas scalar inside a column reaches `_frame_key` through the module-name check and fails on `.name`, so the generic `except Exception` (`_assessment_cache.py:226`) turns it into `NoExactKey`. That covers a tz-aware datetime Series or index (via `Timestamp`), nullable `boolean`/`string` columns with `pd.NA`, `Period`, `Interval` and `Timestamp` arguments. `np.mean` (`_ArrayFunctionDispatcher`), `np.log` (`ufunc`), `functools.partial` and an estimator with a `RandomState` parameter also have no key. Answers stay correct, but these requests are recomputed and, for an unseeded refit, redrawn on every call. `results-assessment.md:168` promises "a pandas Series ... keys by all of its values". Keying `partial` as NoExactKey is acceptable. | Key pandas and NumPy scalars (`Timestamp` by `value` + `tz`, `NA` by a tag) and ufuncs (`numpy.<name>`), or narrow the doc sentence to name the types that are not kept. Add a tz-aware Series and a nullable column to the "key exactly" test. |
| I9 | minor | **F7 tests and measurements the plan required are missing.** There is no test that deep-copies every answer the `_fill` sweep files over `KINDS` (R16), and no measurement at 1M rows. My measurement on a point ATE at n = 2,000 (`s2.py`) found every `_detached` call under 1.5 ms. No copy held a duplicated result or `CausalData`, so the memo works on that fit. `run_all`/`assess` hits now deep-copy the whole battery, including `elements` arrays: about 32 MB per estimate at 1M rows. Two of the three changed identity tests (`test_simulated_confounding_incremental.py:168`, `test_weight_calibration.py:1328`) dropped the plan's "plus one cache entry" assertion. | Add the KINDS deep-copy sweep. Record the 1M-row timing of a `sensitivity.run_all` hit in the PR body. Add the single-entry assertion to the two identity tests. |
| I10 | minor | **The `_detached` memo walk is weaker than the byte-count walk it mirrors.** It skips `__slots__` and dict keys (`_assessment_cache.py:400-418`), while `_payload_nbytes` visits both. A stop object (a fitted learner or result) reached only through a slotted object would be deep-copied, which costs time or fails on an uncopyable learner. No current report is slotted (grep), so this is latent. | Visit slots and dict keys as `_payload_nbytes` does, or share one walker. |
| I11 | minor | **Docs overstate the copy.** `results-assessment.md:165` says "Each call returns its own copy, so editing a returned report does not change later answers", and `architecture-invariants.md` says "A returned answer is a copy". By design (`_detached`), fitted learners, estimators, `CausalData` and results inside a report are shared, so `nuisance_models().<learner>.set_params(...)` still reaches the filed answer. | Say that the report's own values are copied, and that the fitted models it holds are the fit's own objects and are shared. |
| I12 | minor | **F6 test does not exercise resume.** `test_a_checkpoint_records_its_version_and_warns_once` calls `checkpoint.load` directly. The plan asked for "a mismatch warns once over several files and resumes", through `CoverageStudy.run()` (`simulation.py:1040`). | Run the study again on the rewritten directory and assert one warning and the same `StudyResult`. |
| I13 | nit | `_evalue_row`'s comment (`assessment.py:7603`) names only guarded DR-TMLE, but the predicate also covers AdaptiveIPTW. `test_evalue_part_g.py:443` now asserts `execution == ("refit" if refits_reduced_regressions(source) else "retarget")`, which uses the implementation's own predicate. Independent evidence comes only from the learner-fit count test in `test_assessment_audit_x178.py:96`, which is adequate. The plan's rtol=0 witness that the E-value number is unchanged is absent. | Name AdaptiveIPTW in the comment. Optionally add the unchanged-value witness. |
| I14 | nit | `validation-methods.md:911` is a single line of about 150 characters, against the page's wrap. `assessment.md` (data-scientist reader) says "to retarget the ratio", which is jargon there. | Re-wrap the line. Say "to recompute the ratio" or similar. |

## Checked without a finding

- **F1 core.** Series and DataFrame middle-row edits, index, categorical categories and order,
  `RangeIndex` against `Int64Index`, int and str column labels, object arrays, masked arrays, cycles,
  `bool`/`int`, `-0.0`, NaN, dtype and units of datetime64 arrays, polars struct, list and tz dtypes,
  tuples of estimators, lambdas, `<locals>`, `__main__` definitions and builtin bound methods
  (`rng.normal` is `NoExactKey` because `__self__` has no key) all behave correctly. `_invoke` with an
  unkeyable argument (a `__main__` array-like control) answers, files nothing, and passes through
  `run_all` and `assess` (`s4.py`). No test or src compares old repr key strings
  (`test_sensitivity_summaries.py:455` compares two keys from the same version). The alias logic uses
  only freshly computed keys.
- **F7.** No src caller depends on the identity of a returned answer or mutates one to update the
  cache. The `_RETAIN_PACKED` path returns the stored object only to the battery `compute()`
  (`assessment.py:3568`). The battery answer is itself filed and deep-copied on return, so
  `run_all().report("support")` edits do not reach `diagnostics.support()` (`s1.py`). The alias now
  files `cache[primary]`, which shares one object.
- **F2.** The predicate matches the measured learner fits on guarded DR-TMLE, AdaptiveIPTW (derived
  `ate` request), TMLE and C-TMLE derivative (`test_assessment_audit_x178.py:96`). The row is
  `refit`/`expensive` with the truncation row's `requires_replay`. A no-flag `assess()` makes zero
  fits and defers with `include_refits=True`. The outer and inner entries are pinned. The note text is
  per method and matches `refits_reduced_regressions`' docstring.
- **F3.** All three default-branch products are exact (review 1's linearity argument). The rule
  branches are unchanged, and removing `initial = initial * span` from the reduced rule branch is
  correct because `initial` is now converted beforehand. The fluctuation witnesses are real: the
  c-ladder test fails on main, and so does the monkeypatched `Fluctuation.score_norm` mutation, which
  reads 2·bar/span (about 1e-5·bar at span 1.4e6) and passes there. The mutation is a valid witness
  for the fluctuation row only (I2). No summary, status or stopping-rule text assumed rescaled units.
  The solver's own `_solved` uses the rescaled score against its own tolerance and is out of scope.
- **F4, F6.** `report`/`reports` mirror `DiagnosticReport`, and the numpydoc is well-formed. The
  checkpoint format, the once-per-version set (`compare=False`, `init=False` on a frozen dataclass,
  mutated in place) and the named `ValueError` match the plan. The nit's autosummary entries were
  added to both API pages.

Verdict: revise

## Response (2026-12-07)

Every row was taken. I1: a `StudyResult.n_declared` property prints in the note and the setup reader
knows it. I2: `test_every_drtmle_row_reads_its_record_times_the_span` checks score and
`score_initial` of every fluctuation, mechanism and reduced row on a continuous DR-TMLE fit at span
about 1.4e4; removing `* span` from the mechanism and reduced rows fails it (checked). I3: main's
`test_assessment_cache_keys.py` is restored (settings test renamed to `..._keys_by_its_fields`); the
new tests moved to `test_assessment_cache_exact_keys.py`. I4: the sweep adds `refute`'s defaults and
a `SuperLearner` per task. I5, I6, I8: typed pairs for non-string mapping keys, the polars null mask,
index level names, tagged NumPy time, complex and bytes scalars, pandas scalars by repr, and ufuncs and
module attributes by name, each with a test. I7: every `config_key` keying goes through one refusal
wrapper. I9: a copy sweep over three filled `KINDS` and single-entry assertions; a 32 MB
(four 1M-row arrays) answer copies in 9 ms. I10: the walk visits slots and dict keys. I11, I13, I14:
wording. I12: a resume through `CoverageStudy.run()` warns once and returns the same records.
