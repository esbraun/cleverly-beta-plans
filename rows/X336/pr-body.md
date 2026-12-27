<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqT8GMDLA4mAWxNqzVVSDuUg)_

## What this changes

Projection and working-model intervals now read the units that decide them under every variance: linearized and refitted replicate weights and the cluster jackknife, besides rows and clusters. A linearized replicate curve carries a correction matched to the replicate design. A coefficient that fewer than 3 units decide has no interval, and a contrast of such coefficients under the refit reads the refits. Every band and joint test reads the same degrees of freedom as its intervals.

A score assessment's risk rows carry the same correction, and a row that a cell without information could move by more than 0.25 standard errors has no interval. A calibration coefficient that reads such a cell has none either. A score assessment now refuses the jackknife and the refit before any learner.

Read `src/cleverly/inference/_projection_leverage.py` (`ReplicateForm`) first, then `src/cleverly/_score_cells.py`.

Row: X336

## Evidence

The new study [`replicate-thin-projections`](https://github.com/esbraun/cleverly-tmle/blob/claude/project-thread-i9wihp/docs/technical-reference/method-evidence/replicate-thin-projections.md) draws 80 sampling units, six to nine of which hold the feature, under JKn, BRR and bootstrap weights. All 54 gates declared before the run pass, on 60,000 to 240,000 fits a cell. The thin coefficients cover 0.947 to 0.958. On the same fits without the correction they cover 0.866 to 0.901. The joint test rejects 4.9% at 5%, against 11.9% without it. Estimates that rest on every unit are less than 0.3% wider. Under the cluster jackknife and refitted replicates the study only reports: 0.958 to 0.966.

The run is at `89fd4bbc`. After the merge of main, 405 of its fits (2,115 rows) replay bit for bit.

The committed draws of `projection-thin-cells`, `hazard-msm`, `blip-projection` and `conditional-projection` replay bit for bit (900 rows). The risk rows of three score studies move their median standard error by at most 0.2 percent, and each has a row in `tests/canonical/recorded-before.md`. A `verification` test recomputes the whole gate table of `projection-thin-cells`.

## Docs

New: `method-evidence/replicate-thin-projections.md`, with its row in the validation grid. Updated: `inference.md`, `replicate-weights.md`, `conditional-effects.md`, `msm-projections.md`, `blip-projections.md`, `longitudinal-tmle.md`, `scope-and-refusals.md`, `architecture-invariants.md`, and the user guide's `conditional-effects.md` and `data-design.md`.

Docs-waiver: docs/technical-reference/point-treatment-tmle.md: it describes arm means and contrasts, whose variance and references do not change, and it states no interval rule of a coefficient
Docs-waiver: docs/user-guide/estimands.md: it says how to choose an estimand and names no interval rule of a projection
Docs-waiver: docs/user-guide/longitudinal-estimators.md: its rule for a feature few people share is unchanged and now also holds under replicate weights
Docs-waiver: docs/user-guide/longitudinal-plans.md: its rule for a trait few people have is unchanged and now also holds under replicate weights
Docs-waiver: docs/user-guide/longitudinal.md: its replicate paragraph describes the standard error of the estimates and links the page that states the new coefficient rule
Docs-waiver: docs/user-guide/results-assessment.md: the saved fields and the status a withheld estimate shows are unchanged
Docs-waiver: docs/development/pull-requests.md: tests/tiers.py gains one line that places the new design test, and no rule about pull requests changes
Docs-waiver: docs/development/testing-strategy.md: tests/tiers.py gains one line that places the new design test, and no tier rule changes

## Checks

- [x] targeted tests: replicate, jackknife, projection, score, contrast, support, study, audit, provenance and documentation modules
- [x] `ruff`, `mypy`, `nox -s docs`, `python -m tests.docs_impact`
- [x] implementation review, independent review and two study design reviews; every finding is fixed
- [ ] the fast suite: CI runs it, with the `full-ci` label because library and shared evidence code change

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4XvBwaoPjmr2bQUsZv
