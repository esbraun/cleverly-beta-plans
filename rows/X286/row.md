---
order: 269
priority: S1
title: [Limit missingness tilt validation to measured shifts](scope.md)
status: done, merged in cleverly-tmle PR 1285, which carries PR 1282
owner: Claude (X286 thread)
next: nothing. X321 follows.
---

## Log

- 2026-12-23: claimed for the plan phase.
- 2026-12-23: plan rev 1 reviewed (1 blocker, 4 majors); rev 2 answers them. X321 opened for the level fault of the sibling limits.
- 2026-12-23: plan rev 2 reviewed (0 blockers, 1 major); rev 3 answers it.
- 2026-12-23: the third plan review found no blocker or major; rev 4 fixes its minor. Handed to an implementation thread.
- 2026-12-23: claimed for the implementation phase.
- 2026-12-23: implementation reviewed (0 blockers, 0 majors), findings fixed, cleverly-tmle PR 1282 opened.
- 2026-12-23: the batch review found that a fit past the outcome-model width limit kept its tilt licenses; fixed in `bcfd4141`.
- 2026-12-23: merged into cleverly-tmle main in batch PR 1285 (`6a08da3d`).
