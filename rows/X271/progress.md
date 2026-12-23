# X271 progress

## Current state

- State — [Library PR 1276](https://github.com/esbraun/cleverly-tmle/pull/1276) in CI. Reviewed [plan](plan.md) and [runtime fixes](implementation-review-3.md). [Statistical claims](statistical-review-3.md) cleared independently.
- Branches — Plans `audit/x271` @ 30a15f5c379b and library `audit/x271` @ 2949063415f pushed (also on temporary audit/x271-check-b).
- Open PRs — Library 1276, mergeable at opening, jobs queued. PRs 1273 and 1275 touch the same code. Reconcile only if main conflicts or checks require it.
- Running jobs — GitHub Actions run 51236523718 and replacement docs-impact 51236530510. Awaiting GCP capacity for the additional targeted checks. GCP instance deleted, zero matching instances and disks confirmed. No studies or reruns.
- Open decisions — None for Eric.
- Next step — Confirm current-head CI and the family and outcome-by-arm checks. Remove the temporary branch after confirming ancestry. On conflict merge main, preserve both sets of controls, recheck affected paths on GCP and repeat review. After green merge, check main, cancel leftover runs, and close with tools/plans.py.
- Scratch: efa-x271-lib and efa-orch-2315 worktrees, temporary x271-primary.log and x271-reasons.log in their parent.

## Verification

The subtraction callback regression failed as expected on bdeda566241 with the supported label. Initial fixture failures exposed effective arm restrictions and the case-control map missing from means-only reconstruction. The fixtures now distinguish the sparse cases from positive controls. All floors stand. Integrated the main memory repair and updated sparse-arm and treatment-support rules at 9459d1b8433.

On GCP, 94 focused tests and 12 documentation examples passed at 92ddf74ca52. The 545 related checks, mypy on 369 files, prose with zero undecided findings and warning-strict docs build passed at 020a7710133. The last change covered by the focused rerun was tests only. Ruff lint and format passed at the final head. Docs impact passed with the [actual body](pr-body.md). The study classification and shared edits are recorded there.

The original PR run found two stale expectations. The pooled outcome-by-arm witness now distinguishes measured ratios from custom contrasts. The reconstructed ratio carries its shared input family and is pinned in the derived builder inventory. [Review 4](implementation-review-4.md) and [review 5](implementation-review-5.md) cleared both. Integrated main through 8777b6397e2 when GitHub reported the reading-output conflict. Docs impact and changed-file Ruff passed. Updating the body superseded the first docs-impact check. Verify the replacement on the same head before merge.
