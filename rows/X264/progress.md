# X264

## Current state

- State: PJ1 and LJ1 fixed. The [repeat review](implementation-review-2.md), [claim review](claim-review.md), targeted GCP checks and [docs review](pr-body.md) passed. No waivers.
- Branches: library `audit/x264` @ a909f8bff3d and plans `audit/x264-results` @ 6b49a1a42a16 for fixed reports.
- PRs: Library [#1284](https://github.com/esbraun/cleverly-tmle/pull/1284) merged as 3c03a639b12 after full CI 51270162315 passed at a909f8bff3d. Plans #2080, #2085, #2099, #2119, #2124 #2125, #2150 and #2160 merged.
- Running jobs: None. Main CI passed, 26 jobs successful and both property jobs outside this push profile. Deletion of both GCP workers and their disks verified. No registered study changed.
- Scratch: Projects/efa-22p and Projects/efa-22t worktrees, ~/x264-trace and ~/x264-check.
- Open decisions: None.
- Next step: Complete. Merge run 51302178156 and PR cleanup run 51302176216 passed.

## Verification at 75fbf84b9e6

The fixed eight-case probe in external-review/external-follow-up-audit/probes/G/density_review.py (blob 27810a01f5f9995b35e6a30c7a94255527400900) produced [base](evidence/base.jsonl) and [head](evidence/head.jsonl) reports. Match on cell, requested route, published learner and count. All 158 numerical pairs, observed ratio calls, warnings, parent estimates and support, failure counts, t and p matched exactly. Each density report has L0, an undefined Boolean and a descriptive table. Both summaries state the classifier condition. Each classifier control kept its L2 pass. Head SHA256 03067347353f7c2765cd3a4fb545641e2bfac1959ca73efd3c03c711e1408f88.

On GCP with locked dev and docs dependencies, Python 3.13 and four pytest workers, 45 band registry tests passed. The other 13 modules gave 2,089 passes and one skip. These covered the adjacent registries, band design and placebo, refutation gate and reference, draw replay, input reuse, checkpoints, longitudinal refutation, sweep and plot matrix. Ruff lint and format, mypy (369 files), prose and nox docs exited zero. Docs impact passed against the final PR body.

## Fixed base check

At ba22c730a5d both PJ1 and LJ1 gave an L2 pass for density at 20, and L0 descriptive at 19. All four classifier controls returned L2. The 78 density and 80 classifier refits agreed with the corresponding parent route and the selected target. No failures. This checks decisions on fixed data only. Evidence SHA256 984a7bd2a8f4dffa77d7b42cc7efdcaf0bdeba10bd1312ed27bfb18339215b7a.

## CI follow-up

The full profile exposed a missing entry for the density ratio axis in the summary test. The only diff since the GCP run is the [reviewed shared test fix](ci-review.md). All 15 focused logic checks passed. Docs impact passed again against the updated body. No evidence or runtime code changed.
