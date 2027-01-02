---
priority: S2
title: [Read the rows of a working-model coefficient the same way when a link is near rounding](scope.md)
status: build reviewed and clear, waits for X385; statistical
owner: local builds (build)
next: after PR 1392 merges, merge main into codex/x417, open the pull request and merge it once CI is green
---

## Log

- 2026-12-31: X417 opened, split from X385 after two readings of its basis rows. The fault is rare and was seen only in constructed designs.
- 2027-01-01: claimed for the plan.
- 2027-01-01: [The plan](plan-report.md) stopped and recommends closing ([decision](decision.md)): the fault is real in one constructed design, 200 ordinary fits had none, and no simple rule meets the five conditions of the scope.
- 2027-01-01: the [independent review](review.md) refutes the closing (1 major). Interaction columns stored in single precision switch the check off in an ordinary design. In 87 samples with a constant group 62 showed an interval and 31 of those covered. A cutoff of 1e-6 repairs it. Raised to S2.
- 2027-01-01: [The build stopped](build-report.md), no library change. At 1e-6 a coefficient standardized to a population share of 1 in 2 million no longer reads its rare group, and shows an interval that it withholds at 1e-9. The single-precision failure at 1e-9 is real too. One constant cannot serve both.
- 2027-01-02: [new rule](rule.md): parts are joined above 1e-6, rows are read above 1e-9 as today. A prototype serves both failures, and it can only withhold more than today.
- 2027-01-02: [Built](build-report-2.md) with two cutoffs and one rounding scale over all scored rows that a coefficient reads, because a smaller part can have a smaller tolerance and then shows an interval that is withheld today.
- 2027-01-02: [independent review of the build](review-build.md) at 5a454fbb: clear, 0 findings. The shared rounding scale is the better choice. The 60 registered cells need no run: their parts are the same up to a cutoff of 1e-3.
