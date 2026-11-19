# X106 part B implementation review (claude/project-thread-a6443y @ 9d98d4c2)

Verdict: READY. Merge after the findings below; none is a blocker.

## What was verified

- Bitwise equivalence against the real origin/main module (old targeting_curves.py loaded as
  `cleverly._oldtc`, not the test oracle). Probe /tmp/claude-0/x106rev/probe.py, both venvs
  (NumPy 2.5.4/Py3.13 and NumPy 2.4.6/Py3.11): 0 mismatches over n in {1,2,3}, one unit,
  two units with weights, no edges, a single grid point, ties+clusters+weights; 8 mutation
  combinations including cut=fixed+ranks=fixed and cut=fixed+at_or_above; chunk in
  {None,0,1,3,1000,-1}; D in {0,1,2,5}. Masks given as float64/bool/int8/float32/list,
  0 rows, 1 row, and 0.5-valued masks, with chunk {None,1,2,100}. random_state=None
  (default_rng patched to a fixed seed), and n=40,001 and 200,000 with default blocks.
  Names, key order, dtype (float64), shape and values (equal_nan) are all identical, and no
  configuration raised on either side. The stream argument holds: float64 `Generator.random`
  consumes the stream one double at a time, and each row's argsort and reduceat read only that row.
- The assess() claim holds. `assessment.py:833` declares a `targeting_curve` capability, and
  `INTERPRETERS["targeting_curve"]` exists. But EffectCurveResult has no assess, run_all or
  validate attribute. CurveDiagnostics exposes only the operation methods plus
  `capabilities`/`capability`. `curve.fit.assess(arguments={"targeting_curve": ...})` raises
  `KeyError: unknown assessment operation(s): ['targeting_curve']`. No route carries
  max_memory_bytes through assess(), so no test can cover one. Plan rev 3 should also correct
  plan section 1's row for `assess(...)` (line 27) and the section 7 row.
- Tests: `pytest -n 4 tests/unit/test_targeting_curve_memory.py tests/unit/test_targeting_curves.py`
  gives 289 passed in 16 s (Py3.13), and the new file gives 202 passed in 12.6 s on NumPy 2.4.6.
  test_documentation_api, test_estimator_contract, the refusal tests, test_available_memory,
  test_documentation_prose/links/examples and test_study_provenance pass. The exception is
  test_refusal_codes::...builtin_refusal_scan, which fails on files this diff does not touch
  (sensitivity/balance_time.py, plotting/_balance_time.py), so the failure predates this
  branch. ruff check/format and mypy on the changed modules are clean.
  numpydoc validate (PR01/02/04/10, RT01) is clean on all new and changed callables.
- The oracle matches origin/main ace81996 except that `_keys` is routed through the module,
  as its docstring says.
- Searches found no other users of `_masks`, `chunk=`, `__all__` snapshots or signature
  listings that the change breaks. Only TargetingCurve is in the Sphinx API pages, so the new
  public names do not reach the docs build.
- Byte-model ratios (predicted/peak) for the GUARD_CASES with chunk None/1/8 range from 1.14
  to 1.90 and are identical on both NumPy versions. The mutation controls fall well below the
  peak (shipped 0.42, general 0.08, held 0.30). The default-draws guard peaks at 58 MB against
  its 100 MB limit.

## Findings

1. minor. The tracemalloc upper bound has about 5% headroom in one case.
   `test_the_byte_model_bounds_the_peak_within_its_factor[fixed cut-None]` measures
   predicted/peak = 1.902 on both NumPy versions, against `DRAW_BYTES_FACTOR = 2.0`, and the
   author's own sweep reached 1.98. The upper bound fails when a NumPy release *removes* a
   temporary in `block_weights`/`_shares`, which is an improvement. CLAUDE.md asks tests to fail
   only on a real change. The cause is that the general route's per-cut coefficient
   overstates at large blocks (the chunk=1 ratio is 1.21 and the chunk=None ratio is 1.90).
   Fix: either recalibrate `_BLOCK_BYTES_PER_TIE["general"]` so that fixed cut with the
   default chunk sits near the middle of the band, or raise DRAW_BYTES_FACTOR to 2.5 (it is
   stated in the refusal text and the tests check it). Keep the lower bound as it is.

2. minor. The external facade changes which refusal a caller sees first.
   `study.py:5803-5813` runs `check_grid`/`check_groups`/`check_draw_memory` before
   `_resolve_pair`, the `repeats > 1` refusal and `check_targeting_settings` (lines
   5814-5832). Before this change, a call with `repeats=2` (or `n_bootstrap>0`) plus a bad
   grid, a non-integer `max_memory_bytes` or a too-small budget raised
   CapabilityError(TARGETING_REPEATS/BOOTSTRAP). It now raises DataError or
   MethodConfigurationError. The split facade gets the order right: its preflight runs after
   every existing refusal (`_curve_assessment.py:830`). Fix: move the preflight block to
   just after `check_targeting_settings(estimator)`, which is still before `estimator.fit`.
   The existing before-fit test keeps covering it.

