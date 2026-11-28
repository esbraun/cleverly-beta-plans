<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_01SGEzGjUnRawkmyRzYxJfL9?thread=cmsg_01SGEzGjUnRawkmyRzYxJfL9J65Zpru4HUzXB5q5LjNvYa)_

## What this changes

Adds the tutorial `docs/examples/learner-choice.ipynb` (read it first): how to choose the two
prediction models of a TMLE fit with a Super Learner. It counts the default library's work with
`planned_fits` (180 candidate fits), fits a small declared ensemble per model and reads its
weights and cross-validated risks (`plotting.learners`), shows what the default ensemble picks,
and shows how covariate screening (`screen_treatment`, `min_retain`) drops two curved
confounders, with the outcome model then carrying the adjustment. The "Go deeper" section has
the refutation checks, the evidence table and the discrete Super Learner.

Small code changes ride along, because the page's default-ensemble cell printed scikit-learn
1.9 `FutureWarning`s under every default fit:

- `default_library`'s lasso now passes `l1_ratios=(1.0,)` to `LogisticRegressionCV` instead of
  `penalty="l1"`, and `use_legacy_attributes=False` on scikit-learn below 1.10 (from 1.10 that
  layout is the default and the keyword is deprecated). The predictions are identical
  (`tests/unit/test_learners.py::TestLibrary`; checked on scikit-learn 1.8.0 and 1.9.1).
- `describe_mechanism` reads a scalar `C_`, which the non-legacy attributes return, as well as
  the legacy array, and records a `LogisticRegressionCV`'s chosen `l1_ratio_` (it read the
  nonexistent `l1_ratio` parameter, so the default lasso would have resolved as an L2 penalty).

Both changes are result-neutral: the lasso fits the same path and predicts the same values, so
studies that use the default library are not regenerated.

The page's repeated-draw readings come from a 200-draw probe,
`reviews/notebook-review/probes/learner-choice/` (`python sweep.py 9000 200 3`, then
`python summarize.py`); the callback asserts each quoted number against `summary.log` and the
probe's settings against the notebook.

## Evidence

- `pytest tests/unit/test_documentation_runtime.py -k learner-choice` (fast and slow tiers),
  the docs link, prose, examples and docs-impact tests, and `tests/unit/test_learners.py`: pass.
- `test_learners.py::TestLibrary` adds a no-warning test, an equal-prediction test against the
  `penalty="l1"` form, the default lasso as a standalone treatment learner, both `C_` layouts, and
  the recorded `l1_ratio` (mutation controls checked: each fails on the old code).
- `ruff`, `mypy` on the two changed modules, and `nox -s docs` pass.
- Reader review: the mechanical report passes (1,983 main-path words of 2,000), and three persona
  rounds answered the quiz correctly with At a glance giving the answer; the accuracy review ends
  with no open finding. Flags retained after three rounds, with reasons:
  - library output shared by every navigation tutorial (the protocol fields, the methods table of
    the question summary, the "estimating equation" line) is explained on the point-treatment page
    those cells link to;
  - the robustness-value benchmark is on the point-treatment page, which uses the same program;
  - the page shows the default library's weights from a whole-sample fit rather than a full
    default TMLE fit, which would exceed the fast tier's time budget;
  - the readings quote the numbers they interpret, at the precision a decision needs.

## Docs

Updated: `docs/examples/index.md`, `docs/development/example-notebooks.md`,
`docs/user-guide/methods-learners.md`; `tests/docs_map.py` lists the new page.

Docs-waiver: docs/technical-reference/nuisance-learners.md: its lasso row still describes an L1-penalized saga fit over the same eight penalties, which the new arguments express

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes (changed modules)
- [ ] `pytest -q -n auto --dist loadgroup` passes (CI)
- [x] `python -m tests.docs_impact` passes
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>`
- [x] `nox -s docs` passes
- [ ] `python -m build` (CI)
- [x] regenerated artifacts: none
- [x] `docs/roadmap.md`: no roadmap item changes

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CotJWLys83KdEYjBU2
