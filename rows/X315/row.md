---
priority: S3
title: [Narrow the calibrated variance on well-supported fits](scope.md)
status: Waiting for shared capacity for archived qualification at `codex/x315-variance` @ 19982e5de59.
owner: Codex X315
next: Recheck both repos and preview x315-qualify-a. Integrate X326 before OVB evidence. No sampling.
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
- 2026-12-24: GCP focused suite passed in 389.92 seconds with 113 warnings and a clean checkout. Started smoke on `codex/x315-variance` @ c7f6f61e36b. P1 corrected at `codex/x315-impact` @ cafc0d32eab. No registration changes.
- 2026-12-24: Authorized pilot after 18 smoke checks and fresh ownership verification. [Schedule stop](pilot-stop.md) after 14s with zero pilot files. Smoke on `codex/x315-pilot-ckpt` @ 04da85b0d689 and `codex/x315-pilot-draws` @ 12db1b92c691. VM estimate USD 0.0310. Advisory fixes through 1148fde3fe4.
- 2026-12-24: [Amendment](seed-repair.md) on `codex/x315-seed-repair` @ 138f8bfdafff after schedule stop. Twenty fixed driver tests passed on 823ce50cbd3. [Third advisory review](impact-review3.md) requires additional failure accounting. Prior fixes through `codex/x315-impact` @ 1148fde3fe4.
- 2026-12-24: [Allocator review](seed-review.md) found missing child states and forecast restoration checks. Both fixed. Twenty-two tests passed and independent [repeats](seed-repeat.md) cleared the [continuation](pilot-requeue.md) on `codex/x315-pilot-requeue` @ 17db35095566. Advisory repairs through 01e82ac28be.
- 2026-12-24: [First](impact-design1.md) and [second](impact-design2.md) design reviews required failure and cost corrections. [Nested repeat](impact-repeat3.md) and [B1–B2](impact-design2-repeat.md) cleared. A1 and A3 repaired at e193409747d. [S6 forecast](projections.md) at `codex/x315-impact-design` @ 98f649a70c6d includes archive and summary.
- 2026-12-24: [A1–A3](impact-design1-repeat.md) passed and [mechanical repeat](impact-brief-repeat.md) cleared [advisory brief](impact-brief.md) against b10cc1be853. [Risk analysis](residual-analysis.md) passed [review](residual-review.md) for mechanisms only. [Docs inventory](documentation-scope.md) on `codex/x315-impact-repeat` @ ca7248c407bc. No new runs.
- 2026-12-24: Free slot verified with plans f34a4e2df718, library b10cc1be853. Launched x315-pilot-b after preview, up to USD 0.26. [Continuation brief](pilot-requeue.md) per #2483 restores checkpoint 04da85b0d689. No new smoke.
- 2026-12-24: Verified exact smoke01 bytes, two payload hashes, source tree, versions and recomputation at `codex/x315-variance` @ f56f55498c6. No new smoke. After fetching plans 35ee4ef41973 and library b10cc1be853, cleared the corrected pilot only.
- 2026-12-24: One collision repair on law 17 draw 165. Verified 7,290 keys and states and 3,618 fit integers. [Pilot summary](sizing/pilot/summary.json) has 3,600 records, no errors or stops. Original backup `codex/x315-pilot-ckpt` @ 497a294dbd3a and plans `codex/x315-pilot-results` @ 320a40177d7a. After rechecking plans 83c42c65c9d1 and library b10cc1be853, authorized forecast.
- 2026-12-24: x315-pilot-b finished. 1,803.815 seconds, estimate USD 0.06514. Clean exit and double verification. `codex/x315-pilot-ckpt` @ 83d6c18c0e22, `codex/x315-forecast` @ bd63147d1fcb. Plug-in ATT and ATC pass probabilities .0234 and .8855 are below .90. Start extension planning.
- 2026-12-24: [Forecast review](forecast-review.md) requires law 22 follow-up and diagnosis for law 21. Prospective sensitivity search with no reoptimization after extension, and a fixed independent precision design on `codex/x315-extension` @ 20cefb997548. Original triggers retained. No launch.
- 2026-12-24: [Plan reviews](extension-review.md) clear qualification work only. Fixed the input dispersion at 113b94f41406. [Extension rev 2](precision-extension.md) on `codex/x315-extension-review` @ c487551b746d adds prospective joint clearance before any new draws. No VM.
- 2026-12-24: [Plan repeat](extension-repeat.md) clears prospective calculations only. [Search review](qualification-review.md) minor fixed at 5b77cea20b5. X317 #1309 landed first. Plans `codex/x315-qualification` @ 887fbb0d8c00.
- 2026-12-24: [Archive and certificate reviews](archive-review.md) require direct probability fixtures. Group capacity checks fixed at 19c1d9c304f. [Design review](qualification-design.md) clears deterministic calculations only. Draft [qualification](qualification-brief.md) and [certificate](certificate-brief.md) procedures on `codex/x315-qualification-brief` @ 569954ef18a8. X325 #1308 first. No VM reserved.
- 2026-12-24: [Certificate repeat](certificate-repeat.md) clean after seven new synthetic tests. [Operator fixes](qualification-brief.md) at `codex/x315-qualification-release` @ 42712781d9f6. X313 and X314 occupy all slots. No reservation or launch.
- 2026-12-24: [Applicability](applicability.md) records X325 #1308 and two future X313 driver breaks at 6756d7db5675. [Storage notes](extension-storage.md) at `codex/x315-applicability` @ 823dfa1b1d05. Replay pin unchanged.
- 2026-12-24: Eric asked for an independent review of this row's plan now, and of its change before the cleverly-tmle PR merges, by a session from outside the row. Running pilots go on. Before a registered run starts, read `independent-plan-review.md` here. When the change is ready, set the status to "waiting for independent review" with the commit, and merge only once a clean one is in this folder.
- 2026-12-24: [Independent review of plan rev 3](independent-plan-review.md) found two blockers. The guarded rule loses cover where the raw propensity has the wrong level (EY1 smoothed cover .946 to .913 on a probe law), and the paired-loss gate penalises any narrowing. Hold all runs until the plan is revised.
- 2026-12-24: X326 #1310 (`claude/project-thread-r5yci1` @ e9bc7c70f880) before X315 (`codex/x315-variance` @ 19982e5de59) on tests/tiers.py, inference docs, recorded-before.md and OVB evidence. X315 takes the earlier merge and checks X26 end_interval and affected endpoints before its rerun.
