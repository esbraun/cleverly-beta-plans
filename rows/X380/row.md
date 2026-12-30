---
priority: S2
title: [Stop the leverage correction from inflating a working-model standard error where one cluster nearly decides a coefficient](scope.md)
status: reviewed, no finding open; cleverly-tmle PR 1371 waits for its merge
owner: local builds (build)
next: merge cleverly-tmle PR 1371 when every CI job is green, then close the row. X54's run waits for one main with X380, X353 and X385
---

## Log

- 2026-12-29: X380 opened, found by X54 S-l3 when it refitted its draws after X337 merged.
- 2026-12-29: claimed for the plan.
- 2026-12-30: the first rule failed its declared test on fresh designs: up to 4.9% of shown intervals withheld (limit 1%), coverage down by up to .0058 (limit .005).
- 2026-12-30: the second rule failed its declared test on eight other designs: coverage down by up to .0065 (limit .005), up to 1.32% withheld (limit 1%), errors up to 54 times the median (limit 10). Freed for a fresh planner.
- 2026-12-30: the scope now gives the real size on main: up to 5.4% of fits show an error over 10 times its median. Severity stays S2: the intervals are too wide and read `experimental`.
- 2026-12-30: claimed for the third plan. The four limits stay. A third failure stops the row.
- 2026-12-30: [rank](rank.md) checked at the floors and on supported fits. S2 stands.
- 2026-12-30: [third rule](confirmation-3.md) passed all four limits on eight fresh designs. [Plan rev 2](plan.md) awaits independent challenge.
- 2026-12-30: X310 finds the defect on 500 independent rows without clusters, in `BlipProjection`: 0.2% of fits, errors up to 24,000 times the earlier ones ([counts](blip-evidence.md)).
- 2026-12-30: the [independent plan review](independent-plan-review.md) clears the third rule: 0 blockers, 2 majors, 6 minors, none against the rule. It passes all four limits on new draws of the six designs that failed the first two rules, and it repairs the `BlipProjection` fits. Both majors were found by the challenge.
- 2026-12-30: plan rev 3 takes in both amendments. The change is [built](build-report.md): 28 new tests, 44 mutations caught, all 3,880 records without an active guard equal to main bit for bit.
- 2026-12-30: the [independent review](independent-review.md) of the finished change finds 0 blockers, 0 majors and 3 minors, all fixed in `d707a733` (documentation only). The hold is lifted.
