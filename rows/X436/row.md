---
priority: S2
title: [Keep rows of weight 0 out of the last longitudinal counts and ratios](scope.md)
status: joined with X442 and main, waiting for independent review; statistical
owner: local builds (build)
next: independent review of codex/x442 at d8e3f25c, then one pull request with X442
---

## Log

- 2027-01-02: X436 opened from a reading of X432's repair.
- 2027-01-02: [Plan rev 1](plan.md) ([report](plan-report.md)): a row of weight 0 takes part in no decision of a fit. A sampled refutation that lost a treatment combination which a policy needs is refused.
- 2027-01-02: [independent review](independent-plan-review.md): 0 blockers, 2 majors, 2 minors. Both decisions stand. The build should be much smaller: the count of rows with weight is enough for the SE, and splits, families and level names stay as they are. A treatment arm held only by rows of weight 0 gets an estimate with a supported interval today; that is X437.
- 2027-01-02: claimed for the amendment and the build.
- 2027-01-02: [Plan rev 2](plan.md) and [build](build-report.md). Open: whether a clustered fit with positive weights only should use the same centring mass in its withheld SE.
- 2027-01-02: [review of plan rev 2 and the build](independent-build-review.md): 0 blockers, 1 major, 3 minors. A joint policy that needs a treatment combination no row holds gets a narrow, supported interval on main, so the row is S2 now and its check refuses that too.
- 2027-01-02: [Repaired](build-report.md): a treatment combination that no eligible row with weight holds is refused, whether rows of weight 0 hold it or nobody does.
- 2027-01-02: [the repair was read](independent-build-review.md): pass, 1 minor. Goes into one pull request with [X442](../X442/row.md).
- 2027-01-02: [Addition and join](build-report.md): the refusal names the missing arm or combination. Repaired on the way: the sampled refutation stopped at a mixed visit with two or more splits, and DR-TMLE with a missing treatment refused its default targets. Repair rev 3 is in [its own report](build-report-rev3.md).
