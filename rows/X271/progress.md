# X271 progress

## Current state

- State - [PR 1276](https://github.com/esbraun/cleverly-tmle/pull/1276) merged. Verified parents 913b0c66feb and 862775a3951, unchanged tree on library main at dc95503af3f7. The original callback witness failed before the change. Scope, implementation and statistical reviews are complete. [Main CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51302178156) passed on 3c03a639b121, a verified descendant of dc95503af3f7. GitHub replaced the queued [merge run](https://github.com/esbraun/cleverly-tmle/actions/runs/51300141043) after PR 1284 merged. The successor had 26 successes and two skips.
- Branches - Plans audit/x271 holds the final snapshot. The reviewed library head is on main.
- Open PRs - None for this row.
- Running jobs - None. Both GCP VMs and their disks are gone. No study or evidence update was needed.
- Open decisions - None.
- Next step - Archive X271 with PR 1276 and remove the listed scratch files and worktrees.
- Scratch: efa-x271-lib and efa-orch-2315 worktrees, temporary x271-primary.log and x271-reasons.log in their parent.

## Verification

The subtraction callback regression failed as expected on bdeda566241 with the supported label. Initial fixture failures exposed effective arm restrictions and the case-control map missing from means-only reconstruction. The fixtures now distinguish the sparse cases from positive controls. All floors stand. Integrated the main memory repair and updated sparse-arm and treatment-support rules at 9459d1b8433.

On GCP, 94 focused tests and 12 documentation examples passed at 92ddf74ca52. The 545 related checks, mypy on 369 files, prose with zero undecided findings and warning-strict docs build passed at 020a7710133. The last change covered by the focused rerun was tests only. Ruff lint and format passed at the final head. Docs impact passed with the [actual body](pr-body.md). The study classification and shared edits are recorded there.

The original PR run found two stale expectations. The pooled outcome-by-arm witness now distinguishes measured ratios from custom contrasts. The reconstructed ratio carries its shared input family and is pinned in the derived builder inventory. [Review 4](implementation-review-4.md) and [review 5](implementation-review-5.md) cleared both. Integrated main through 8777b6397e2 when GitHub reported the reading-output conflict. Docs impact and changed-file Ruff passed. Updating the body superseded the first docs-impact check. Verify the replacement on the same head before merge.

The integrated test on GCP reproduced the mismatch with the C10 declaration at 29ac96dbf48. Both ratio refusals are now pinned separately from the derivative-only comparison. The branch passed 956 tests plus two that needed the committed C09 selection folds restored. These 958 Python 3.11 checks include the two CI repairs. Type checking on Python 3.11 used incompatible NumPy stubs as described in ci.yml. The configured Python 3.12 check passed on all 369 source files. Prose has no undecided findings and docs impact passed with the updated PR body.

The conflict in inference/results.py needed both the point gap helper and the broader support condition helper. Reproduced lost cluster wording with point-only parents. Nine fixed-record checks and the original mutation passed after 862775a3951. Changed-file Ruff and docs impact passed. No third VM launched.
