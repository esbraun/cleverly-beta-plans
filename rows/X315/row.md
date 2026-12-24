---
priority: S3
title: [Narrow the calibrated variance on well-supported fits](scope.md)
status: Production review requires a fix for undefined pair ranks. Plan rev 3 and the safety pilot need repeat review. No pilot run.
owner: Codex X315
next: Fix the zero-pair rank and the three-arm test. Independently review both the plan changes and the implementation fixes before the pilot.
---

## Log

- 2026-12-22: opened from the first re-run studies. Refits with the calibration off confirm it as the cause.
- 2026-12-23: Codex X315 claimed the calibrated variance investigation and its verification.
- 2026-12-23: Claim #2370 merged at 801776f56d24. Confirmed the four families in docs/roadmap.md:653. Plan the block-size probe and fresh sparse checks before changing inference.
- 2026-12-23: First ready lands first with X237, X313, X314, X316, X317, X319, X321 and X325 subject to existing dependencies. [File order and pins](progress.md#diagnostic-and-shared-file-log).
- 2026-12-23: First plan #2382 reviewed. Rev 2 #2396 added a fit-wide veto on support changes.
- 2026-12-23: Plan #2396 at c8af43684c55 passed [repeat review](plan-review2.md) on `codex/x315-review2` @ 617ad01fa059. Applied both inventory corrections. No production change before diagnostic evidence.
- 2026-12-24: Independent reviews cleared development. X237 #1303 landed first, then both repeat reviews cleared the combined tree.
- 2026-12-24: Launched smoke and then development on x315-block-a. Both passed. [Reading](diagnostic-reading-review.md) and cost in #2444. No coverage claim.
- 2026-12-24: Started production on `codex/x315-variance` @ 4acf85dd4e6. Shared _arm_leverage.py order in #2445.
- 2026-12-24: [Implementation review](production-review.md) at `codex/x315-production` @ 7acaf6633620 found an undefined pair rank at library 80ce1184148. Plan rev 3 at 85011e75ec91 clarifies the fallback and [pilot sizing](safety-pilot.md) in response to feasibility review.
