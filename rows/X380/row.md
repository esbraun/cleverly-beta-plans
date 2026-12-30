---
priority: S2
title: [Stop the leverage correction from inflating a working-model standard error where one cluster nearly decides a coefficient](scope.md)
status: waiting for independent review of plan rev 2, third rule
owner: local builds (plan)
next: independent challenge of [rev 2](plan.md) before library code. [Third test](results-3.md) passed. S-l3 of X54 waits for the fix.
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
