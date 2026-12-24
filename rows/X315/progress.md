# X315 calibrated variance

## Current state

- State: Guard and plan rev 3 cleared repeat reviews. Preparing the safety pilot at `codex/x315-variance` @ b48e618c1af.
- Branches: Library `codex/x315-variance` @ b48e618c1af. Plans `codex/x315-guard-repeat` @ 9c0bfd22d66e. Checkpoint `codex/x315-variance-ckpt` @ 1e7e0346f0c8.
- Open PRs: none for the library.
- Running jobs: None. GCP attempt x315-block-a finished, instance and disk absent. Checkpoint worktree removed.
- Scratch: x315-block-a operator copies match the pushed data. Local deletion was blocked. No running worker.
- Open decisions: none for Eric. Investigate whether noisy block rates explain widening without losing the sparse protection of X151-F18.
- Next step: Implement the [pilot](safety-pilot.md) with deterministic design tests and checkpoints, then independent code and design reviews. Verify broader production tests on GCP.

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
