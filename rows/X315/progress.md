# X315 calibrated variance

## Current state

- State: Restored 18/18 smoke records and passed 22 driver tests. Phase 3 authorized on x315-pilot-b.
- Branches: `codex/x315-variance` @ f56f55498c6. Smoke `codex/x315-pilot-ckpt` @ 04da85b0d689. `codex/x315-impact` @ bad6035c4df.
- Open PRs: none for the library.
- Running jobs: x315-pilot-b phase 3 authorized at f56f55498c6. Forecast on hold.
- Scratch: x315-pilot-b and codex-x315-pilot-ckpt. Prior x315-block-a operator cleanup blocked.
- Open decisions: none for Eric. Investigate whether noisy block rates explain widening without losing the sparse protection of X151-F18.
- Next step: Check allocation, all 3,600 records and stops. Back up and push before any separate forecast authorization.

## Diagnostic and shared file log

- 2026-12-23: X315 and X237 (`claude/project-thread-2p7gdd` @ f2bc91d981e (#1303)) may share _support_rows.py, inference docs and method evidence tests. First ready lands first, subject to existing dependencies. X315 takes prior merges before its PR and preserves the other route and its evidence. No hold requested.
- 2026-12-23: X315 and X313 (`claude/project-thread-751ciw` @ 03b22e46480) may share _support_rows.py, tmle.py, sparse-arm tests, roadmap and inference docs. First ready lands first, subject to existing dependencies. X315 takes prior merges before its PR and preserves the other route and its evidence. No hold requested.
- 2026-12-23: X315 and X319 (`claude/project-thread-95tudv` @ 410c9018558) may share tmle.py, roadmap and inference docs. First ready lands first, subject to existing dependencies. X315 takes prior merges before its PR and preserves the other route and its evidence. No hold requested.
- 2026-12-23: X315 and X321 (`claude/project-thread-h6frex` @ 856bc1a3cd1) may share inference docs and evidence for omitted-variable bounds. First ready lands first, subject to existing dependencies. X315 takes prior merges before its PR and preserves the other route and its evidence. No hold requested.
- 2026-12-23: X315 and X314 (planning at b8da26d12e79) may share the F44 roadmap, variance calibration and inference docs. First ready lands first, subject to existing dependencies. X315 takes prior merges before its PR and preserves the other route and its evidence. No hold requested.
- 2026-12-23: Plan and diagnostic on `codex/x315-plan` @ 5a5f49ba042b. [Run inventory](run-inventory.md) on `codex/x315-run-inventory` @ 728540ea3d08. Review the fixed candidate, its sparse guard and the stated stop rules.
- 2026-12-24: X315 and X316 (planning from b8da26d12e79) may share _support_rows.py. First ready lands first. X316 takes earlier merges before its PR and checks calibration changes against its gates.
- 2026-12-24: X317 (`codex/x317-targets` @ b8da26d12e79) covers G42 targets. First ready lands first subject to existing dependencies. X317 takes earlier merges and checks shared support labels, inventory and tutorial output before PR.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X315 on tmle.py and inference docs. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-23: [Review](plan-review.md) on `codex/x315-review1` @ 70a628090e35 found pooling alone could promote sparse arms. `codex/x315-plan2` @ db692e183745 guards both directions and specifies fresh safety checks where pooling changes fits.
- 2026-12-23: X315 (`codex/x315-variance` @ 868a7ec526b) and X237 (`claude/project-thread-2p7gdd` @ f2bc91d981e) also share tests/tiers.py. First ready lands first subject to existing dependencies. X315 takes earlier merges and checks the combined tier list before PR. No hold requested.
- 2026-12-23: X315 (`codex/x315-variance` @ 868a7ec526b) and X313 (`claude/project-thread-751ciw` @ d8cb83cba73) also share tests/tiers.py. First ready lands first subject to existing dependencies. X315 takes earlier merges and checks the combined tier list before PR. No hold requested.
- 2026-12-23: X315 (`codex/x315-variance` @ 868a7ec526b) and X319 (`claude/project-thread-95tudv` @ 7afc3a49d78) also share tests/tiers.py. First ready lands first subject to existing dependencies. X315 takes earlier merges and checks the combined tier list before PR. No hold requested.
- 2026-12-23: X315 (`codex/x315-variance` @ 868a7ec526b) and X321 (`claude/project-thread-h6frex` @ 856bc1a3cd1) also share tests/tiers.py. First ready lands first subject to existing dependencies. X315 takes earlier merges and checks the combined tier list before PR. No hold requested.
- 2026-12-23: Implementation started after #2400. Diagnostic keys, partitions and bridges on `codex/x315-variance` @ 868a7ec526b. [Operator procedure](operator.md) on `codex/x315-diagnostic` @ b3fe98c8be5d. No launches.
- 2026-12-23: X315 (`codex/x315-variance` @ 0250ac1bfed) and X316 (`codex/x316-risks` @ 3ad68fdb34a) also share tests/tiers.py. First ready lands first, preserving both sets of entries and existing dependencies.
- 2026-12-24: [Implementation](diagnostic-review.md) and [design](diagnostic-design-review.md) cleared on `codex/x315-code-review` @ c8b00e137f0e for library `codex/x315-variance` @ 11729a2a8d05. Passed 28 deterministic checks and three tier checks. Waiting for a VM slot. No fits yet.
- 2026-12-24: X314 (`codex/x314-sparse` @ db64d09b1447) and X315 (`codex/x315-variance` @ 11729a2a8d0) also share tests/tiers.py. First ready lands first within existing dependencies. X314 takes prior merges and preserves each study entry.
- 2026-12-24: X237 #1303 landed first. Synced `codex/x315-variance` @ fb2d39d7d9ed. Combined tier check passed. [Implementation](diagnostic-sync-review.md) and [design](diagnostic-design-sync.md) repeats cleared on `codex/x315-sync` @ f4b81b84abcc. All three VM slots remain occupied.
- 2026-12-24: Launched x315-block-a through the shared launcher after slot check and preview, two hours at most ($0.26 estimated). [Brief](diagnostic-brief.md) at plans 4904d318f704. No production change.
- 2026-12-24: Ten smoke draws and independent verification passed at `codex/x315-variance-ckpt` @ 155f9806a2a8 in 19 seconds. Development forecast 1,132 CPU seconds. Rechecked X321 order and both mains. Released development on the same VM.
- 2026-12-24: [Statistical reading](diagnostic-reading-review.md) at `codex/x315-reading` @ 9ea87be51f6f. Both primary tests and 12 numerical screens passed. Three augmented ATE routes had zero jointly supported pairs. Final `codex/x315-variance-ckpt` @ 1e7e0346f0c8 holds 800 draws plus ten smoke draws. VM and disk deleted after 486.683 seconds, estimated $0.01758.
- 2026-12-24: X313, X319, X314 and X315 share _arm_leverage.py. First ready lands first. Take prior merges and check pooled weights and labels before PR.
- 2026-12-24: Shared the weight builders and pinned forced diagnostic settings on `codex/x315-variance` @ 4acf85dd4e6.

## Pilot and advisory implementation log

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
