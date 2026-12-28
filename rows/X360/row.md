---
priority: S3
title: [`RieszLTMLE` crashes on a policy regimen instead of refusing it](scope.md)
status: built, waits for its implementation review
owner: coordinator
next: review `codex/x360`, then open its pull request with [this text](pr-body.md)
---

## Log

- 2026-12-28: X360 opened from X355's plan and ranked S3. A known or modified policy ends in `KeyError: 1.0`, a learned regimen gets a fit that the study route refuses, and `msm=` returns an empty result. The fix is five refusals before any learner, with records that exist.
- 2026-12-28: built on `codex/x360`. The two open cases of the scope: a tilt with declared probabilities crashed and now reads R-X1; continuous and mixed nodes with a static regimen were refused already, with a clear message. A `FittedPolicy` ran its step before the refusal, so the shared preflight in `longitudinal/estimator.py` changed too. `fit_regimen_riesz` had the same gap and checks its plan now.
