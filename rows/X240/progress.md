# X240 case-control support

## Current state

[PR #1275](https://github.com/esbraun/cleverly-tmle/pull/1275) is mergeable.
Library `audit/x240` and `audit/x240-rerun-sync` @ 35779d531 include
`audit/x240-grid` @ 51cec43b2 and main through #1276. CI 51302318071.
Plans `audit/x240` follows #2171. All reviews clear. See statistical-review-4.md
for the current reading. CI passed on ed072c985 before the last two integrations. Both previous
GCP VMs and disks removed. No active X240 study or decision for Eric.
Scratch: TEMP/x240-checks, efa240-grid, efa240-tmle and efa-coord-plans worktrees.

Next, monitor the fleet for the reciprocal and cluster integration check (sync.ps1 with
ratio.sh) and the new CI. Do not repeat a passing check with no changes.
Verify green PR jobs, main health and mergeability, merge by merge commit,
confirm push CI, check stale PR runs and archive via tools/plans.py close-row
and a plans PR. Report next eligible row without claiming it.
