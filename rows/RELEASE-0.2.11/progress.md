# RELEASE-0.2.11 progress

## Current state

2026-12-11 19:50Z: Eric narrowed the gate to the in-flight rows plus the small fixes listed in the
plan (see plan.md, just above section 2). X153, X166, X179, X154 and X148-F11 move to 0.2.12. The
release push thread, "Focus all work on the 0.2.11 release", merged tmle #1134 (X169-F1) and nudged
the X161, X164 and X169 threads. X182-F8 was already done: tmle #1099 (3b2c9c21) merged on 12-10, the clustered-in-sample-tmle study passes, and T12 is registered (records fixed in plans #1586). Next step: threads for X147-F13, X157-F7 and X168 minors.
Then re-check the gate once the X151, X158-F6 and X138 runs finish.

2026-12-07: plan rev 2 (`plan.md`), plan review 1 remediated (`plan-review-1.md`). Gate not met (section 2 of the
plan). No release branch, no running jobs. Next step: wait for audit rows to
close, keeping the plan's section 2 current.
