# X271 progress

## Current state

- State — [Library PR 1276](https://github.com/esbraun/cleverly-tmle/pull/1276) in CI. Reviewed [plan](plan.md), [statistical claims](statistical-review-3.md) and [inventory correction](implementation-review-6.md).
- Branches — Plans `audit/x271` @ 4b84150a92a4, library `audit/x271` @ 862775a3951 pushed. The temporary `audit/x271-check-b` has the same library tip.
- Open PRs — Library 1276. CI on ffe79122c1b passed but PR 1269 created a conflict. Integrated 913b0c66feb and remediated [review 7](implementation-review-7.md). [Review 8](implementation-review-8.md) cleared the change. Check run 51281865551.
- Running jobs — GitHub Actions only. Both GCP test instances deleted, zero matching instances and disks confirmed. No study or evidence regeneration.
- Open decisions — None for Eric.
- Next step — Verify all jobs on the current head and check conflicts. Merge when green, verify main CI, remove temporary branch and archive.
- Scratch: efa-x271-lib and efa-orch-2315 worktrees, temporary x271-primary.log and x271-reasons.log in their parent.

## Verification

The subtraction callback regression failed as expected on bdeda566241 with the supported label. Initial fixture failures exposed effective arm restrictions and the case-control map missing from means-only reconstruction. The fixtures now distinguish the sparse cases from positive controls. All floors stand. Integrated the main memory repair and updated sparse-arm and treatment-support rules at 9459d1b8433.

On GCP, 94 focused tests and 12 documentation examples passed at 92ddf74ca52. The 545 related checks, mypy on 369 files, prose with zero undecided findings and warning-strict docs build passed at 020a7710133. The last change covered by the focused rerun was tests only. Ruff lint and format passed at the final head. Docs impact passed with the [actual body](pr-body.md). The study classification and shared edits are recorded there.

The original PR run found two stale expectations. The pooled outcome-by-arm witness now distinguishes measured ratios from custom contrasts. The reconstructed ratio carries its shared input family and is pinned in the derived builder inventory. [Review 4](implementation-review-4.md) and [review 5](implementation-review-5.md) cleared both. Integrated main through 8777b6397e2 when GitHub reported the reading-output conflict. Docs impact and changed-file Ruff passed. Updating the body superseded the first docs-impact check. Verify the replacement on the same head before merge.

The integrated test on GCP reproduced the mismatch with the C10 declaration at 29ac96dbf48. Both ratio refusals are now pinned separately from the derivative-only comparison. The branch passed 956 tests plus two that needed the committed C09 selection folds restored. These 958 Python 3.11 checks include the two CI repairs. Type checking on Python 3.11 used incompatible NumPy stubs as described in ci.yml. The configured Python 3.12 check passed on all 369 source files. Prose has no undecided findings and docs impact passed with the updated PR body.

The conflict in inference/results.py needed both the point gap helper and the broader support condition helper. Reproduced lost cluster wording with point-only parents. Nine fixed-record checks and the original mutation passed after 862775a3951. Changed-file Ruff and docs impact passed. No third VM launched.
