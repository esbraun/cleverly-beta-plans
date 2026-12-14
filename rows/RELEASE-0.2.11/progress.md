# RELEASE-0.2.11 progress

## Completed on 2026-12-14

[PR #1154](https://github.com/esbraun/cleverly-tmle/pull/1154) passed 37 checks
before merging at `5535a74b62a626d1de2b75dcd0d9d20686870487`. All 41 jobs in
[main CI](https://github.com/esbraun/cleverly-tmle/actions/runs/49391995064) passed on
that SHA. The annotated tag [v0.2.11](https://github.com/esbraun/cleverly-tmle/releases/tag/v0.2.11)
points to the same commit. The coordinating session published the GitHub release at
22:19:08 UTC and lifted the merge freeze. The post-merge cleanup check passed.

[Publish run 49405731580](https://github.com/esbraun/cleverly-tmle/actions/runs/49405731580)
passed validation, build and publication to [TestPyPI](https://test.pypi.org/project/cleverly/0.2.11/)
and [PyPI](https://pypi.org/project/cleverly/0.2.11/). The coordinator verified the wheel
and source archive SHA-256 digests on both indexes. A clean Python 3.12 environment
installed the production package from PyPI with only the pandas backend and passed
`scripts/smoke_backend.py pandas`. [Pages](https://github.com/esbraun/cleverly-tmle/actions/runs/49407122766)
deployed the [documentation](https://esbraun.github.io/cleverly-tmle/) from the release SHA.

X151 remains open for the [12 deferred registrations](plan.md#twelve-pending-records)
and its separate 0.2.12 work. Publication did not restart study runs.

## Earlier release checks

### 2026-12-14 20:20 UTC release checks

[PR #1154](https://github.com/esbraun/cleverly-tmle/pull/1154) is open at
`139d7b36d95b2af8890bf1be22bb6c1ebb3e6e98`. The implementation review corrected
learner pricing, cluster-count guidance and sensitivity limits. All 73 changed
interval screen rows matched the independent recomputation. All 28 notebooks
were re-executed on 0.2.11 and their stamps verified. TWINS retains 27 positivity
warnings with repository-relative locations. Local docs, mypy and Ruff passed.

[Python 3.13 shard 2/6](https://github.com/esbraun/cleverly-tmle/actions/runs/49363321746/job/151916358987)
at `fbb442b4a7` saw no simultaneous band in an unseeded replay test. The log did
not identify the withholding status. The new test fixture guarantees eligibility
across random partitions using balanced data and known probabilities. Both replay
tests retain `random_state=None` and verify a different multiplier seed changes
the critical values. All 121 longitudinal repeat tests passed locally.

[CI](https://github.com/esbraun/cleverly-tmle/actions/runs/49371885061) had 32
successful jobs with differential parts 3 and 6 running.
[Verification](https://github.com/esbraun/cleverly-tmle/actions/runs/49371884838)
was running. [Docs-impact](https://github.com/esbraun/cleverly-tmle/actions/runs/49371889265)
passed after the cancelled duplicate 49371885098. Main `608d54be0a` still fails G7.

Eric authorized direct deployment by the coordinating Codex session on eudaimonia.
That session owns the remaining [release steps](plan.md#6-steps), superseding the
earlier queue handoff. Recheck the final PR jobs, merge by merge commit when green,
then verify every job at that exact main SHA before tagging. Record the merge,
publish, GitHub release and Pages links here. The 12 pinned records remain with
X151 for registration after release.

### Earlier release snapshots

### 2026-12-14 16:48 UTC replacement PR head

GitHub now shows #1154 at `7cee077138cee31e330b035ecd6018a6449b3765`.
[CI](https://github.com/esbraun/cleverly-tmle/actions/runs/49339378346) and
[verification](https://github.com/esbraun/cleverly-tmle/actions/runs/49339378345)
started. Docs-impact run 49339378429 was followed by 49339442616. Check the
latest required runs for this head before merging. The old PR failures below
belong to the earlier head. Main still fails G7. The twelve pinned records
supersede #1152's claim that every affected study was regenerated.

### 2026-12-14 16:45 UTC

**Publication blocked.** [Gate audit](plan.md#2-gate-status)
supersedes the December 7 snapshot. The main push run 49197866213 failed on
`608d54be0a` (33 of 41 jobs failed). #1154 at `1bf82eec35` failed CI and
verification. No tag exists. The remediation branch is `codex/x151-release` at
`62211848e5`. Check live refs before resuming. No study jobs belong to this release thread.

Eric authorized publishing 0.2.11 and deferring the in-flight registrations on December 13.
The [X151 handoff](../X151/progress.md) records the permission and the post-release work.
The ledger at `8df9d039a6` pins all twelve records. Rerun permission does not enter into
the tag decision. The release does not restart the local queue.

## Earlier snapshots

2026-12-11 19:50Z: Eric narrowed the gate to the in-flight rows plus the small fixes listed in the
plan (see plan.md, just above section 2). X153, X166, X179, X154 and X148-F11 move to 0.2.12. The
release push thread, "Focus all work on the 0.2.11 release", merged tmle #1134 (X169-F1) and nudged
the X161, X164 and X169 threads. X182-F8 was already done: tmle #1099 (3b2c9c21) merged on 12-10, the clustered-in-sample-tmle study passes, and T12 is registered (records fixed in plans #1586). Next step: threads for X147-F13, X157-F7 and X168 minors.
Then re-check the gate once the X151, X158-F6 and X138 runs finish.

2026-12-07: plan rev 2 (`plan.md`), plan review 1 remediated (`plan-review-1.md`). Gate not met (section 2 of the
plan). No release branch, no running jobs. Next step: wait for audit rows to
close, keeping the plan's section 2 current.
