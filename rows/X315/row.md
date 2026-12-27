---
priority: S3
title: [Narrow the calibrated variance on well-supported fits](scope.md)
status: Eric accepted the twelve conservative misses on 2026-12-24. To close with no estimator change. No runs.
owner: Codex X315
next: Owner to close the row with the shipped estimator unchanged. First record the acceptance wherever cleverly-tmle still names this row as the owner of a red cell. The cells stay red and visible.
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
- 2026-12-24: [Guard](production-review2.md) and [plan](plan-review3.md) repeats at `codex/x315-guard-repeat` @ 9c0bfd22d66e cleared library `codex/x315-variance` @ b48e618c1af. Passed 31 focused checks before remediation and 20 deterministic checks after it. No pilot draws opened.
- 2026-12-24: Integrated X321 and cleared sizing reviews. [Pilot and advisory implementation log](progress.md#pilot-and-advisory-implementation-log) includes launch, X317 #1309 and X325 #1308 first under existing agreements.
- 2026-12-24: [Pilot execution and precision planning](progress.md#pilot-execution-and-precision-planning) through #2506. Corrected a schedule collision before pilot draws, verified 3,600 draws at f56f55498c6 and found two law 22 forecast shortfalls. Hold acceptance pending diagnosis.
- 2026-12-24: [Qualification history](progress.md#superseded-qualification-history) through #2516. No qualification launched.
- 2026-12-24: Eric asked for an independent review of this row's plan now, and of its change before the cleverly-tmle PR merges, by a session from outside the row. Running pilots go on. Before a registered run starts, read `independent-plan-review.md` here. When the change is ready, set the status to "waiting for independent review" with the commit, and merge only once a clean one is in this folder.
- 2026-12-24: [Independent review of plan rev 3](independent-plan-review.md) found two blockers. The guarded rule loses cover where the raw propensity has the wrong level (EY1 smoothed cover .946 to .913 on a probe law), and the paired-loss gate penalises any narrowing. Hold all runs until the plan is revised.
- 2026-12-24: X326 #1310 (`claude/project-thread-r5yci1` @ e9bc7c70f880) before X315 (`codex/x315-variance` @ 19982e5de59) on tests/tiers.py, inference docs, recorded-before.md and OVB evidence. X315 takes the earlier merge and checks X26 end_interval and affected endpoints before its rerun.
- 2026-12-24: The review of plan rev 3 puts the row on [hold](../../guide/process.md#holds), so the launcher refuses it.
- 2026-12-24: Acknowledged the hold on plans afc9f76e9014. No qualification VM launched. Replanning from `codex/x315-variance` @ 19982e5de59. X317 #1311 (75181ce8de0e) first on _support_rows.py. [X326 trace](applicability.md) at `codex/x315-qualify-launch` @ 44ee7d9c9fdd.
- 2026-12-24: [Plan rev 4](plan.md) on `codex/x315-rev4` @ dec0ec740595 answers [all six findings](independent-plan-review.md#owner-response-in-plan-rev-4). Requests fresh independent review. Qualification, certificate and extension retired. Hold retained.
- 2026-12-24: [Rev 4 repeat](plan4-repeat.md) on dec0ec740595 found conditional SD ratio .83247 under moderate bias and unequal residual variances. Keep external hold. Reopen plan before any implementation.
- 2026-12-24: [Rev 5](plan.md) on `codex/x315-rev5` @ 59903c6dd839 addresses the [moderate-bias example](plan4-repeat.md#owner-remediation-in-rev-5). Request independent review of rev 5 against both review files. No new evidence or launch.
- 2026-12-24: [Repeat](plan5-repeat.md) found no major or blocker at 59903c6dd839. [Rev 6](plan.md) on `codex/x315-rev6` @ 3b94eb54831e fixes the mutation and citation. Await outside review. No launch or clearance.
- 2026-12-24: [Repeat independent review](independent-plan-review-2.md) of rev 6: the safety findings are settled, one blocker remains. On fresh draws the rule narrows J=1 EY0 by .0024 of the .0254 needed and J=3 EY0 by .0019 of .0127, and the development screen would pass it. Hold kept with a new reason.
- 2026-12-24: Acknowledged [outside review 2](independent-plan-review-2.md) at e747cb5471c7. Earlier safety objections settled. Rev 6 sign gate misses clear yield failures, including J=1 and J=3. No launch or clearance.
- 2026-12-24: [Rev 7](plan.md) on `codex/x315-rev7` @ 1348b94ab4cd requires all twelve [owner hurdles](yield-screen.md) before sizing. Case-control first including [a class bound](yield-bound.md). Request outside review of feasibility work. Hold retained.
- 2026-12-24: [Internal repeat](yield-repeat.md) clean on 1348b94ab4cd for diagnostic development. No outside clearance or launch.
- 2026-12-24: [Third independent review](independent-plan-review-3.md) of rev 7: the twelve hurdles are right and settle the screen. The rule misses all three case-control hurdles (J=1 EY0 .0044 of .0254), and a correction that knows the true levels misses both EY0 hurdles under the same floor. Hold kept: Eric chooses between accepting the red cells, a smaller claim and a new safeguard. Feasibility runs are not needed.
- 2026-12-24: [Decision record](decision-needed.md) at `codex/x315-decision` @ f4db279dbbae answers review 3e56b54a2465. Feasibility work withdrawn. All three X315 VMs and disks absent. No acceptance inferred.
- 2026-12-24: **Eric's decision** (decision card): accept the twelve red cells and close the row. No code change. The cells stay red as a known limit: intervals slightly too wide, never too short, with coverage .957 to .973. This settles [the choice](decision-needed.md) and the blocker of [the third review](independent-plan-review-3.md), so the hold is lifted for closing. It does not clear a run or a method change.
- 2026-12-27: close-out resumed on library branch `codex/x315-close`: record the acceptance wherever the library still names this row as open work. No estimator, study or verdict changes.
