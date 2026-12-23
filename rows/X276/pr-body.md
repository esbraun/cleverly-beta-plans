<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqTJUzLkNRYtaiKBGKCabJMw)_

## What this changes

`SurvivalDRTMLE` stated what the class does, not what the fit did (X276, audit finding EFA-093).
`guard=()` runs hazard `LTMLE`, but its labels and statuses were those of the corrected fit. Read
`src/cleverly/longitudinal/drift.py` first.

- **Support labels.** An empty guard with an estimated mechanism cited the study of the corrected
  fit, `G51.estimated`, on all three estimates. It now has the key of hazard `LTMLE`, so its arm
  risks read experimental and the difference reads `G32.survival_per_horizon`. With the treatment
  and every censoring factor declared, both guards keep `G51.declared`: the correction subtracts
  nothing there, and the study scored both fits.
- **Statuses.** An empty guard now withholds the interval at a bound that clips too many rows, and
  keeps the supplemented interval at a node with no event, as hazard `LTMLE` does.
- **Partly declared censoring.** A corrected fit that declares some censoring factors and estimates
  others read supported on `G51.declared`, a study in which the correction is zero. Its key now
  names each estimated visit (`estimated_censoring@t`), so no row matches.
- **Refusal and notes.** A refitted variance on an empty guard gets a refusal that is true of it
  (`EMPTY_GUARD_VARIANCE_REFUSAL`). The learner-assessment note about the correction prints
  only where it ran, and the weight-calibration note only where it moved a mechanism. The path-calibration readings name the empty guard `LTMLE`.

No estimate, influence curve or plug-in standard error changes.

## Evidence

`tests/unit/test_survival_guard_support.py` compares the empty guard with hazard `LTMLE` on eight
panels: key, estimates, curves, statuses, intervals and support records. The corrected fit on the
same draws keeps its own row and moves an estimate by more than 1e-4, so the comparison separates
two algorithms. Five mutation controls restore each replaced constant and show the check that fails.

The new module and 23 related modules pass: 7,713 tests.

Studies: none applies. No registered study fits an empty guard, and the two configurations of
`survival-dr-tmle` declare every mechanism or none, so no study key gains the new qualifier. It is
unaffected, as is `point-survival-curve-crossfit`, whose estimator does not change.

Edits to shared test files:

- `tests/tiers.py`: the new module joins `EVERY_WITH_STUDY_IMPORTS`, because it checks library
  behavior on a study's law.
- `tests/unit/test_boundary_node_variance.py`: the check that read the removed class constant now
  reads the behavior of both guards.

## Docs

Updated: `dr-tmle/theorem.md` (which row each guard reads), `longitudinal-tmle.md` (truncation
status, boundary supplement, support key), `inference.md` (both statuses), `scope-and-refusals.md`
(the new refusal).

Docs-waiver: docs/development/pull-requests.md: the change only adds one module name to a tier list
Docs-waiver: docs/development/testing-strategy.md: the change only adds one module name to a tier list
Docs-waiver: docs/technical-reference/index.md: its survival row describes the corrected estimator and its study, and neither changes
Docs-waiver: docs/user-guide/assessment.md: it does not describe the survival correction note, which now prints only where the correction moved a mechanism
Docs-waiver: docs/user-guide/longitudinal-estimators.md: LTMLE is unchanged and the page does not describe an empty survival guard
Docs-waiver: docs/user-guide/longitudinal-plans.md: only a docstring of the longitudinal estimator changed, and no plan behaves differently
Docs-waiver: docs/user-guide/longitudinal.md: it names SurvivalDRTMLE only for its memory guard, which does not change
Docs-waiver: docs/user-guide/methods-learners.md: it describes the default correction, whose settings, notes and results do not change
Docs-waiver: docs/user-guide/refutation.md: refutation verdicts read the method name that stays SurvivalDRTMLE, so none changes
Docs-waiver: docs/user-guide/survival-competing-events.md: it only links to the theory page, which this change updates
Docs-waiver: docs/user-guide/survival-fitting.md: it shows the default correction only, whose results and labels do not change
Docs-waiver: docs/user-guide/survival.md: its no-event row is about a risk of zero, which has no interval under either guard

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes: left to CI; the targeted modules above pass
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes (run as `sphinx-build -W`)
- [ ] `python -m build` and the install checks: left to CI, no packaging change
- [x] regenerated artifacts: none
- [x] `docs/roadmap.md`: no item covers this row

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YoGkbdT8rqhR8meGh
