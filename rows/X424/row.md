---
priority: S1
title: [Cover the exact change of the PAF when few responders share one outcome](scope.md)
status: clearance of plan rev 2 withdrawn, waits for rev 3; statistical
owner: local builds (plan)
next: rev 3, which takes the fitted part from the targeted regression, then another reading. No build and no study before it
---

## Log

- 2027-01-01: X424 opened by the independent plan review of X399.
- 2027-01-01: [plan rev 1](plan.md) written. Both means move together for each group of responders, and the PAF is recomputed. It asks for S2 by guide/cautions.md section 4, because the observed coverage is above .90. The reviewer decides, and S1 stays until then.
- 2027-01-01: [independent plan review](independent-plan-review.md): 1 blocker, 1 major, 4 minors. Skipping a direction where the denominator reaches 0 leaves supported intervals that cover .884. One formula repairs it. Priority stays S1. Main covers .600 at that law. No label change first. X426 opened.
- 2027-01-01: [challenge checked](independent-plan-review-check.md). Confirmed B1 skipped direction and M1 missing extrap study cell. [Rev 2](plan.md) changes the rule and awaits a second reading. Google estimate .637 CPU-hours.
- 2027-01-01: [second reading](independent-plan-review-rev2.md): plan rev 2 and its study design cleared, 0 blockers, 0 majors, 2 minors. It ships without the clustered fits, which are now X428.
- 2027-01-01: the clearance of rev 2 is withdrawn by its reviewer. The formula removes a group's initial prediction, but the reported mean contains the targeted one. With the targeted prediction the coverage rises from .856 to .975 and from .920 to .980 in two untilted laws, and from .397 to 1.000 in the tilted law that stopped X399. The build was stopped.
