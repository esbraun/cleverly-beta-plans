VERDICT: clear — 0 blockers, 0 majors, 0 minors

Reviewed `393e084c`, `711143f3`, `eb4315d4` in order on `51d1253b`. No findings or further fixes.

## 1. Interval documentation

Every sentence in `src/cleverly/study.py:488–505` agrees with the code. The mixin at `src/cleverly/_interval.py:14` uses “scenarios” for populations and forwards all four arguments. The function at `src/cleverly/validation/interval_check.py:639` also documents the result input and refusal, with less detail about seeding.
All three pass the seven numpydoc checks in `docs/conf.py:86`. The protocol follows `.claude/rules/docstrings.md` with one typed entry per parameter and a typed return. It is outside `EXAMPLE_TARGETS` in `tests/unit/test_documentation_api.py:42`, so Examples and See Also are optional.

Line references below are in `src/cleverly/validation/interval_check.py`.

- Lines 556–563 select a sole estimate automatically. Several require a valid name. Each retained population gets `n_draws` independent samples (default 400), paired across populations by draw index (686–693).
- An explicit seed wins, then the estimator’s seed, then fresh entropy recorded as `IntervalCheck.seed` (`src/cleverly/utils/random.py:71–83`). Each draw splits into sampling and refit seeds (617–622).
- Populations run sequentially. The first draw runs serially for timing. `n_jobs` controls concurrent draw-and-refit tasks within each population (692–706).
- The returned `IntervalCheck` holds counts and 95% binomial coverage ranges among shown intervals for the fitted population and up to four risk changes. Unchanged or undefined scenarios are listed as omitted (192–219, 267–272, 708–734).

## 2. Backend route

`"IntervalCheck": "field"` is correct under `tests/unit/test_estimator_contract.py:372–380,470`. Like `RiskCalibration` (`src/cleverly/survival/diagnostics.py:451,484`), it stores the backend name and passes it to `emit_frame` (`interval_check.py:342,372,733`).
Removing the field in memory failed the field assertion at line 496. Removing only the entry failed the emitter inventory at line 480.

## 3. Polars

Forcing pandas output failed `tests/unit/test_interval_check.py:572` on the frame type, before the population order check. Line 9 imports Polars unconditionally, like `tests/unit/test_estimator_contract.py:57`. Some tests guard it with `importorskip`, e.g. `tests/unit/test_censored_pit.py:997`.
Polars is optional for users. The test environment installs both backends through dev → all (`pyproject.toml:49–51,74–75`). Single-backend CI runs a smoke script separately (`.github/workflows/ci.yml:616–639`). No guard is needed here.

## 4. Roadmap

Both forms at `interval_check.py:453` give identical records. Argument four already bound to `roadmap` (`src/cleverly/_refusal.py:87–90,111–118`). Both print “X82 in docs/roadmap.md tracks this.” and expose X82 through the exception’s refusal and its dataclass export (`src/cleverly/exceptions.py:124–125`).
The keyword fixes static detection. Restoring the positional call failed `tests/unit/test_refusal_codes.py:752` with “names no roadmap=” because lines 263–265 inspect keywords. Runtime `test_refusals` still passed. Actually dropping X82 failed `tests/unit/test_interval_check.py:370`.
An AST scan of all `src/cleverly` found 669 calls with two positional arguments and 20 with three. All third arguments were alternatives. None passed a fourth.

## Commands and last lines

- `python -m pytest -q -n 2 --dist loadgroup -p no:cacheprovider --basetemp tmp/<unique> tests/unit/test_estimator_contract.py tests/unit/test_interval_check.py` → `361 passed, 123 warnings in 77.16s (0:01:17)`
- `python -m ruff check --no-cache` and `python -m ruff format --check --no-cache` on the four changed files → `All checks passed!` and `4 files already formatted`
- `python -m mypy --cache-dir=nul src/cleverly/study.py src/cleverly/validation/interval_check.py` → `Success: no issues found in 2 source files`
- `python -W ignore <plans>/rows/X412/evidence/ci-reading/check.py` from the library root → `All controls behaved as expected.`
- `python tools/plans_check.py` in plans → `plans-check: 0 error(s), 5 warning(s)` (five unavailable commits in `archive/INDEX.md`)

Local checks used Python 3.13. The CI matrix was not run. Leave installed-package checks in `test_package_metadata.py`, `test_plotting_diagnostics.py`, `test_refute_checkpoint.py` and the full-data `test_method_evidence.py` to CI. The library was on PYTHONPATH in a lean checkout.
