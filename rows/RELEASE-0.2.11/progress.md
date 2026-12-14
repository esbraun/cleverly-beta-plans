# RELEASE-0.2.11 progress

## Current state

### 2026-12-14 16:48 UTC replacement PR head

GitHub now shows #1154 at `7cee077138cee31e330b035ecd6018a6449b3765`.
[CI](https://github.com/esbraun/cleverly-tmle/actions/runs/49339378346) and
[verification](https://github.com/esbraun/cleverly-tmle/actions/runs/49339378345)
started. Docs-impact run 49339378429 was followed by 49339442616. Check the
latest required runs for this head before merging. The old PR failures below
belong to the earlier head. Main still fails G7. The twelve pinned records
supersede #1152's claim that every affected study was regenerated.

### Earlier release snapshots

2026-12-14 16:45 UTC. **Publication blocked.** [Gate audit](plan.md#2-gate-status)
supersedes the December 7 snapshot. The main push run 49197866213 failed on
`608d54be0a` (33 of 41 jobs failed). #1154 at `1bf82eec35` failed CI and
verification. No tag exists. The remediation branch is `codex/x151-release` at
`62211848e5`. Check live refs before resuming. No study jobs belong to this release thread.

Eric authorized publishing 0.2.11 and deferring the in-flight registrations on December 13.
The [X151 handoff](../X151/progress.md) records the permission and the post-release work.
The ledger at `8df9d039a6` pins all twelve records. Rerun permission does not enter into
the tag decision. The release does not restart the local queue.

1. Finish #1154 remediation, review and CI. Recheck cost wording, TWINS and the pending
   ledger on the actual PR head. Reconcile missing study-change statements against the
   merge ledger. Tell the coordinator before merging.
2. Use the release plan's merge commit. Record the SHA and full successful push run on
   main, with no failed or cancelled jobs, before proceeding.
3. The local queue thread verifies version and head, pushes annotated `v0.2.11`, watches
   validation, build and TestPyPI, approves the PyPI deployment and verifies wheel and
   sdist. It creates the GitHub release from the reviewed notes and confirms Pages.
   Record the tag, publication and deployment links here before closing the release row.

## Earlier snapshots

2026-12-11 19:50Z: Eric narrowed the gate to the in-flight rows plus the small fixes listed in the
plan (see plan.md, just above section 2). X153, X166, X179, X154 and X148-F11 move to 0.2.12. The
release push thread, "Focus all work on the 0.2.11 release", merged tmle #1134 (X169-F1) and nudged
the X161, X164 and X169 threads. X182-F8 was already done: tmle #1099 (3b2c9c21) merged on 12-10, the clustered-in-sample-tmle study passes, and T12 is registered (records fixed in plans #1586). Next step: threads for X147-F13, X157-F7 and X168 minors.
Then re-check the gate once the X151, X158-F6 and X138 runs finish.

2026-12-07: plan rev 2 (`plan.md`), plan review 1 remediated (`plan-review-1.md`). Gate not met (section 2 of the
plan). No release branch, no running jobs. Next step: wait for audit rows to
close, keeping the plan's section 2 current.
