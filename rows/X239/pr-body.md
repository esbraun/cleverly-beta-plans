<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq9KnpJ549qzifsiY5erFJHf)_

## What this changes

A `TMLE` with a missing treatment and outcome labelled all of its arm means, differences and ratios `supported`, and its study had scored one difference. An error that two arms share cancels in their difference and stays in each mean, so that evidence did not carry over. The same gap held for arms `low` and `mid` of the three-arm guarded `DRTMLE`.

This change closes the gap from both sides:

- **The label reads the estimate.** The point rows `D10.*`, `T53.stacked.*` and `T54.stacked` declare the arm functionals their studies scored, by arm code. Any other estimate of such a fit reads `experimental`, with a reason that names the measured ones. Every variance route that rebuilds a label (replicate weights, refits, cluster jackknife, retarget) passes the name of the estimate.
- **A new study measures the rest.** `composite-tmle-targets` scores all 17 arm functionals of the composite TMLE under three nuisance settings, and the guarded `low` against `mid` pair, at n = 3,000. All 159 gated cells and all 20 truth rows pass, and no fit failed. On that evidence the two `TMLE` rows and the three-arm `DRTMLE` row declare every arm functional. The two-arm `DRTMLE` rows rest on the earlier study, which scored all five.

**No estimate, standard error, interval or curve changes.** The implementation review compared 116 outputs with the base bit for bit.

What a user sees change:

- `result.contrast(...)` on a `D10`, `T53.stacked` or `T54.stacked` fit reads `experimental`, because no study scores an arbitrary function. Request the difference as `ATE()` for its own label.
- A direct call of `smooth_contrast`, `ratio_contrast`, `linear_functional` or `derived_bootstrap` in `cleverly.inference.results` reads `experimental` on a row that declares targets, point or longitudinal, because it cannot see what the estimate is. The result methods can, and check it.
- A ratio in reversed order counts as the same evidence on every row, as a reversed difference already did. On the longitudinal rows that declare a ratio, such as `G11.nodes4` at visit 4, the reversed ratio moves from `experimental` to `supported`.
- An E-value that divides by a reference mean also reads that mean's label.

Read `src/cleverly/_support.py` (`arm_targets`, `_qualify_point`, `unchecked_derived`) first, then the `D10` rows in `src/cleverly/_support_rows.py`.

## Evidence

- [The study page](https://github.com/esbraun/cleverly-tmle/blob/claude/project-thread-mj4wt2/docs/technical-reference/method-evidence/composite-tmle-targets.md). SE ratios of the 54 interval cells run from 0.987 to 1.013 and coverage from 0.945 to 0.955. Design, sizes and the reading of a red cell were declared before the run, after two design reviews.
- `tests/unit/test_measured_target_inventory.py` compares each declaration with the committed artifacts in both directions.
- `tests/unit/test_point_measured_targets.py` (new) pins the label of every reported name, and patched declarations turn off each part of the rule.
- `tests/unit/test_composite_tmle_targets_design.py` (new) recomputes the truths, efficiency bounds, seeds and pass probability.

Shared tests and lists changed. Each new entry is for the new study, except where the table says otherwise:

| file | change |
| --- | --- |
| `tests/tiers.py` | the two new modules |
| `evidence/property_verdicts.py`, `test_evidence_framework.py` | the control kind `untargeted_control`, which must read above the band |
| `test_method_evidence.py` | `target_bias` is bias-gated, `common_error` is reported, `untargeted_control` reads above the band, and the bias cells may share the calibration draws |
| `evidence/asymmetric_audit.py`, the two audit screens, `clause-bindings.csv` | the row of the new study; its rows already hold the shipped intervals |
| `evidence/registry.py`, `descriptions.py`, `document.py`, `support_cases.py` | registration, words, table rendering and one case for each row |
| `test_option_outcome_by_arm_witness.py`, `test_option_adjustment_witness.py`, `test_outcome_tail_grid.py` | for the label rule: the withheld stacked means and a rebuilt difference now read `experimental` |
| `test_measured_targets.py` | for the label rule: a direct bootstrap summary of a longitudinal fit |

## Docs

Updated: `point-treatment-tmle.md` (new section "Which composite estimates a study scored"), `inference.md`, `reading-output.md`, `data-design.md`, `evidence.md`, `scope-and-refusals.md`, `supported-estimands.md`, `longitudinal-tmle.md`, `option-outcome-by-arm.md`, `option-treatment-adjustment.md`, the parent study page, `red-cells.md`, the index and grid, and the new study page.

Docs-waiver: docs/development/pull-requests.md: only new test modules and one study join existing lists
Docs-waiver: docs/development/testing-strategy.md: only new test modules and one study join existing lists
Docs-waiver: docs/technical-reference/replicate-weights.md: the callbacks pass a name; no variance, label or refusal on this page changes
Docs-waiver: docs/user-guide/longitudinal-estimators.md: states no label of a reversed ratio; longitudinal-tmle.md carries that rule
Docs-waiver: docs/user-guide/longitudinal-plans.md: states no label of a reversed ratio; longitudinal-tmle.md carries that rule
Docs-waiver: docs/user-guide/longitudinal.md: states no label of a reversed ratio; longitudinal-tmle.md carries that rule
Docs-waiver: docs/user-guide/results-assessment.md: links the label page and states no label of a single estimate
Docs-waiver: docs/user-guide/sensitivity.md: says where the reasons for an experimental label print, and that does not change

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4aaxtKZH31QRhjap3T
