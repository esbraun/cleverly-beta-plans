---
priority: S3
title: [Make adaptive IPTW independent of the outcome's origin](scope.md)
status: plan rev 1 reviewed: amend, then implement; statistical
owner: local builds
next: amend the reason and the note as the [review](independent-plan-review.md) says, then build
---

## Log

- 2027-01-01: X422 opened from the amendment of X415's plan.
- 2027-01-01: [First plan](plan-report.md) stopped: centring the outcome and joint calibration both remove the dependence on the origin, but on one ordinary sample they needed 25 and 30 rounds where the method needs 11, over the default limit of 20. Adding 7 to the outcome moved the ATE by more than .01 in 7 of 20 ordinary declared fits, at most .024 with standard errors near .15. That line tests speed, not quality, so centring gets one more turn with a higher limit. It is taken only if its errors are no larger.
- 2027-01-01: [Plan rev 1](plan.md) after the second turn on centring: keep the method and document how far the outcome's origin moves the result. With a higher round limit centring still failed to solve the score in 8 ordinary fits that the present method solves, among 255 in the two affected designs ([comparison](comparison.md)).
- 2027-01-01: [independent review](independent-plan-review.md): documenting stands, 0 blockers, 2 majors, 2 minors. The failures that decided against centring come from a solver tolerance ([X429](../X429/scope.md)); centring is left out because it gains no accuracy and needs more rounds. The note must name `form="one_step"`, which does not depend on the origin.
