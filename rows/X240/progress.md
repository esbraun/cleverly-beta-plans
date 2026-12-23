# X240 case-control support

## Current state

[PR #1275](https://github.com/esbraun/cleverly-tmle/pull/1275) is mergeable.
Library `audit/x240` and `audit/x240-rerun-sync` @ 6d6e42470 include
`audit/x240-grid` @ 51cec43b2 and main through #1269. CI 51283532193.
Plans `audit/x240` follows #2152. All reviews clear. See statistical-review-3.md
for the current reading. CI passed before this latest merge. Both previous
GCP VMs and disks removed. No active X240 study or decision for Eric.
Scratch: TEMP/x240-checks, efa240-grid, efa240-tmle and efa-coord-plans worktrees.

Next, monitor the fleet for the cluster integration check (sync.ps1 with
cluster.sh) and the new CI. Do not repeat a passing check with no changes.
Verify green PR jobs, main health and mergeability, merge by merge commit,
confirm push CI, check stale PR runs and archive via tools/plans.py close-row
and a plans PR. Report next eligible row without claiming it.
