---
priority: S1
title: [Limit placebo and E-value verdicts to unweighted fits](scope.md)
status: done; cleverly-tmle PR 1299 merged 2026-12-24 as `e4fbbc29`
owner: thread "Implement placebo and E-value verdict limits [X322]"
next: none
---

## Log

- 2026-12-23: X322 opened.
- 2026-12-23: Three small points on longitudinal verdicts added to the scope, from the review of cleverly-tmle PR 1285.
- 2026-12-23: Claimed for planning.
- 2026-12-23: Confirmed on main `ceddc6a3`, and wider: policies, regimes and working models are matched by the name the user gives them. [Plan](plan.md) rev 1.
- 2026-12-23: [Plan review 1](plan-review.md): 1 blocker, 3 majors, 7 smaller findings, all adopted in rev 2. It also covers static plans, the density ratio method of O5 and the update rule of point fits.
- 2026-12-23: [Plan review 2](plan-review-2.md): no blocker, 2 majors, 7 minors, all adopted in rev 3. The default `DRTMLE` will lose its placebo verdict, because its cells ran the pooled reduced regressions.
- 2026-12-23: [Plan review 3](plan-review-3.md): 1 blocker, 1 major, 5 minors, all adopted in rev 4. Binding propensity bounds and three arguments of `fit` also borrow verdicts. [settings.md](settings.md) gives every setting a home.
- 2026-12-23: [Plan review 4](plan-review-4.md): 1 blocker, 1 major, 3 minors, all adopted in rev 5. Declared bounds and the number of target times of a continuous-time fit are recorded.
- 2026-12-23: [Plan review 5](plan-review-5.md): ready to implement. Plan phase finished, [handoff](../../handoffs/X322.md) written, claim released.
- 2026-12-23: Claimed for implementation.
- 2026-12-24: cleverly-tmle PR 1299 merged as `e4fbbc29`, after two implementation reviews with every finding fixed and a green full CI run. It also fixes an older bug: the torch row-independence probe compared against uninitialised memory. The level gap that `test_the_level_gap_is_open` pins is left to X321.
