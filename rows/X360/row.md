---
priority: S3
title: [`RieszLTMLE` crashes on a policy regimen instead of refusing it](scope.md)
status: free
owner: none
next: build it from [the scope](scope.md), which holds the plan
---

## Log

- 2026-12-28: X360 opened from X355's plan and ranked S3. A known or modified policy ends in `KeyError: 1.0`, a learned regimen gets a fit that the study route refuses, and `msm=` returns an empty result. The fix is five refusals before any learner, with records that exist.
