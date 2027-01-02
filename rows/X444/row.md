---
priority: S2
title: [Count only the clusters that follow a plan's fixed visits when another visit has a policy or tilt](scope.md)
status: built with plan rev 2, waiting for independent review; statistical
owner: local builds (build)
next: independent review of [plan rev 2](plan.md) and the build at 9ce2f123 together, then the pull request after PR 1426
---

## Log

- 2027-01-02: X444 opened.
- 2027-01-02: Claimed for the plan.
- 2027-01-02: [Early challenge](plan-report.md): counting the clusters that follow the fixed visit lifts coverage from 91.0 to 94.3% (IPSI) and 94.4% (LTMLE). Decided: the guard of three effective clusters applies, as it does for fixed plans, although it withholds some intervals shown today, for example with four treated sites of 150, 30, 30 and 30 rows.
- 2027-01-02: [Plan rev 1](plan.md). Of the recorded few-cluster contrasts 3,629 rows would lose their interval and 213 passing coverage cells could turn. The plan asks for no rerun and drops those cells as support for a claim.
- 2027-01-02: [independent plan review](independent-plan-review.md) of rev 1: 0 blockers, 1 major, 2 minors. The count brings mixed plans to the coverage of fixed plans (93.8% against 93.5%), the guard and the no-rerun reading stand. Plans drawn at every visit but never on one arm have the same fault (88.0%) and must join.
- 2027-01-02: [Built](build-report.md): every plan that excludes someone at a visit counts only the clusters that follow it. In fresh paired draws of the scope law coverage goes from 87.5 to 91.9%; the standard error stays 14% too small there. No recorded cell at 40 or more clusters moves.
