# X315 calibrated variance

## Current state

- State: Development diagnostic passed at `codex/x315-variance` @ fb2d39d7d9ed. Implement the frozen guard. All 12 original reds remain open.
- Branches: Library `codex/x315-variance` @ fb2d39d7d9ed. Plans `codex/x315-variance-ckpt` @ 1e7e0346f0c8, `codex/x315-reading` @ 9ea87be51f6f. See [summary](diagnostic/development/summary.json).
- Open PRs: none for the library.
- Running jobs: None. GCP attempt x315-block-a finished, instance and disk absent. Checkpoint worktree removed.
- Scratch: x315-block-a operator copies match the pushed data. Local deletion was blocked. No running worker.
- Open decisions: none for Eric. Investigate whether noisy block rates explain widening without losing the sparse protection of X151-F18.
- Next step: Implement plan sections 3 and 4 against the reviewed pin. Require fresh implementation review before pilot or confirmation. No support or coverage upgrade from the diagnostic.
