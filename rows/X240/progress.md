# X240 case-control support

## Current state

Plans `audit/x240` @ df9c8350b has the claim and rev 2. Library worktree
`audit/x240` starts at main bd9cb302d16, with no library changes yet.
Direct RR and OR share a family and ratios derived from means inherit parent
support. Only RR has ratio interval evidence. Preserve the Design II limits.

Rev 2 addresses the preliminary review at 132c8e951. No open X240 PRs, running jobs or
decisions for Eric. The GCP preview succeeded. Use GCP for expensive tests.
No study planned because no evidence or estimation procedure changes.

Scratch: TEMP/x240-checks (private test helpers), efa240-tmle and efa-coord-plans worktrees.

Next, land the plan and repeat the review in a fresh context after the main CI incident
(cleverly-tmle #1268, X218 repair). Verify both repo heads before opening.
