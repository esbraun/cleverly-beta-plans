---
priority: S2
title: [Withhold plan contrasts that miss although the bound clips under 5%](scope.md)
status: plan rev 4 final; waits for cleverly-tmle PR 1318 (X54)
owner: thread "Fix narrow plan-contrast intervals under clipping [X340]"
next: implementation, from [progress.md](progress.md)
---

## Log

- 2026-12-25: X340 opened, found by the plan review of X338.
- 2026-12-25: raised to S2: a kept contrast covers .76 at 16,000 rows on a second law.
- 2026-12-25: claimed for the plan phase.
- 2026-12-25: [plan](plan.md) rev 1: the count of clipped rows gives way to the ratio of the reported SE to the one at the raw weights. The gap is wider than reported: .39 at 16,000 rows with a wrong outcome model and 1.8% clipped.
- 2026-12-25: [plan review](plan-review.md): amend, 1 blocker and 4 majors, none against the rule itself. Rev 2 adds separable fits, gives derived contrasts their own ratio, computes hazard curves per horizon, and gates cells that sit on the cut.
- 2026-12-25: [repeat review](plan-review-2.md): amend, 2 majors and 6 minors. Rev 3 stores the deciding ratio on the estimate and gates the shown intervals near the cut against .925 as well.
- 2026-12-25: [third review](plan-review-3.md): no blocker or major. Rev 4 answers its 3 minors and 2 nits. The plan phase is done. X338 follows this rule and this row.
