---
priority: S1.3
title: [Remove the support registry, its floors and their tests](scope.md)
status: plan cleared, free to build after X413; statistical
owner: none
next: build after X413 merges, [plan](plan.md) section 8; its last part after X418
---

## Log

- 2026-12-31: X414 opened.
- 2027-01-01: claimed for the plan.
- 2027-01-01: [Plan rev 1](plan.md) against the parts of X413: removes the registry and keeps the 628 longitudinal floors. The 117 point floors wait for a decision in X413, because the exported status still tells fits apart that the cautions treat alike.
- 2027-01-02: [Plan rev 2](plan.md) deletes the floors table and reads the one line at 20 clusters. 23 of 1,152 readings still differ between the rule with and without cautions.
- 2027-01-02: [second reading](reading-rev2.md): cleared. The 23 readings that differ all warn of poor overlap. Bounds of a target that the fit did not report now carry the cluster caution.
- 2027-01-02: the cluster caution of an unreported target reads the effective count of its own rows, with the same counter as a reported one.
