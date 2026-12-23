# X240 case-control support

## Current state

[PR #1275](https://github.com/esbraun/cleverly-tmle/pull/1275) is mergeable.
Library `audit/x240` and `audit/x240-rerun-sync` @ ed072c985 include
`audit/x240-grid` @ 51cec43b2 and main through #1278. CI 51262768930,
verification 51262769123 and docs impact 51262768908. Plans `audit/x240`
follows #2146. Reviews and GCP integration clear. 1,511 passed, 32 skipped.
Both GCP VMs deleted and disks checked. No active GCP jobs, studies or
decisions for Eric. See statistical-review-3.md for the current reading.

Scratch: TEMP/x240-checks, efa240-grid, efa240-tmle and efa-coord-plans worktrees.

Next, verify head checks, red main and conflicts, merge by merge commit,
confirm push CI, check stale PR runs and archive via tools/plans.py close-row
and a plans PR. Report next eligible row without claiming it.
