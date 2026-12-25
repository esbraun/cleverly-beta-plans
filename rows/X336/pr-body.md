<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqT8GMDLA4mAWxNqzVVSDuUg)_

## What this changes

Projection and working-model intervals now read the units that decide them under every variance: linearized and refitted replicate weights and the cluster jackknife, besides rows and clusters. A linearized replicate curve carries a correction matched to the replicate design. A coefficient that fewer than 3 units decide has no interval.

A score assessment's risk rows carry the same correction, and a row that a cell without information could move by more than 0.25 standard errors has no interval. A calibration coefficient that reads such a cell has none either. A score assessment now refuses the jackknife and the refit before any learner.

Read `src/cleverly/inference/_projection_leverage.py` (`ReplicateForm`) first, then `src/cleverly/_score_cells.py`.

Row: X336

## Evidence

STUDY RESULTS PENDING

The committed draws of `projection-thin-cells`, `hazard-msm`, `blip-projection` and `conditional-projection` replay bit for bit (900 rows). The risk rows of three score studies move their median standard error by at most 0.2 percent, and each has a row in `tests/canonical/recorded-before.md`. A `verification` test recomputes the whole gate table of `projection-thin-cells`.

## Docs

Updated: `inference.md`, `replicate-weights.md`, `conditional-effects.md`, `msm-projections.md`, `blip-projections.md`, `longitudinal-tmle.md`, `scope-and-refusals.md`, `architecture-invariants.md`, and the user guide's `conditional-effects.md` and `data-design.md`.

Docs-waiver: docs/technical-reference/point-treatment-tmle.md: it describes arm means and contrasts, whose variance and references do not change, and it states no interval rule of a coefficient
Docs-waiver: docs/user-guide/estimands.md: it says how to choose an estimand and names no interval rule of a projection
Docs-waiver: docs/user-guide/longitudinal-estimators.md: its rule for a feature few people share is unchanged and now also holds under replicate weights
Docs-waiver: docs/user-guide/longitudinal-plans.md: its rule for a trait few people have is unchanged and now also holds under replicate weights
Docs-waiver: docs/user-guide/longitudinal.md: its replicate paragraph describes the standard error of the estimates and links the page that states the new coefficient rule
Docs-waiver: docs/user-guide/results-assessment.md: the saved fields and the status a withheld estimate shows are unchanged

## Checks

- [ ] pending

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4XvBwaoPjmr2bQUsZv
