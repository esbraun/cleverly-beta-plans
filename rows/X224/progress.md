# X224 progress

## Current state

- **State:** implemented and reviewed, with main at the 0.2.12 release merged in. No study is
  needed. The merge waits for the release checks on cleverly-tmle `f45f5479`: if they find a
  defect, its fix lands on main first.
- **Branches:** cleverly-tmle `claude/project-thread-eddb6i` @ 9d77f3db5386ee4c25e1805bc11c54985f725bdb.
- **Open PRs:** cleverly-tmle #1262, CI running.
- **Running jobs:** none.
- **Open decisions:** none.
- **Next step:** when the release checks pass and #1262 is green, merge it as a merge commit, check
  main CI, and close the row.

## Evidence for the PR body

- Before: on law S0 the natural and interventional fits had equal estimates, standard errors and
  intervals, and only the interventional ratios read `supported`.
- Extra gap fixed: an interventional fit of a continuous outcome without a confounder read
  `supported`, and the only continuous law, S-cont, has one.
- The review compared 39 fits against `4940e26b`: 885 estimates, their intervals and every
  influence curve are equal.
- Mutations, each failing a test: the design ignored in the fit, in `ratio()` and in `derives`; the
  outcome or the functional fixed in the `ratio()` reason; the design inverted for incremental fits.
- At 9b66fb21: the mediation modules and the prose gate, 558 passed; the mediation cases of
  `test_method_evidence.py` and `test_plotting_result_matrix.py`, 195 passed and 41 skipped;
  `sphinx -W`, ruff and mypy clean; `tests.docs_impact` passes with no waiver.
- Shared test edits to list: optional arguments on `fit_mediation_natural` and
  `fit_mediation_continuous_outcome` in `_capability_sweep_support.py`, defaults unchanged.