3. minor. The refusal text overstates its accuracy on the split route.
   `check_memory_budget` always says "The prediction may exceed the true peak by up to a factor
   of 2". The split preflight (`_curve_assessment.py:831-840`) must use `blocks=len(evaluation)`
   because the score's ties are unknown before the refit. A refit on categorical modifiers
   (K = 2) is predicted at 76 n per draw where the kernel's model gives about 19 n.
   `draw_bytes(n=10000, units=10000, blocks=K, draws=2000)`: fixed + per_draw = 2.02 MB at
   K = n and 1.24 MB at K = 2, so the facade can overstate by about 3x and refuse a request the
   kernel check would pass. Fix: give check_draw_memory a flag (or let the split facade pass
   the factor) so that the split route's message says the tie count is bounded by the rows.
   Alternatively, word the text as "at least ... can be refused" without the factor-2 claim
   on that route.

4. minor. No test pins the key stream to `rng.random`. The oracle draws its keys through
   `tc._keys`, so a change to `_keys` (for example `rng.random(shape, dtype=np.float32)` or a
   different generator call) changes every seeded curve while all the B1 tests still pass.
   Fix: add one assertion, `np.testing.assert_array_equal(tc._keys(np.random.default_rng(0),
   (3, 5)), np.random.default_rng(0).random((3, 5)))`, or freeze a few values of
   `half_sample_draws` from origin/main.

5. minor. The facade preflights' inputs are untested. The before-fit test uses budget=1 on an
   unclustered study, so it passes whatever `units`/`blocks`/`n` the facades pass. Nothing
   catches an external route that passed `units=data.n` under clusters, or a split route that
   passed `units=n_units` instead of the evaluation units. Fix: spy on `tc.check_draw_memory`
   (both facades import it inside the function from the module, so a monkeypatch works). On
   a clustered study with compare=, assert n, units, blocks and scores on each route.

6. nit. The wording of what a single draw exceeds is loose. The facade docstrings
   (`study.py:5723-5727`, `_curve_assessment.py:723-727`), `half_sample_draws` and the
   tech-ref paragraph say a request "whose single draw would exceed it" is refused. The
   checked quantity is `fixed + per_draw`, and `fixed` includes the outputs
   (`8 * draws * keys * scores`) and the setup, so a large `n_half_samples` alone can trigger
   the refusal. Fix: "whose setup, outputs and one draw would exceed it".

7. nit. A comment cites the wrong test file. `targeting_curves.py` (the `_ROW_BYTES` comment)
   says "Calibrated by tracemalloc (tests/unit/test_targeting_curves.py, the byte-model
   tests)". The tests are in `tests/unit/test_targeting_curve_memory.py`.

8. nit. Some Raises sections are incomplete. `half_sample_draws` does not list DataError (an
   invalid `max_memory_bytes`, from `check_max_memory_bytes`). `targeting_fit` and
   `control_values` do not list MethodConfigurationError (the kernel refusal) or the
   max_memory_bytes DataError.

9. nit. The tech-ref paragraph (`conditional-effects.md:411-418`) says a refused request raises
   "before the ATE fit". That holds for the external route, but the split route refuses before
   the refits too, and `control_values` has no fit. "Each draw's keys, ranks and sums read
   only its own row of the random stream" reads oddly. Suggested wording: "each draw takes the
   next run of the seeded stream and is reduced on its own".

10. nit. On runtime, the B1 matrix is 144 parametrized cases and the three 100k-row cases take
   1.2 to 2.7 s each. The whole file costs about 40 CPU-seconds. That is acceptable, but the
   100k-row case with `chunk=1` and two unpaired scores could drop to one seed.

## Not findings (checked)

- chunk=0 and None fall back to default blocks, as before. A negative chunk returns empty
  dicts per score, which matches the old behavior. D=0 returns `{name: {}}` on both versions.
- Caller masks are never refused, and the budget only caps their block size. If the budget
  is below `fixed`, the size clamps to 1.
- `available_memory() is None` skips the check and the cap, and the test covers it.
  The error class is MethodConfigurationError with INVALID_DECLARATION, the same as the
  binned-density preflight. A bool, 0, negative, float or str budget raises DataError, and a
  NumPy integer is accepted.
- Under xdist, the module fixture and monkeypatches are per process and tracemalloc is per
  process.
