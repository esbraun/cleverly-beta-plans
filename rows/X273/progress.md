# X273 progress

## Current state

Production, tests and docs are pushed. Plans #2091, #2093 and #2096 merged. The [implementation review](implementation-review.md) and [repeat](implementation-review-2.md) are complete. The [PR draft](pr-body.md) still needs execution results.

- Library `audit/x273` @ 2c7ec2eab7c includes X302 via 7e728dbbc71. Plans `audit/x273` @ 962c42e3ef5a. No library PR.
- No open decisions or studies. Waiting for GCP capacity for a single one-hour check VM. Check fleet before launching or resuming. Do not duplicate a running check.
- Scratch: efa-orch-dec22p and efa-x273t worktrees.
- Next, run the new derivative cases, support, arm leverage, sweep and plot checks, lint, types, prose and strict docs on GCP. Mutate the reference and procedure gates separately. Recheck docs impact, main CI and X271 overlap before opening the PR.
