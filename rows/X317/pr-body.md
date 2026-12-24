## What this changes

Start with `_structural_rows` in `src/cleverly/_support_rows.py`. A configuration match previously labelled every static regimen mean and built-in difference supported. X317 requires a check of the statistic itself, at the same visit and resolved plans, including the actual reference and exact continuous doses. A supported difference can have two experimental means. Blips and the reference mean retain their existing rules.

## Evidence

The inventory checks seven G42 rows against structural-nested-mean, structural-nested-mean-repeated and snmm-clustered-thin. The 114 primary and 144 positive calibration records include coefficients and width checks. Only directly scored, passing regimen statistics count. The tutorial's three-offer gain remains supported and both means become experimental.

The three studies above, snmm-near-floor, snmm-cell-floor, snmm-few-folds, blip projection and longitudinal refuter checks are unaffected. The change qualifies support after estimation. Inputs, fitted arrays, curves, intervals, study gates and canonical artifacts stay unchanged. No study reruns or evidence exemptions.

## Docs

Updated the longitudinal measured-target tables, structural dynamic effects, reading output, longitudinal estimators and the model-based-over-time example.

Docs-waiver: docs/technical-reference/index.md: The structural nested mean entry lists studies, comparator results and links. All remain unchanged.

Shared tests remove the seven-row undeclared exception, pin both directions of the inventory against study records, and replace blanket support assertions with per-estimate checks for scored and unscored targets. Mutations challenge the references, doses, gates, visits and interval kinds. The tutorial callback checks individual labels and retains numerical checks. No threshold or floor changed.

The first CI run exposed two remaining blanket assumptions. The shared summary tests now distinguish fully supported, mixed and in-sample fits. The learner advice tests require plain and wrapped learners to retain the structural rate condition even when the target is experimental. The target reason had dropped that condition. The fix retains it without directing a structural fit to an unavailable assessment. The repeated-fit docstring now describes the measured rows.

The mixed SNMM fixture now needs its support column. Added only its short and full entries to `WIDER_THAN_WIDTH`. The test pins the marked row, 71 columns without support, 85 with it, and the standard width for the other tables. The renderer and width limit are unchanged.

## Checks

- Structural support and deciding clusters passed 126 cases, then 3 including the added point-only control.
- Repeated fits and support rows passed 789 initially. After restoring the tracked C09 fixture, both C09 cases passed.
- The structural inventory and mutations passed 19 selected cases. Documentation links passed 82 cases.
- Changed-file Ruff, prose review and reader checks passed.
- After X237, 144 selected support, cluster and target inventory tests passed. X321 added unrelated sensitivity entries to the shared registry.
- On GCP, `python scripts/execute_notebook.py docs/examples/model-based-over-time.ipynb` at 6e54ac279c78 refreshed the notebook. Only the displayed set of support labels changed among the outputs. The targeted documentation runtime checks passed 9 standard cases and 1 slow refit.
- `python -m tests.docs_impact --worktree --body-file rows/X317/pr-body.md` passed with this body from the plans checkout. CI runs the repository-wide checks. No roadmap entry exists for this audit follow-up.
- Four focused summary checks passed. Both learner variants failed before the reason fix and passed afterward among nine targeted checks.
- All 24 selected SNMM summary-contract checks passed.
