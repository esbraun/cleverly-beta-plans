---
priority: S3
title: [Give a restricted mean difference the same interval in any time unit](scope.md)
status: plan rev 2 cleared, waits for its build; statistical
owner: local builds (plan)
next: build [the plan](plan.md) with the [second review's](independent-plan-review-2.md) form of section 3 step 3, once the repair of `interval_reference` is on main
---

## Log

- 2026-12-30: X404 opened from the independent review of X394's build.
- 2027-01-01: claimed for the plan.
- 2027-01-01: [plan rev 1](plan.md) written ([report](plan-report.md)): the unit of time moves the limits in 60 of 60 ordinary comparisons; no study moves.
- 2027-01-01: [independent review](independent-plan-review.md) of rev 1: the rule is right; one major, the repair needs one factor on the difference and not a second record ([tested patch](review/one-factor.patch)).
- 2027-01-01: [plan rev 2](plan.md) uses one private factor on the difference, as the review asks. It builds on the repair of `interval_reference`, which merges first: without it shared rows add their variance twice.
- 2027-01-01: [second review](independent-plan-review-2.md) clears rev 2: 0 blockers, 0 majors. The unit variance is kept once and not rebuilt at each read ([tested patch](review/one-factor-2.patch)).
