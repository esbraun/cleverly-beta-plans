---
title: [Size plain SNMM intervals and the SNMM model check by the rows that decide them](scope.md)
status: snmm-few-rows registered with 87 passing gates (cleverly-tmle #1328 merged)
owner: implementation thread, branch `claude/project-thread-b4vxmq`
next: Confirm close-out with the row owner and archive when complete.
---

## Log

- 2026-12-24: X327 opened, found by the X319 plan.
- 2026-12-25: X137's equivalence run found that rounding noise enters the count behind the Satterthwaite degrees of freedom. Added to the scope.
- 2026-12-25: Claimed for the plan phase.
- 2026-12-25: Plan rev 1 landed. The main defect is rare events: a cell with no event leaves its variance out, and those intervals covered 0. The model check holds its level and needs no change.
- 2026-12-25: [Plan review 1](plan-review-1.md) found 2 blockers and 5 majors. Rev 2 answers them: a simpler rule for rows whose outcome never varies, gates on the decision itself, and a solve that clears rounding.
- 2026-12-25: [Plan review 2](plan-review-2.md) found 1 blocker and 2 majors in the rule for constant outcomes. Rev 3 answers them: it counts the events behind each estimate, and withholds above a 10% share.
- 2026-12-25: [Plan review 3](plan-review-3.md) found no blocker and 2 majors, answered in rev 4. Plan phase finished. Released for the implementation phase.
- 2026-12-25: Claimed for the implementation phase.
- 2026-12-25: Independent review of the change (`36006ebb...f94d0682`) and its check landed ([check](independent-review-check.md)). No blocker. Both majors are closed at `7996c4de`. Open: three minors for the merge (2, 3, 5), and three points of the study before it is declared (7, 8, 10). No repeat is needed.
- 2026-12-26: CI repair on cleverly-tmle #1328 at `6091bb30`. See [progress](progress.md).
- 2026-12-26: Review and CI complete. Merged at `21689855`. [#1331](https://github.com/esbraun/cleverly-tmle/pull/1331) now checks beta quantiles before the test matrix.
