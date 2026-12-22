---
order: 190
priority: S1
title: [Condition percentile bootstrap support on usable refits](scope.md)
status: Closed EFA-024 in cleverly-tmle #1246, main verified after #1254
owner: audit/x207
next: None. Acceptance verified.
fix: S1.5 | X207 | EFA-024 · Check percentile interval support against usable refits | [acceptance checks](scope.md#acceptance-criteria) and merge | audit/x207
---

## Log

- 2026-12-21: X207 claimed.
- 2026-12-21: X207 Reproduced both labels.
- 2026-12-21: X207 Plan review requires revision.
- 2026-12-21: X207 Revised plan.
- 2026-12-21: X207 Plan review clean.
- 2026-12-21: X207 Pinned failures.
- 2026-12-21: X207 Core checks passed.
- 2026-12-21: X207 Evidence review clean.
- 2026-12-21: X207 Implementation review clean.
- 2026-12-21: X207 Queued behind X199.
- 2026-12-21: X207 Fast suite started.
- 2026-12-21: X207 PR #1246 opened.

- 2026-12-22: X207 merged in [#1246](https://github.com/esbraun/cleverly-tmle/pull/1246) at 67e12827d41. Three finite binary ATE refits now report experimental with a reason, all 200 at 95% retain support, and the influence-curve interval and label agree. Checked direct and study fits, derived and missing targets, failures, levels, reports, plots, exports and saved results. The guide explains the 20-draw example. No license expanded or study verdict changed.
- 2026-12-22: X207 merged before PR CI finished. On the merge, 624 targeted tests and [every-cell verification](https://github.com/esbraun/cleverly-tmle/actions/runs/50989000212) passed. [#1249](https://github.com/esbraun/cleverly-tmle/pull/1249) addressed other merged changes behind the red suites. Push 51012781070 and full 51012982128 attempt 2 passed.
- 2026-12-22: X207 repaired the separate history timing failure in [#1254](https://github.com/esbraun/cleverly-tmle/pull/1254), retaining both workloads, 512 draws and the margin. Both full branch runs passed. All 47 jobs in [full CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51053758058) passed at 6a6e7896559, including X207. Local post-merge checks passed 485 tests there and 584 at 7bdbcd676a8.
- 2026-12-22: X207 closed after independent plan, evidence, implementation, shared-test and post-merge reviews.
