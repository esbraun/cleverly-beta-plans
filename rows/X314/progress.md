# X314 progress

## Current state

Study phase. The run-only agent launched x314-pilot-a, one Spot VM with eight workers, at 2026-12-24 13:37:58 UTC. Two hours reserved at up to USD 0.26. Recheck the actual VM and receipts before any recovery. No library PR or open decision for Eric.

- [Mechanical brief](pilot-brief.md) at plans b3648179b6e4bd2c5955a9e7d633cd975571a298 and library `codex/x314-sparse` @ b8036ff0f3dcae1eda6dcb397bad479e3e80191f. Setup, design tests, then start smoke and pilot in order with pilot.sh and verify each off-VM backup. Only 20 smoke and 4,000 pilot draws approved. Data-only plans checkpoint branch codex/x314-pilot-ckpt.
- Scratch: VM ~/ops and ~/x314, operator codex-x314-transfer and codex-x314-ckpt beside plans. See brief for recovery and cleanup. Verify deletion and disk absence.
- Separate `codex/x314-harness` @ 42e467df5ab includes X321 and [reviewed adapters](adapter-review-2.md). Registration disabled. [Draft PR body](pr-body.md) and [standing evidence](evidence-audit.md) are provisional.
- Next step. Read the smoke and pilot results and size the registered study. Complete the declaration, register, independently review and execute. Final evidence, statistical claims, docs, checks, CI and archive still open.
