<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqKWYV6xjKBArpYcd4EmqDwm)_

## What this changes

An in-sample longitudinal fit now reads `supported` only while each of its regressions is narrow enough for the people behind it. The limits are one column per 50 effective rows, people or clusters that follow a plan, .20 columns per cluster where plan shares do not differ between clusters, and one column per 12.5 effective events. The events limit now also applies to in-sample point `TMLE` fits. Past a limit the label is `experimental`, and its reason names the regression, its width and the units.

A model that is fitted and evaluated on the same rows shrinks its own residuals, so the interval becomes too narrow. The formula for that loss sets the limits. Two studies check them.

Read `src/cleverly/_design_width.py` first, then `src/cleverly/longitudinal/_node_widths.py`.

Designs that a registered study already measured past a limit keep their label, in `src/cleverly/_studied_widths.py`. Each one passed its own calibration cell. There are 220, for 214 of the 1,049 scored targets.

## Evidence

- TODO `in-sample-design-width-longitudinal`: cells, commit.
- `in-sample-design-width-events`: 16 of 16 gated property cells and 3 of 3 accuracy tests pass, run at `f264877c`.
- No existing study is rerun. No registered label moves for a point fit. No scored longitudinal target loses its label either, counted over 2,000 draws of each cell near a limit.
- TODO tests run.

**Shared tests and allow-lists edited** (each for the new label or the new study, none to pass a cell):

- `tests/tiers.py`, `tests/docs_map.py`, `tests/unit/test_method_evidence.py` (`SAME_DRAW_FAMILIES` and the gated and reported property lists), `tests/studies/evidence/{descriptions,document,interval_audit,asymmetric_audit}.py`: entries of the two studies.
- `tests/conftest.py`: two fixtures that count every longitudinal regression as narrow enough, for small-panel tests of another part of the label.
- Study modules: each learner written for a study declares its columns, so that its width can be read. No fit changes.
- Unit tests whose small fits are now past a limit draw more rows, or assert the new label: `test_bootstrap_intervals`, `test_cluster_population`, `test_gformula_rule_support`, `test_longitudinal_repeats`, `test_ltmle_bootstrap`, `test_measured_targets`, `test_option_markov_order_witness`, `test_option_support`, `test_outcome_tail_grid`, `test_repeated_band_support`, `test_restricted_mean_estimand`, `test_support_review_fixes`, `test_truncation_label`.

## Docs

Updated: the inference reference (both width sections), point and longitudinal TMLE references, `methods-learners.md`, `reading-output.md`, `learned-rules.md`, `longitudinal.md`, `longitudinal-plans.md`, `longitudinal-estimators.md`, `survival-fitting.md`, and the evidence pages of the two studies.

Docs-waiver: docs/user-guide/data-design.md: study.py only passes the interval kind to the label helper, no declaration changed
Docs-waiver: docs/user-guide/estimands.md: study.py only passes the interval kind to the label helper, no estimand changed
Docs-waiver: docs/user-guide/refutation.md: only the wording of the width reason gained events, the page does not quote it
Docs-waiver: docs/user-guide/results-assessment.md: result objects only pass the interval kind to the label helper, no field changed
Docs-waiver: docs/user-guide/sensitivity.md: evalue.py only passes the interval kind to the label helper, no output changed
Docs-waiver: docs/user-guide/survival-competing-events.md: hazard fits log their width, the studied designs the page names keep their label
Docs-waiver: docs/user-guide/survival.md: hazard fits log their width, and the page links to survival-fitting.md, which states the event rule
Docs-waiver: docs/development/pull-requests.md: tests/tiers.py only lists new test modules, no rule or budget changed
Docs-waiver: docs/development/testing-strategy.md: tests/tiers.py only lists new test modules, no rule or budget changed
Docs-waiver: arm_events: private unit key of _design_width.py, the pages use its printed name
Docs-waiver: level_clusters: private unit key of _design_width.py, the pages use its printed name
Docs-waiver: level_equal_clusters: private unit key of _design_width.py, the pages use its printed name
Docs-waiver: level_rows: private unit key of _design_width.py, the pages use its printed name
Docs-waiver: plan_clusters: private unit key of _design_width.py, the pages use its printed name
Docs-waiver: plan_equal_clusters: private unit key of _design_width.py, the pages use its printed name
Docs-waiver: risk_clusters: private unit key of _design_width.py, the pages use its printed name
Docs-waiver: risk_equal_clusters: private unit key of _design_width.py, the pages use its printed name
Docs-waiver: risk_rows: private unit key of _design_width.py, the pages use its printed name
Docs-waiver: treatment_block_width: internal helper of the longitudinal design matrix, not part of the public API

## Checks

TODO

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4bRCYEFJukruecyWGu
