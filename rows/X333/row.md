---
priority: S3
title: [Fold-targeted projection when a fold holds no row of a feature](scope.md)
status: waiting for independent review: the challenge of plan rev 4, before any code; branch `claude/project-thread-xxz89r`
owner: thread "Replace singular matrix error for rare features"
next: independent challenge of [plan.md](plan.md), then a check of its findings
---

## Log

- 2026-12-25: X333 opened, found by the X319 reviews.
- 2026-12-27: triage at cleverly-tmle `0c2e4d0b`: real, S3. An unhelpful error, never a wrong number. Not statistical while the row only refuses ([scope.md](scope.md), Triage).
- 2026-12-27: claimed.
- 2026-12-28: the plan review found that `TMLE(msm=)` with a term carried only by rows of weight 0 reports arbitrary coefficients, a wrong number. The same check refuses it, so the row fixes both.
- 2026-12-28: direction changed from refusing to reporting the estimate without the singular fold's own values. The coordinator chose it on the thread's recommendation. Eric was asked, has not answered, and has not approved it; he can choose the refusal until the code merges. The row is now statistical (plan rev 3).
- 2026-12-28: the triage line "never a wrong number" is wrong. `TMLE(msm=)` with an arm-by-feature term depends on the coding of the feature under fold targeting when a fold holds it in one arm only, and at any targeting when only rows of weight 0 carry the feature.
- 2026-12-28: plan review of rev 3: 5 majors, all adopted in rev 4. The refusal of an unidentified update now also covers pooled and in-sample fits, which report coding-dependent numbers today. X351 opened for the one-step walk.
