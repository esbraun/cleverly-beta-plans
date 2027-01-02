# Fix-22, X420 and X410

Two local commits on `codex/small-1` from `ace67562da6eba4f110e92499fbfad0e0532bc74`. No push.

## Fix-22 · 18492b4fd98774101477d5c81252671e42a0a9d9

- `src/cleverly/longitudinal/frequency.py:198` returns the original panel and an identity index when the distinct count is below the minimum used by `longitudinal/data.py:2792`. At ten or more, the existing ordering and counts still apply.
- `tests/unit/test_bootstrap_fast_path.py:633` fits 240 observations with eight binary patterns. It rules out silent fallback, checks the map and compares three draws and standard errors for both arms and their difference at absolute tolerance 1e-10.
- `docs/technical-reference/longitudinal-tmle.md:3193` explains the exception. `docs/development/releases.md:9` records the fix under Next release.

### Results and mutation

- The new test failed on BASE with “subset has 8 rows; need at least 10”. Mutating the minimum to 1 in the frequency module alone reproduced that failure. The unchanged test passed with the guard.
- Five draws per target in an independent comparison gave a maximum absolute difference of 4.44e-16 between fast and ordinary estimates and standard errors. No draw failed.
- For 10 and 40 patterns, the SHA-256 of the raw bytes of each 6 × 5 matrix matched BASE, comparing each path with itself. Rows hold the three targets in sorted order, then their standard errors. The two algorithms agree to rounding.
- Clustered and weighted fits bypass the fast path (`src/cleverly/longitudinal/estimator.py:12617–12619`). Both matched ordinary refits and BASE byte for byte. Neither reproduced the defect. `LTMLE.fit` rejects `phase_two` before resampling on both trees, so there was no two-phase draw to compare.

## X420 · stopped at an existing caller

The search found no calls in documentation or notebooks. The library maps each split in `src/cleverly/inference/results.py:1957` before pooling at line 1974. But `tests/unit/test_policy_ratio_interval.py:834–838` builds a median of three draws, calls `transform_estimate(median, Transform.log())` and asserts the resulting variance. The requested refusal would break that test. Neither refusal, its mutation nor a release note was added.

## X410 · 5230dff4397edfebfad2f164e86958a53288939a

`docs/technical-reference/longitudinal-tmle.md:1807` advises checking interval sensitivity to row order and weight units when rounding changes which rows enter the boundary-node variance bound. Documentation only. No variance calculation changed.

## Checks

Started Fri Jan 1 22:28:26 UTC 2027. The two filtered GitHub clones and lean checkouts resolved to the requested commits. The plans revision was `5e6a6b5afc7f33dd0170eb52f72b71cf4a1a9e6c`. Network destinations were github.com for Git and pypi.org and files.pythonhosted.org for packages.

- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` → `+ wcwidth==0.9.4`. Both import checks resolved to the intended source trees.
- `rg -n transform_estimate` across Python, Markdown and notebooks → see `evidence/build/callers.txt`. A separate docs and notebook search returned zero matches.
- `python check.py` on each tree → `max gap 2.220446049250313e-16`. `python compare.py` → `cluster both draw and standard error matrices match BASE`.
- `pytest -q -k eight_distinct` on the regression module → BASE `1 failed, 31 deselected`, repaired `1 passed, 31 deselected`. `python mutate.py` → `1 failed, 31 deselected`.
- `python -m pytest -q tests/unit/test_bootstrap_fast_path.py tests/unit/test_policy_ratio_interval.py::test_complete_transform` → `33 passed, 35 warnings in 22.38s`.
- `CLEVERLY_TEST_TIER=static python -m pytest -q -n auto --dist loadgroup tests/unit` → `2 failed, 12412 passed, 1 skipped in 290.67s`. One worker, one numerical thread. The skip was the full checkout size check.
- `python -m pytest -q` on the two failed node IDs on BASE → `2 failed in 27.13s`. Both trees lack `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz` required at `tests/unit/test_red_cell_ledger.py:594,601`. Git marked it sparse.
- `ruff check .` → `All checks passed!`. `ruff format --check .` → `4145 files already formatted`. Evidence Python files also passed Ruff.
- `python -m mypy src/cleverly/longitudinal/frequency.py tests/unit/test_bootstrap_fast_path.py` → `Success: no issues found in 2 source files`.
- `git diff --check` → no output. The prose review flagged no new sentences.

## Limits and open question

The full suite, registered draws, omitted study data, installed-package checks and networked docs build were outside this run. X410 rests on the supplied report. Should X420 replace the existing successful pooled-transform contract with a refusal?

## Suggested row entries

- X420 — Stopped because `test_complete_transform` explicitly transforms a pooled median and checks the returned variance at `tests/unit/test_policy_ratio_interval.py:834–838`.
- X410 — Commit `5230dff439` documents how to check sensitivity of a boundary-node interval to row order and observation-weight units, with no change to estimation.
