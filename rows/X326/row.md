---
priority: S3
title: [Decide which levels the plain omitted-variable limits may claim](scope.md)
status: Part B, cleverly-tmle PR 1321 open (branch `claude/project-thread-slk783` @ 0bff01963185), reviews answered; it merges after #1318. Part A is merged (PR 1310)
owner: thread "Check new omitted-variable limits in a study [X326]"
next: merge PR 1321 when its checks are green, then close the row; state in [progress.md](progress.md).
---

## Log

- 2026-12-23: X326 opened by the X321 plan review.
- 2026-12-24: claimed for the plan phase (plan and plan review only).
- 2026-12-24: plan rev 1. It found a coverage defect in the limits of binary arm means, and Part A repairs it.
- 2026-12-24: plan review 1 (0 blockers, 7 majors, 8 minors, all adopted); plan rev 2.
- 2026-12-24: plan review 2 (0 blockers, 3 majors, 7 minors, all adopted); plan rev 3.
- 2026-12-24: plan review 3 (0 blockers, 1 major, 5 smaller, all adopted); plan rev 4.
- 2026-12-24: plan review 4: implement (2 nits, fixed in rev 5). The plan phase is done.
- 2026-12-24: claimed for the implementation of Part A.
- 2026-12-24: X326 #1310 (`claude/project-thread-r5yci1` @ e9bc7c70f880) before X314 (`codex/x314-predictive` @ fc4b3f216c0) on inference.md, recorded-before.md and tests/tiers.py. X314 takes the earlier merge and preserves X326 entries.
- 2026-12-24: X326 #1310 (`claude/project-thread-r5yci1` @ e9bc7c70f880) before X315 (`codex/x315-variance` @ 19982e5de59) on tests/tiers.py, inference docs, recorded-before.md and affected OVB evidence. X315 takes the earlier merge and checks the X26 diagnostic and endpoints before its rerun. No action for X326.
- 2026-12-24: X326 #1310 (claude/project-thread-r5yci1 @ cc6681e850d2) lands before X316 (codex/x316-risks @ 4332c5dfc772) on tests/tiers.py. X316 preserves both sets of tests after merge. No action for X326.
- 2026-12-24: Part A merged in cleverly-tmle PR 1310 with the rule of plan rev 7. Part B is free.
- 2026-12-24: claimed for Part B. The study module is on cleverly-tmle `claude/project-thread-slk783`.
- 2026-12-25: Independent review of the Part B change (`9d282be4..21e357e4`, two passes) and its check landed ([check](independent-review-b-check.md)). One blocker to fix before the merge: a pipeline step that the column count does not read keeps a wide model licensed (S1). One major, text: limits at a benchmarked strength leave out the benchmark's own error (F1). No study reruns.
- 2026-12-25: the declared run passed every gate and is registered. The blocker S1 and the major F1 of the independent review are fixed in cleverly-tmle PR 1321 ([remediation-b.md](remediation-b.md)). X341 opened for tree learners.
