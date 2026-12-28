---
priority: S3
title: [Refuse a fold-targeted projection whose fold holds no row of a feature](scope.md)
status: plan rev 2, repeat review and implementation; branch `claude/project-thread-xxz89r`
owner: thread "Replace singular matrix error for rare features"
next: implementation ([plan.md](plan.md))
---

## Log

- 2026-12-25: X333 opened, found by the X319 reviews.
- 2026-12-27: triage at cleverly-tmle `0c2e4d0b`: real, S3. An unhelpful error, never a wrong number. Not statistical while the row only refuses ([scope.md](scope.md), Triage).
- 2026-12-27: claimed.
- 2026-12-28: the plan review found that `TMLE(msm=)` with a term carried only by rows of weight 0 reports arbitrary coefficients, a wrong number. The same check refuses it, so the row fixes both.
