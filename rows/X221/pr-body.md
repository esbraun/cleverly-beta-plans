<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqPhaPRTp4wyFsztd3dzhoHQ)_

## What this changes

A survival or repeated-outcome fit labelled every risk, difference, visit and cause `supported` as soon as its configuration matched a support row. Many of those rows rest on a study that scored one difference at one visit. For example, on the fixed-weight fit (`G15`) all 15 estimates read `supported`, and only the visit-5 difference was ever measured. A bias that two arms share cancels in the difference and stays in each risk, so the difference is no evidence for them.

Each support row of a curve now declares the targets its gated cells scored (statistic, regimens, cause, visits, interval kind), and an estimate that no declared target covers reads `experimental`, with a reason that names what was measured. **No estimate, standard error, interval, band or curve changes.** Read `src/cleverly/_support.py` (`Target`, `MeasuredTarget`, `qualify_target`) first, then `_measured_targets` in `src/cleverly/_support_rows.py`.

What a user sees change:

- labels of unmeasured estimates on curve fits and on the held end-of-study fit (`G14.end_of_study`) move from `supported` to `experimental`. No label moves the other way.
- the summary says "cleverly marks {names} experimental, because the validation study of this kind of fit measured other estimates". Restricted means that no cell calibrated use the same sentence.
- the plan each study used for a rule or policy is stated in the row's `limits` for `G11`, `G12`, `G13`, `G18`, `G24.survival.in_sample`, `G27`, `G31.three_arm`, `G38`, `G48.in_sample` and `G48.cross_fitted`.
- ratios, restricted means and percentile intervals keep their own calibration: they are read against their own cells, not against the labels of the risks they combine.

End-of-study rows with several decisions declare no targets yet. Their label still describes the configuration alone, and the docs say so. A second pull request covers them.

## Evidence

- `tests/unit/test_measured_target_inventory.py` (new) reads the primary scenarios and every calibration cell of each study's committed artifacts. The declarations must match in both directions, each cell must be placed on exactly one target or named as evidence for another row, and a row must state the shortfall of each red cell it rests on.
- `tests/unit/test_measured_targets.py` (new) refits the studies' own draws, pins which estimates read `supported`, checks that no number moves, and turns off each part of the rule in turn; every mutation moves a pinned label.
- No study was rerun and no artifact changed. No label enters a registered verdict.

Existing tests updated because they pinned the old labels:

| test | change |
| --- | --- |
| `test_gformula_rule_support.py` (2 tests) | the `G29.g3` fit keeps its row, and only its four measured estimates are supported |
| `test_hazard_time_varying_study_design.py`, `test_hazard_time_varying_multinode_study_design.py` (`test_each_row_covers_its_fit_and_licenses_it`) | the cross-fitted rows support the scored estimates only |
| `test_longitudinal_ratio_trim_hazard.py` (`test_a_trimmed_held_fit_reads_its_support_row`) | the two last-visit risks only |
| `test_longitudinal_score_label.py` (`test_a_fit_that_met_its_declared_rule_keeps_its_label`) | the measured estimates stay supported, and the mutation is now read from the reason |
| `tutorial_semantics/` `separable_effects.py`, `weekly_outcomes.py`, `discharge_to_readmission.py` | the labels these notebooks print |

Shared lists changed: `tests/tiers.py` (two new modules), `tests/docs_map.py` (`_target_descriptors.py` joins "support labels"), `tests/studies/support_cases.py` (helpers that return a study's fit and resolved plans).

## Docs

Updated: `reading-output.md`, `survival-competing-events.md`, `policies.md`, `longitudinal-plans.md`, `plots.md`, `longitudinal-estimators.md`, `methods-learners.md`, the technical reference (`longitudinal-tmle.md` has the new section "Which estimates a support row covers"), nine method-evidence pages, and three tutorials re-executed.

Docs-waiver: docs/development/pull-requests.md: only two new test modules join existing tiers
Docs-waiver: docs/development/testing-strategy.md: only two new test modules join existing tiers
Docs-waiver: docs/user-guide/longitudinal.md: its supported examples are end-of-study fits, whose labels do not change
Docs-waiver: docs/user-guide/results-assessment.md: links the label page and states no per-estimate label
Docs-waiver: odds_ratio: a statistic name inside the declarations, never passed by a user
Docs-waiver: row_record: the record kept before the target check, read by derived estimates only

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Zd7LRpkWrhnGJpo4x
