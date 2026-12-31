---
priority: S3
title: [A working model refuses a covariate in extreme units as collinear](scope.md)
status: build cleared, waits for its pull request; statistical
owner: cleverly-tmle branch claude/project-thread-kc8im6
next: merge cleverly-tmle PR 1389 once every CI job is green
---

## Log

- 2026-12-30: X388 opened from the checks of X381 (`findings.md` in its folder, plans commit `4603ade1`). S3: the fit stops with a wrong reason, and no wrong number is shown.
- 2026-12-30: claimed for the plan.
- 2026-12-30: [stopped before a plan](evidence.md). The fault is real for kelvin, year of birth and calendar year. A better rank check with a weighted QR solve recovers these fits, but refits that were dropped before now count, so a bootstrap interval can move.
- 2026-12-30: [decided](decision.md), open to the owner: such an interval may move, and nothing else.
- 2026-12-30: [Rev 1](plan.md) waits for its independent review, after the [second attempt](second.md). The decision covers reports with rescued refits.
- 2026-12-31: [independent review](independent-plan-review.md) of rev 1: 1 blocker, 1 major, 4 minors. The bootstrap decision is upheld. No study can be affected, checked on the full data. The placebo check of a rescued fit reports a false exact null, and a repair without a flag does as well.
- 2026-12-30: [Rev 2](plan.md) answers all six findings. [Checks](independent-plan-review-check.md) support local refinement and the saved-fit fixes. Ready for implementation.
- 2026-12-31: [repeat](independent-plan-review-repeat.md) of the independent review: rev 2 is cleared, 2 minors for the build.
- 2026-12-31: the reviewer cleared rev 2, with two minors that the build takes in: room for rounding in T1 at 45000.13, and a relative tolerance in `working_model_means`. Claimed for the build.
- 2026-12-31: [built](build-report.md) as codex/x388 at 335d7804. No test fails only on the change, 30 of 30 mutations are caught, 930 records equal the base. Open: five of the 40 JK1 refits of the plan's example are refined, so its interval moves by 6.9e-12.
- 2026-12-31: [independent review of the build](independent-review.md): 0 blockers, 1 major, 2 minors, all repaired. The library code is unchanged. Hold cleared. The added tests had a [second reading](tests-reading.md); its two findings are in e94342bc.
