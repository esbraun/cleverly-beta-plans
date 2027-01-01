# X385 mixed medians and unchanged pair amounts

The payment on 36abfc21 stands. A mixed median keeps its own interval.
A later transform or ratio now loses inference if any split needed restoration.

* `src/cleverly/inference/influence.py:6805,6851–6852` keeps the first restored
  loss and collects the hits from every restored split.
* `tests/unit/test_level_bound.py:421` pools two real AdaptiveIPTW split records
  from different rule widths to force a mixed median. It checks both orders,
  a log transform and a ratio before and after saving and loading.
  Requiring all splits to be restored lets both later intervals through.
* `tests/unit/test_level_bound.py:489` checks both policy orders. One scored
  follower represents two sets of three with five people in their union.
  In units of eight times the difference the allowance reaches 5.79029121.
  Taking the maximum gives 2.925, short of 4.875. Both mutations failed.
* `docs/technical-reference/inference.md:397,437` and `docs/user-guide/inference.md:82`
  explain why counting followers twice can widen an interval. The median SE
  ratio of 1.45 to the larger allowance alone comes from the review's event
  screen of restored pairs. I did not rerun that screen.
  See also `plan.md:385` and `release-note.md:14`.

## Evidence and checks

In `evidence/ratios-pairs-note/`, run `python intervals.py OUTPUT` with each
tree on the import path. All 672 fits on the build's six routes ran, with
1,956 displayed pairs including 249 restored. The comparison includes
adaptive splits, medians and retargets. Both output streams matched under
`cmp`, including all 358,527 bytes of estimate and interval records.
The 60 ordinary TMLE and 24 adaptive digests matched the build's records.
`python mutations.py` also checked the mixed median's six numeric fields
bit for bit in both split orders. No registered study keys were drawn.

Both pytest runs excluded `test_level_pair_whole_family` and `test_level_pair_reader`.
* `python -m pytest -q` on hidden variance refits, adaptive repeats and regimes,
  constant levels and level bounds — 322 passed, 2 deselected, 436 warnings in 256.54s.
* `ruff check .` — All checks passed! `ruff format --check .` — 4148 files already formatted.
* `mypy` — Success: no issues found in 418 source files.
* `python -m tests.docs_impact --worktree --base 36abfc21` — PASS.
  An extra offline Sphinx build stopped because the dev environment lacks `myst_nb`.
* `CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit` —
  2 failed, 12424 passed, 1 skipped in 254.36s. Rerunning only the two
  `test_red_cell_ledger.py` cases on 36abfc21 gave 2 failed in 27.87s.
  Both trees lack `continuous_time_longitudinal/longitudinal-rows.csv.gz`.

Local commit `3bd990efc3751d179d45c5ca6ab3d182c8149824` on `36abfc21`.
