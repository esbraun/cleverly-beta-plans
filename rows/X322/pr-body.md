<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqPzvYGDkXqrRjDQu8DgpoVX)_

## What this changes

A pass or fail, or a licensed sensitivity limit, now needs the weights, the declared target and the
fit settings that its study ran. Before, a weighted fit, a policy with a study's name but another
rule, a declared `g_bounds=`, one-step targeting or a foldwise `DRTMLE` could borrow a verdict that
no cell measured. Read `src/cleverly/validation/_fit_record.py` first (new; it describes a fit's
target and settings), then `CalibrationScope` and the rows in
`src/cleverly/validation/_interpretation.py`.

- `FitConfiguration.target` and `CalibrationScope.targets` hold what a policy, regime, plan or
  working model does. Several point rows also hold the
  parameter's name, as before. A target `cleverly` cannot describe is covered by
  no row.
- `procedure` / `procedures` now cover point fits and continuous-time survival fits too.
- Every measured row names `weighted` and `targets`, and `procedures` where a setting can reach the
  reading. The registry tests and `test_verdict_settings.py` hold each row to the fits its cells ran.

What a user sees change:

- The default `DRTMLE` (`reduced_crossfit="foldwise"`) prints no placebo or negative-control
  verdict. The study ran `"pooled"`.
- A declared bound that no cell ran loses its verdict, even one that clips nothing.
- `ContinuousSurvivalTMLE` keeps its refuter verdicts only with three target times and no
  restricted horizon, so the exact-event-times tutorial now prints no pass or fail.
- The learned-rule limit averaged over splits covers `repeats=5` only, the count its cell ran.
- A weighted fit loses every verdict that rests on a simulation study, except on the four
  `+weighted` missingness-tilt rows. The known-answer tests keep theirs.

No estimate, interval or study artifact changes.

One fix outside X322: the check that refuses a network module whose output for one unit reads the
other units compared against uninitialised memory (`_row_independence` in
`src/cleverly/learners/torch/transformer.py`). A NaN there hid the leak, and turned `torch-tests`
red once on this pull request. The test now fills unset memory with NaN, and fails without the fix.

## Evidence

- `test_verdict_limits.py`: 53 cases outside every study, each of which gets no verdict and names
  the difference.
- `test_verdict_settings.py`: the cells of the refutation, limit, tilt and reassignment studies are
  refitted and keep their verdict (the two sparse-arm cells with their inference status replaced).
  Each setting changed on the record loses it.
- `test_fit_record.py`: the texts of targets and settings, the unnamed cases, and why the
  path and PIT rows name no targeting setting.
- `test_verdict_setting_homes.py`: every constructor and `fit` argument of the 13 classes is an
  axis, a learner, or has a real fit which shows that the reading does not depend on it. Seeds,
  resources, band settings and data columns carry a reason instead. A new
  argument fails the test until it is listed. One gap is stated there: the rows of
  the sensitivity limits do not restrict the confidence level, which row X321 closes.
- No validation study was regenerated; none needs to be.

Shared tests edited, each because a row's scope or the record of a fit gained a field:
`tests/tiers.py`, `tests/docs_map.py`, `tests/unit/_refutation_support.py`, the registry tests of
the point, band, longitudinal, continuous-survival, PIT, path, sensitivity-limit and marginal-bound
studies, `test_longitudinal_verdict_scope.py`, `test_check_summaries.py`,
`test_refutation_gate.py`, `test_censored_pit.py`,
`test_learner_assessment_reassignment_run.py`, `test_survival_guard_support.py` (an unguarded
`SurvivalDRTMLE` is now named `LTMLE`, the fit it runs), `tutorial_semantics/exact_event_times.py`, and
`tests/studies/learner_assessment_reassignment.py` (its scope and its fit record name the new axes;
no draw, fit or threshold changes).

## Docs

Updated: the validation reference, ten method-evidence pages, continuous-time survival, structural
dynamic effects, the refutation, sensitivity and exact-event-times guides, and the exact-event-times
tutorial, re-executed. The point-treatment tutorial is re-executed too, because it prints the
covered settings of a row. The validation grid counts the added limitations.

Docs-waiver: docs/development/pull-requests.md: the tier list gains four test modules, and the pull request procedure is unchanged
Docs-waiver: docs/development/testing-strategy.md: the tier list gains four test modules, and the tier rules are unchanged
Docs-waiver: docs/technical-reference/longitudinal-tmle.md: the probe's refusals that the page describes are unchanged; a rare miss of one is fixed
Docs-waiver: docs/technical-reference/nuisance-learners.md: the probe's refusals that the page describes are unchanged; a rare miss of one is fixed
Docs-waiver: docs/user-guide/longitudinal-plans.md: the probe's refusals that the page describes are unchanged; a rare miss of one is fixed
Docs-waiver: docs/user-guide/longitudinal.md: the probe's refusals that the page describes are unchanged; a rare miss of one is fixed
Docs-waiver: docs/user-guide/methods-learners.md: the probe's refusals that the page describes are unchanged; a rare miss of one is fixed
Docs-waiver: docs/user-guide/longitudinal-estimators.md: the page does not describe refutation verdicts or their scope

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes: targeted tests ran locally, and CI runs the suite
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4aGW8mn1fefLuN6vkL
