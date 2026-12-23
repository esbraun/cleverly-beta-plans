# X240 case-control support

## Current state

[PR #1275](https://github.com/esbraun/cleverly-tmle/pull/1275)
`audit/x240` @ f5c4719c8 includes `audit/x240-rerun-sync` at the same head
and `audit/x240-grid` @ 51cec43b2. The grid revision passed CI 51224855892.
Merged main ac229ecbc to resolve #1267. Current CI 51249327423, verification
51249327591 and docs impact 51249327529. Plans `audit/x240` follows #2140.
See statistical-review-3.md. The updated evidence supersedes the prior
counts and limitations. Both studies are reporting. The three conservative
cells are Design I untreated means at both counts and RR at one, under X315.

No X240 study or decision for Eric. First GCP wave cleaned up. GCP x240-check-b active (one hour), TEMP/x240-checks/sync.ps1 and sync.sh at f5c4719c8, output sync.log.
Scratch: TEMP/x240-checks, efa240-grid, efa240-tmle and efa-coord-plans worktrees.

Next, verify the integration and delete any launched VM and disks. Confirm
green PR jobs at the same head, no red main or conflict, then merge, check
main and formally archive with tools/plans.py close-row X240 via plans PR.
