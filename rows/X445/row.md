---
priority: S1
title: [Carry the allowance for hidden outcomes into any contrast built by hand](scope.md)
status: built, waiting for independent review; statistical
owner: local builds (build)
next: independent review of cleverly-tmle branch `codex/x445` f11dba81 with its study design, then the study
---

## Log

- 2027-01-02: X445 opened, from the reading of X441 and its reviewer. PR 1427 corrects the simple cases and marks the rest.
- 2027-01-02: claimed for the plan, on the branch of PR 1427.
- 2027-01-02: [Plan rev 1](plan.md) with its [report](plan-report.md): recompute the allowance for the combined curve of every linear contrast. Mean of two risks in a rare group: coverage 84.0% today, 95.5% with the rule. Nonlinear functions keep a sentence (a working decision, open to the review). Confirming study: 0.6 CPU-hours.
- 2027-01-02: [Independent plan review](independent-plan-review.md): 0 blockers, 3 majors, 4 minors. When one risk dominates, the rule covers 90.5% to 93%; with X441's term it covers about 95%. The allowance must follow the gradient alone, and the study needs such a contrast and 4,000 draws per law.
- 2027-01-02: [Plan rev 2](plan.md) with the three majors, and [built](build-report.md) on the branch of PR 1427 at f11dba81. Static tests pass. [Runner brief](runner-brief-mar-linear.md) for the study.
