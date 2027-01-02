<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqQixLsNwmJE7Tske5QJpLjG)_

## What this changes

A yes/no mean of a known rule gets its interval back when exactly one treatment level at the final visit shows one outcome value. X385 withholds it. The standard error becomes the ordinary one plus an allowance for the risk that the followers of that level did not show. It applies to exact `TMLE` and `LTMLE` with one or two yes/no decisions, without clusters, on one split. Every other refusal stands. Read `docs/technical-reference/inference.md`, "A binary rule mean with a constant final level", first, then `_mean_shift` in `src/cleverly/inference/_hidden.py`.

A separate small commit caps a diagnostic spread for fewer than six independent units. It changes no interval.

Row: X387

## Evidence

- **New gated study `level_means`, every gate passes.** The interval covers 0.985 to 1.000 of the selected samples in six laws, where the ordinary one covers 0.529 to 0.958. Length is 1.2 to 3.5 times the ordinary.
- **What moved.** On 80 random data sets with two engines, 59 estimates move, each a rule mean from withheld to shown. Point estimates, differences and all other estimates are identical.
- **No registered study moves**, so none reruns. Details are in the row's review.
- Independent review of the change, and an independent reading of each repair: clear.
- `CLEVERLY_TEST_TIER=static`: 12453 passed. 2 failed for rows that the lean checkout does not hold. Level, arm correction, constant level and serialization tests: 400 passed. mypy clean.

## Docs

Updated: `inference.md` and `longitudinal-tmle.md` in the technical reference, `evidence.md`, the new page `method-evidence/level-means.md`, `inference.md` and `longitudinal-estimators.md` in the user guide, the roadmap and the release notes.

Docs-waiver: docs/development/pull-requests.md: The declaration uses existing review and tier procedures.
Docs-waiver: docs/development/testing-strategy.md: The design test uses the existing once tier without a budget exception.
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: The targeting equations and separated-column refusal are unchanged.
Docs-waiver: docs/user-guide/longitudinal-plans.md: No plan declaration or treatment assignment changes.
Docs-waiver: docs/user-guide/longitudinal.md: Data preparation, fit options and cluster limits are unchanged.
Docs-waiver: docs/user-guide/results-assessment.md: Saved results still check differences and ratios independently of the marginal interval.
Docs-waiver: docs/user-guide/refutation.md: Refutation keeps the original plug-in standard error, statuses and test rules.
Docs-waiver: docs/user-guide/sensitivity.md: Bound and tilt calculations retain their original refusal and diagnostic spread.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (left to CI, lean checkout)
- [x] `python -m tests.docs_impact` passes
- [x] the documentation builds with `-W`
- [x] `docs/roadmap.md` is updated

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YoHF15SnuAYntGSNs
