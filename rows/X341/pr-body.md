<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqK74X52VnG8omh3891Bw4zY)_

## What this changes

An omitted-variable limit and a tilted interval no longer carry a supported label when a nuisance
model whose error they carry was fitted with a learner that has no column count: a tree, a forest,
boosting, neighbours, a network, isotonic
calibration, or the default library. The studies behind those labels cap the
columns of each nuisance model per row of data, and a learner with no count has nothing to hold to
that cap. In the probes of `tests/diagnostics/x341_uncounted_learners/`, bounds with boosting or a
forest for the treatment model fell below the coverage that the label states. Tilted intervals and
the default library showed no clear shortfall, and neighbours and networks were not probed. Those
labels go because the condition of their row cannot be checked.

- Each registry row that caps columns now names the models that need a count: the treatment model
  for the omitted-variable bounds (with the intermediate model when it is held and the response
  model when outcomes are missing), and the outcome
  model for a tilted interval and for the `+optimal_rule` rows.
- The fit records which of its models had no count, in `TMLEConfig.uncounted_models`.
- The summary says that the limit is descriptive, and names the model. A bound past its caps on
  covariates or columns now prints its cause too, where it printed a general note.
- A `PolynomialFeatures` step that returns its input adds no columns to the count. An in-sample fit
  near the width limit can gain a supported label through this. It is the one place where a label
  can widen.
- **For Eric:** two pages list what the support code may read of a learner. This change adds the
  column count to that list, as a condition of the theorem: `docs/architecture-invariants.md`
  ("Support labels do not track nuisance learners") and
  `docs/technical-reference/nuisance-learners.md`. The rule treats every learner without a count
  alike, and reads no measured performance.

No estimate, standard error, bound, limit, robustness value or tilted interval changes. Read
`src/cleverly/validation/_interpretation.py` first, then the section "Learners with no column count"
in `docs/technical-reference/validation-methods.md`.

Row: X341

## Evidence

- 11 fits, and 15 more in the independent check, give the same numbers bit for bit before and after
  the change. Only the label moves.
- No validation study was regenerated: the change withdraws labels and moves no number that a study
  records.
- The 15 tutorials that print these limits were rerun, and no stored output changes.
- Targeted tests: the new `test_uncounted_learner_limits_registry.py` (55 passed), and the registry,
  width, summary, tier, provenance, prose and link modules. CI runs the full suite.
- Shared tests edited: `tests/tiers.py` (two new modules), `test_design_width.py`,
  `test_crowded_fits_registry.py`, `test_ovb_limit_plain_registry.py`,
  `test_ovb_limit_plugin_registry.py`, `test_learned_rule_ovb_limits_registry.py`,
  `test_missingness_tilt_interval_registry.py`, `test_check_summaries.py` and
  `summary_fixtures/coverage.py` (a fixture for the new note). One test of the
  learned-rule rows is turned round: a forest for the held intermediate now loses the label.

## Docs

Updated: `docs/technical-reference/validation-methods.md`, four pages under
`docs/technical-reference/method-evidence/`, and `docs/user-guide/sensitivity.md`.

Docs-waiver: docs/development/pull-requests.md: the pull request procedure does not change
Docs-waiver: docs/development/testing-strategy.md: the tier list gains two modules and no rule changes
Docs-waiver: docs/technical-reference/index.md: its table names methods and studies, and none is added or moved
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: it describes the estimator, which does not change, and no limit label
Docs-waiver: docs/user-guide/refutation.md: the refutation checks and their results do not change
Docs-waiver: docs/user-guide/results-assessment.md: it does not describe the labels of sensitivity limits
Docs-waiver: uncounted_models: a record that the label reads, and the user guide describes the label
Docs-waiver: flexible_treatment: an internal cause, which the summary prints as a sentence
Docs-waiver: flexible_intermediate: an internal cause, which the summary prints as a sentence
Docs-waiver: flexible_outcome: an internal cause, which the summary prints as a sentence
Docs-waiver: flexible_response: an internal cause, which the summary prints as a sentence

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (left to CI)
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (left to CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings (none regenerated)
- [ ] `docs/roadmap.md` is updated (not needed: the row is tracked outside this repository)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4azKKooPA8y3LNMWZE
