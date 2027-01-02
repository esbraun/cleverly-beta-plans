---
priority: S2
title: [Count only the clusters that follow a plan's fixed visits when another visit has a policy or tilt](scope.md)
status: reviewed with plan rev 2, clear; statistical
owner: local builds (build)
next: merge cleverly-tmle PR 1430 on green, then close
---

## Log

- 2027-01-02: X444 opened.
- 2027-01-02: Claimed for the plan.
- 2027-01-02: [Early challenge](plan-report.md): counting the clusters that follow the fixed visit lifts coverage from 91.0 to 94.3% (IPSI) and 94.4% (LTMLE). Decided: the guard of three effective clusters applies, as it does for fixed plans, although it withholds some intervals shown today, for example with four treated sites of 150, 30, 30 and 30 rows.
- 2027-01-02: [Plan rev 1](plan.md). Of the recorded few-cluster contrasts 3,629 rows would lose their interval and 213 passing coverage cells could turn. The plan asks for no rerun and drops those cells as support for a claim.
- 2027-01-02: [independent plan review](independent-plan-review.md) of rev 1: 0 blockers, 1 major, 2 minors. The count brings mixed plans to the coverage of fixed plans (93.8% against 93.5%), the guard and the no-rerun reading stand. Plans drawn at every visit but never on one arm have the same fault (88.0%) and must join.
- 2027-01-02: [Built](build-report.md): every plan that excludes someone at a visit counts only the clusters that follow it. In fresh paired draws of the scope law coverage goes from 87.5 to 91.9%; the standard error stays 14% too small there. No recorded cell at 40 or more clusters moves.
- 2027-01-02: [independent review](independent-review.md) of plan rev 2 and the build 9ce2f123: clear. Mixed plans now cover 94.8%. The cluster jackknife removes the short standard error, so it needs no row. No recorded cell has more than 39 clusters.
- 2027-01-02: main joined, cleverly-tmle PR 1430 opened with the release paragraphs of X440 and X444.
