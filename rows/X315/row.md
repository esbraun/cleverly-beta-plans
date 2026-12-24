---
priority: S3
title: [Narrow the calibrated variance on well-supported fits](scope.md)
status: Corrected pilot cleared for sizing on `codex/x315-variance` @ f56f55498c6. Three GCP slots occupied.
owner: Codex X315
next: Wait for a slot, recheck ownership and file order and restore the verified smoke. No fresh smoke. Complete advisory repeats and preflight design review.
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
- 2026-12-24: X321 #1307 integrated at c8bb81cde7f. Pilot streams, guard checks and sizing on `codex/x315-variance` @ af8ba195455. [Execution risks](execution-risk.md) at `codex/x315-pilot` @ f0073d6ce1ae quantify training loss and separation for review.
- 2026-12-24: Pushed fit adapters 16c82feacb8, sizing cdf68fefad9 and driver 8f58191b4ca on `codex/x315-variance`. Registered three test modules at a3fdd2967c6. Registry check passed. Quantitative review started.
- 2026-12-24: [Forecast review](pilot-forecast-review.md) found two sizing issues. Corrected both, 20 deterministic checks passed and [repeat](pilot-forecast-repeat.md) cleared them. Provisional [brief](pilot-brief.md) on `codex/x315-pilot-gates` @ b29e462a3f2c. X313 remains unmerged at library main b10cc1be853. No draws.
- 2026-12-24: [Design](pilot-design-review.md) and [projection scope](projections-repeat.md) reviews cleared. [Driver review](pilot-implementation-review.md) at `codex/x315-pilot-remediation` @ afe33d4c6376 requires fixes. Rebuild before projection at d44b52227c6. X325 #1308 goes first on tmle.py under prior agreement. Preparing rerun declarations on `codex/x315-registered-design` from 38ca17ab750c.
- 2026-12-24: [Driver repeat](pilot-implementation-repeat.md) on `codex/x315-pilot-repeat` @ 7243f137be4b confirmed projection and denominator fixes but retained a diagnostic finding. 14 deterministic checks passed. Draft rerun calculations on `codex/x315-registered-design` @ ed968678d5fb. GCP preview USD 0.26, three occupied slots.
- 2026-12-24: All 18 driver checks passed. Clean [driver](pilot-implementation-repeat2.md) and [design](pilot-design-repeat.md) repeats, [brief](pilot-brief.md) pinned on `codex/x315-pilot-readiness` @ 0a9ada6b2585. All slots occupied by X310 and X313. No VM reserved.
- 2026-12-24: [Advisory driver](impact-runtime.md) started. New X321 default-level registration is unaffected. [Multi-arm and case-control](rerun-multi-case.md), [two-phase](rerun-two-phase.md) and [OVB](rerun-ovb.md) planning worksheets on `codex/x315-impact-runtime` @ 68cf95cb4638. No registered run authorized.
- 2026-12-24: [Advisory mechanics](impact-operator.md) at `codex/x315-impact-readers` @ 3adf39aed74b. Library `codex/x315-impact` @ 370c58fc03a includes Wald, cross-fit and ordinary readers plus six test registrations. CSV checks are preliminary. Historical samples, full reader behavior and archive parity require GCP.
- 2026-12-24: Runner checked plans 3ba111679d7b, library b10cc1be853 and X325 order, verified free capacity, previewed and launched x315-pilot-a with USD 0.26 reserved. [Additional adapters](impact-operator.md) on `codex/x315-impact` @ 1dae44c60b8, mechanics on `codex/x315-pilot-launch` @ 1ef1602a9e00.
- 2026-12-24: [Full adapter inventory](impact-operator.md) at `codex/x315-pilot-smoke` @ 7515b14c7e4e. Began review of `codex/x315-impact` @ 33ff757d423, no advisory launch. GCP recovered a checkout transfer interruption on the same VM, verified pin and began tests.
- 2026-12-24: [Runtime and Wald](impact-review1.md) and [primary and property](impact-review2.md) reviews at `codex/x315-impact-remediation` @ 16177ac58544 found an invalid historical dimension and failure-handling gaps. Corrected W1–W3 at 063eb3e8430, eight fixed tests passed. X317 #1309 goes first on support rows per #2379. No changes to pilot pin.
- 2026-12-24: GCP focused suite passed in 389.92 seconds with 113 warnings and a clean checkout. Started smoke on `codex/x315-variance` @ c7f6f61e36b. P1 corrected at `codex/x315-impact` @ cafc0d32eab. No registration changes.
- 2026-12-24: Authorized pilot after 18 smoke checks and fresh ownership verification. [Schedule stop](pilot-stop.md) after 14s with zero pilot files. Smoke on `codex/x315-pilot-ckpt` @ 04da85b0d689 and `codex/x315-pilot-draws` @ 12db1b92c691. VM estimate USD 0.0310. Advisory fixes through 1148fde3fe4.
- 2026-12-24: [Amendment](seed-repair.md) on `codex/x315-seed-repair` @ 138f8bfdafff after schedule stop. Twenty fixed driver tests passed on 823ce50cbd3. [Third advisory review](impact-review3.md) requires additional failure accounting. Prior fixes through `codex/x315-impact` @ 1148fde3fe4.
- 2026-12-24: [Allocator review](seed-review.md) found missing child states and forecast restoration checks. Both fixed. Twenty-two tests passed and independent [repeats](seed-repeat.md) cleared the [continuation](pilot-requeue.md) on `codex/x315-pilot-requeue` @ 17db35095566. Advisory repairs through 01e82ac28be.
