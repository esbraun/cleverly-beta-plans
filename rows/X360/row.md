---
priority: S3
title: [`RieszLTMLE` crashes on a policy regimen instead of refusing it](scope.md)
status: built, library branch `codex/x360`, reviewed: 0 blockers, 0 majors, 5 minors
owner: local builds
next: apply [the patch](evidence-review/fix.patch), then the pull request with [this text](pr-body.md)
---

## Log

- 2026-12-28: X360 opened from X355's plan and ranked S3. A known or modified policy ends in `KeyError: 1.0`, a learned regimen gets a fit that the study route refuses, and `msm=` returns an empty result. The fix is five refusals before any learner, with records that exist.
- 2026-12-28: built and [reviewed](independent-review.md). R-G3 is checked before R-G6, as on the study route: the reason for the other order in the scope was wrong.
