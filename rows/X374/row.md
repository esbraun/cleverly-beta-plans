---
title: [Report the solved iterate of a bounded walk under iterate="best"](scope.md)
status: built, waiting for independent review; statistical
owner: local builds (build)
next: independent review of branch codex/x374 at 84d2ff98
---

## Log

- 2026-12-28: X374 opened.
- 2026-12-28: found by the review of the merge of main into X337, with a reproduction on `ad1a0f39`.
- 2027-01-01: [plan rev 1](plan.md) written: a whole five-fold fit shows the fault (.2789 with a false warning in place of .2703). Default fits do not change.
- 2027-01-01: [independent plan review](independent-plan-review.md): 0 blockers, 0 majors, 5 minors. Cleared to build.
- 2027-01-01: [Built](build-report.md) on main f53face3, branch codex/x374 at 84d2ff98. In the witness the distance from the solved fit falls from .707 to .145 standard errors. Open question, not part of this change: a direct `TMLE.retarget` at the original settings gives an interval back to fits marked sparse_arm_plugin, on main as well. The reviewer decides whether that is a row. The unfinished modules of the runner brief run in the pull request's CI.
