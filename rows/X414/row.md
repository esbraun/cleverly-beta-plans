---
priority: S1.3
title: [Remove the support registry, its floors and their tests](scope.md)
status: step 2 of the build cleared, step 1 to be repaired; the rest waits for X413; statistical
owner: local builds (build)
next: after X413 merges, repair the evidence pages by the [review](build-review-1.md) and go on with step 3 of the [plan](plan.md), section 8; step 8 uses [the line of 20](../X418/result.md)
---

## Log

- 2026-12-31: X414 opened.
- 2027-01-01: claimed for the plan.
- 2027-01-01: [Plan rev 1](plan.md) against the parts of X413: removes the registry and keeps the 628 longitudinal floors. The 117 point floors wait for a decision in X413, because the exported status still tells fits apart that the cautions treat alike.
- 2027-01-02: [Plan rev 2](plan.md) deletes the floors table and reads the one line at 20 clusters. 23 of 1,152 readings still differ between the rule with and without cautions.
- 2027-01-02: [second reading](reading-rev2.md): cleared. The 23 readings that differ all warn of poor overlap. Bounds of a target that the fit did not report now carry the cluster caution.
- 2027-01-02: the cluster caution of an unreported target reads the effective count of its own rows, with the same counter as a reported one.
- 2027-01-02: Steps 1 and 2 (evidence pages, historical floors with X54) were built early on 08388378. Step 3 on waits until X413 has changed what users read.
- 2027-01-02: [Review of steps 1 and 2](build-review-1.md): the historical floors are right. The evidence pages carry three stale sentences about comparators and need one repair.
