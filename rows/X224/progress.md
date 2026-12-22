# X224 progress

## Current state

- **State:** implemented and reviewed on the branch. No study is needed. The row waits for the
  0.2.12 release PR, because no cleverly-tmle PR may open while the release is cut from `4940e26b`.
- **Branches:** cleverly-tmle `claude/project-thread-eddb6i` @ 9b66fb215f0bf354af49459f2c9ce461142fdae3.
- **Open PRs:** none in cleverly-tmle.
- **Running jobs:** none.
- **Open decisions:** none.
- **Next step:** once the release PR is in, open the PR (title and evidence below), without the
  `full-ci` label: nothing in the change differs by interpreter or dependency version. Merge main
  only on a conflict. Merge on green, then close the row.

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
