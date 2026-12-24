---
priority: S3
title: [Narrow the calibrated variance on well-supported fits](scope.md)
status: waiting for independent review of plan rev 7 at 1348b94ab4cd700b91e9fb4f5b55e18411b81f39
hold: no run until Eric decides what to do with the cells that stay red, because rev 7's rule fails its own first screen and its exposure floor is the reason, see [the third review](independent-plan-review-3.md)
owner: Codex X315
next: Outside reviewer to decide the hold on rev 7. Prepare feasibility design only. No dispatch.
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
- 2026-12-24: [Plan repeat](extension-repeat.md) clears prospective calculations only. [Search review](qualification-review.md) minor fixed at 5b77cea20b5. X317 #1309 landed first. Plans `codex/x315-qualification` @ 887fbb0d8c00.
- 2026-12-24: [Archive and certificate reviews](archive-review.md) require direct probability fixtures. Group capacity checks fixed at 19c1d9c304f. [Design review](qualification-design.md) clears deterministic calculations only. Draft [qualification](qualification-brief.md) and [certificate](certificate-brief.md) procedures on `codex/x315-qualification-brief` @ 569954ef18a8. X325 #1308 first. No VM reserved.
- 2026-12-24: [Certificate repeat](certificate-repeat.md) clean after seven new synthetic tests. [Operator fixes](qualification-brief.md) at `codex/x315-qualification-release` @ 42712781d9f6. X313 and X314 occupy all slots. No reservation or launch.
- 2026-12-24: [Applicability](applicability.md) records X325 #1308 and two future X313 driver breaks at 6756d7db5675. [Storage notes](extension-storage.md) at `codex/x315-applicability` @ 823dfa1b1d05. Replay pin unchanged.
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
