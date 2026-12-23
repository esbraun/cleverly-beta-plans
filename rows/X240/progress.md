# X240 case-control support

## Current state

Library `audit/x240` @ 51cec43b2. [PR #1275](https://github.com/esbraun/cleverly-tmle/pull/1275)
is mergeable, CI 51224855892, docs impact 51224855921, verification 51224855885.
First run failed the unnamed synthetic point request. All seven evidence
shards passed. The reviewed test-only fix also pushed as `audit/x240-grid`
is in the PR. Plans `audit/x240` follows #2104. Reviews clear, 1,457 GCP
checks passed and 32 skipped before the test-only fix. See implementation-review.md.
No VM, disk, study or decision for Eric.
Scratch: TEMP/x240-checks, efa240-grid, efa240-tmle and efa-coord-plans worktrees.

Next, verify the replacement jobs, PR head, mergeability and red main issues.
Merge by merge commit when clear. Verify main CI, cancel stale PR runs and
close X240 via tools/plans.py close-row and a plans PR. Report next free row only.
