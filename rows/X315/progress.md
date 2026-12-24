# X315 calibrated variance

## Current state

- State: GCP x315-block-a launched for smoke at `codex/x315-variance` @ fb2d39d7d9ed. Development awaits smoke verification.
- Branches: Library `codex/x315-variance` @ fb2d39d7d9ed. Plans `main` @ 4904d318f704 contains both repeat reviews and the brief.
- Open PRs: none for the library.
- Running jobs: One GCP VM x315-block-a for the [diagnostic commands](diagnostic-brief.md), smoke first. Verified snapshots go to plans `codex/x315-variance-ckpt` under ckpt/x315/block-a/.
- Scratch: VM paths in the brief, operator x315-block-a and codex-x315-ckpt.
- Open decisions: none for Eric. Investigate whether noisy block rates explain widening without losing the sparse protection of X151-F18.
- Next step: Verify ten disjoint smoke draws and forecast remaining time and cost, then recheck both repos before development.
