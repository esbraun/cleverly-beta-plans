---
priority: S3
title: [The learner diagnostics stop on a policy visit followed by a dose visit](scope.md)
status: free
owner: none
next: write the plan from [the scope](scope.md)
---

## Log

- 2026-12-28: X368 opened from X362's independent review and ranked S3. `result.diagnostics.learners()` stops with a bare `ValueError` on an `LTMLE` or `SDR` fit with a modified policy at a categorical visit and a `Shift` at the dose visit after it. No number is wrong.
