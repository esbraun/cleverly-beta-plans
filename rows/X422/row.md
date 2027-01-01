---
priority: S3
title: [Make adaptive IPTW independent of the outcome's origin](scope.md)
status: plan stopped, one more turn on centring; statistical
owner: local builds (plan)
next: test centring with a higher round limit, with the error comparison that [the stopped plan](plan-report.md) did not reach
---

## Log

- 2027-01-01: X422 opened from the amendment of X415's plan.
- 2027-01-01: [First plan](plan-report.md) stopped: centring the outcome and joint calibration both remove the dependence on the origin, but on one ordinary sample they needed 25 and 30 rounds where the method needs 11, over the default limit of 20. Adding 7 to the outcome moved the ATE by more than .01 in 7 of 20 ordinary declared fits, at most .024 with standard errors near .15. That line tests speed, not quality, so centring gets one more turn with a higher limit. It is taken only if its errors are no larger.
