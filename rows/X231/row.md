---
order: 214
priority: S1
title: [Qualify SNMM intervals near the information floor](scope.md)
status: S1 EFA-048 fix, study passed 80 of 80 gates, cleverly-tmle #1277 open
owner: thread "Prepare sparse-data SNMM interval study [X231]"
next: Merge #1277 when CI is green, then close the row.
---

## Log

- 2026-12-19: Added independently verified sparse SNMM evidence with correctly specified nuisance means to X231. No change in priority or row count.
- 2026-12-22: Claimed; planning at cleverly-tmle main 4940e26b.
- 2026-12-22: Finding reproduced on main. Cause: the variance ignores leverage, so it is low by about (K-1)/K with K rare rows. Plan rev 1 corrects the influence curve and names the thin cell.
- 2026-12-22: Review 1 (2 blockers, 5 majors) adopted in plan rev 2: clustered variance, weighted limits, study size.
- 2026-12-22: Review 2 (0 blockers, 3 majors) adopted in plan rev 3.
- 2026-12-22: Review 3 (1 major, a test witness) adopted in plan rev 4. Plan phase done; handoff in progress.md.
- 2026-12-22: Implementation phase done on cleverly-tmle `claude/project-thread-6hjp2d`; two reviews resolved. Next is the second excluded pilot (pilot2/brief.md), then the study declaration.
- 2026-12-22: Study `snmm-near-floor` declared at cleverly-tmle `2ab5edb8`; design reviews 1 and 2 resolved. Next is the declared run (study/brief.md).
- 2026-12-23: `snmm-near-floor` passed 80 of 80 gates in its one run. Corrected coverage 0.947 to 0.950 on the rare targets, 0.932 to 0.935 without the correction. Registration reviewed (0 blockers, 6 should-fix, all fixed); cleverly-tmle #1277 opened. The ungated clustered cells cover 0.89, now X318.
- 2026-12-23: Merged in the batch cleverly-tmle #1285 (`6a08da3d`), which holds #1277. Main CI is green on it. Two changes came with the batch: a cluster of weight 0 no longer counts in `_centring_factor`, to match X187, and `snmm_near_floor_properties.py` declares `DIFFERENTIAL_COST_FACTOR = 12`, because its property differential ran 1,689 s in one group against the 1,500 s limit. The clustered reference stays open as X318.
