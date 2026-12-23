# X240 case-control support

## Current state

[PR #1275](https://github.com/esbraun/cleverly-tmle/pull/1275) merged to main as abde7b74b.
Library `audit/x240` and `audit/x240-rerun-sync` @ 35779d531 include
`audit/x240-grid` @ 51cec43b2 and main through #1276. CI 51302318071.
Plans `audit/x240` follows #2184. All reviews clear. See statistical-review-4.md
for the current reading. CI passed on ed072c985 before the last two integrations. All three
GCP VMs and disks removed. No active X240 study or decision for Eric.
Scratch: TEMP/x240-checks, efa240-grid, efa240-tmle and efa-coord-plans worktrees.

GCP on 35779d531 passed 1,693 tests with 32 skips, mypy on 369 files, prose and strict HTML build. PR run 51302318071 passed, with all test shards green. The 30 successful
checks include both docs-impact runs. Only main-specific reporting skipped.
Verified 35779d531 on origin/main. The intervening refutation change edits
no X240 files. No stale PR jobs. No additional study or comparator needed.

Main run 51320426391 succeeded at abde7b74b. Verified ancestry again at cd05a8457 and confirmed no active PR jobs. EFA-057 complete.
