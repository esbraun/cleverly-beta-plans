# X273 progress

## Current state

Library #1278 is mergeable after the X221 conflict. Both registry fields and their evidence rules survived. See the [sync review](sync-review.md) and [PR body](pr-body.md). Plans #2118 records 2,732 targeted passes before X221 and verified cleanup of the first VM.

- Library `audit/x273` @ 24f843ac2b4. Plans `audit/x273` @ 1fb217199cfa. CI restarted for the merge.
- No open decisions or studies. A capacity monitor waits to launch one hour of GCP checks. Inspect the fleet and reservations before resuming. Check arm invariance, registry, measured targets and inventories, long horizon, derivative support and types.
- Scratch: efa-orch-dec22p and efa-x273t worktrees.
- Next, verify the GCP checks and cleanup. Check for red main and conflicts, merge on green, verify main and archive.
