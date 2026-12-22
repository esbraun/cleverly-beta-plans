---
order: 294
title: [Audit two-fold single-split coverage](scope.md)
status: study declared, design-reviewed clean and ready to run; fold-count support key reviewed and merged into the study branch; no run started
owner: thread "Build two-fold coverage study (X310)"
next: Start the four runners of `rows/X310/runner-brief-1.md` (about 98 CPU-h, 8 hours); then the row thread reads stage 1 and briefs the adaptive cells.
---

## Log

- 2026-12-21: X310 opened from X165-F10b D7.
- 2026-12-22: claimed by thread "Build two-fold coverage study (X310)" for the implementation phase.
- 2026-12-22: Eric: a new study is sized so that all its gated cells pass together with chance at least 90% when the method is right. X310 meets it at 0.93 to 0.98 ([declaration](declaration.md)).
- 2026-12-22: design review clean after a repeat and a confirmation ([review](design-review.md)); [runner brief 1](runner-brief-1.md) written.
