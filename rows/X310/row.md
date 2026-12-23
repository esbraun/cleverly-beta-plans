---
order: 294
title: [Audit two-fold single-split coverage](scope.md)
status: study declared, design-reviewed clean and ready to run; fold-count support key reviewed and merged into the study branch; stage 1 read (controls hold), stage 2 briefed
owner: thread "Build two-fold coverage study (X310)"
next: Runners draw stage 2 from `rows/X310/runner-brief-2.md` (cloud, 228 CPU-h) and `rows/X310/runner-brief-3.md` (Google, 733 CPU-h, about USD 16); then the row thread reads it and briefs stage 3.
---

## Log

- 2026-12-21: X310 opened from X165-F10b D7.
- 2026-12-22: claimed by thread "Build two-fold coverage study (X310)" for the implementation phase.
- 2026-12-22: Eric: a new study is sized so that all its gated cells pass together with chance at least 90% when the method is right. X310 meets it at 0.93 to 0.98 ([declaration](declaration.md)).
- 2026-12-22: design review clean after a repeat and a confirmation ([review](design-review.md)); [runner brief 1](runner-brief-1.md) written.
- 2026-12-22: stage 1 stopped on a sample that the library refuses. The driver now counts it as a failed fit; reviewed twice, and restarted from the start at `feec0717` ([design review](design-review.md), "Driver failures").
- 2026-12-22: stage 1 read ([reading](readings/stage-1.md)). All 18 controls hold. Two folds are a K defect for `LTMLE`, `SequentialDR` and `LongitudinalIPSI` on correct nuisances; `TMLE` passes; `BlipProjection` is open.
- 2026-12-23: stage 2 runs. Google workers pinned to one CPU each after a thread slowdown in `blip:ad`; no number changes ([progress](progress.md)).
