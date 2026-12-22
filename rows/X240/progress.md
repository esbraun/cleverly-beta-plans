# X240 case-control support

## Current state

Plans `audit/x240` @ f96efc047 has the claim and rev 1. Library worktree
`audit/x240` starts at main bd9cb302d16, with no library changes yet.
Direct RR and OR share a family and ratios derived from means inherit parent
support. Only RR has ratio interval evidence. Preserve the Design II limits.

Independent plan review in progress. No open X240 PRs, running jobs or
decisions for Eric. The GCP preview succeeded. Use GCP for expensive tests.
No study planned because no evidence or estimation procedure changes.

Next, address the review and land the plan after the main CI incident
(cleverly-tmle #1268, X218 repair). Verify both repo heads before opening.
