# X315 calibrated variance

## Current state

- State: Smoke passed. Development cleared on x315-block-a, `codex/x315-variance` @ fb2d39d7d9ed.
- Branches: Library `codex/x315-variance` @ fb2d39d7d9ed. Plans `codex/x315-variance-ckpt` @ 155f9806a2a8 contains smoke and its summaries.
- Open PRs: none for the library.
- Running jobs: One GCP VM x315-block-a, [development](diagnostic-brief.md). Smoke verified at `codex/x315-variance-ckpt` @ 155f9806a2a8 under ckpt/x315/block-a/smoke.
- Scratch: VM paths in the brief, operator x315-block-a and codex-x315-ckpt.
- Open decisions: none for Eric. Investigate whether noisy block rates explain widening without losing the sparse protection of X151-F18.
- Next step: Verify the 800 independent checkpoints, read both mechanism tests and all 12 guarded screens, and confirm VM cleanup.
