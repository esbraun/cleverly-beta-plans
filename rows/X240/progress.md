# X240 case-control support

## Current state

Plans `audit/x240` follows #2095. Library `audit/x240` @ 67cde0106 pushed.
[PR #1275](https://github.com/esbraun/cleverly-tmle/pull/1275) queued, CI
51209178444, docs impact 51209178519, verification 51209178520.
Reviews clear. GCP integration passed 1,457 with 32 skips. See
implementation-review.md for commands and the incomplete broad attempt.
The launcher VM was deleted and both instance and disk lists returned zero
matches. No study, active GCP job or open decision for Eric.
Scratch: TEMP/x240-checks, efa240-tmle and efa-coord-plans worktrees.

Next, check PR head, all jobs, mergeability and red main issues. Merge by
merge commit when clear. Verify main CI, cancel any stale PR runs and close
X240 via tools/plans.py close-row and a plans PR. Report next free row only.
