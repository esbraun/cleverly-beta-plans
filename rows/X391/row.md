---
priority: S1
title: [A fold-evaluated report with one row in every fold prints an interval of width 0](scope.md)
status: rev 2 cleared; the owner chose the label only, rev 3 is being written; statistical
owner: local builds (plan)
next: plan rev 3, which lowers the label and withholds nothing, then its independent reading
---

## Log

- 2026-12-30: X391 opened from the independent review of X366's plan, major 5.
- 2026-12-30: claimed for the plan.
- 2026-12-30: S1. Supported ATT with three rows per fold covered 59.6% on the exact regression law in [the probe](gate.md).
- 2026-12-30: Two interval rules failed. See [decision evidence](decision.md).
- 2026-12-30: Second pass ready for independent challenge. [Design and checks](plan.md), [study exposure](study-screen.md). No library change.
- 2026-12-31: [Independent review](independent-plan-review.md) of plan rev 1: amend, then implement, 0/2/4. The weight ratio hides sound intervals at every sample size, and the smallest fold decides for ATT. One formula fixes both, and then no primary study draw loses an interval.
- 2026-12-31: Rev 2 checked all six findings. See [calculations and attacks](independent-plan-review-check.md) and [study decisions](plan.md#5-studies). The update check stays separate for X406.
- 2026-12-31: The [independent review](independent-plan-review.md) read the amendment and cleared rev 2 (87ba7d26), 0/0/0.
- 2026-12-31: Eric decided: do not hide the interval, only change the label. The interval of a flagged fold estimate stays and reads `experimental`.
- 2026-12-31: merged into [X413](../X413/scope.md) by the owner's choice of [cautions](../../guide/cautions.md). Its failing law is a test case there.
