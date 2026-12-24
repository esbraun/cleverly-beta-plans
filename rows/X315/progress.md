# X315 calibrated variance

## Current state

- State: Implementing the reviewed guard on `codex/x315-variance` @ 4acf85dd4e6. All 12 original reds remain open.
- Branches: Library `codex/x315-variance` @ 4acf85dd4e6. Plans `codex/x315-variance-ckpt` @ 1e7e0346f0c8. See [summary](diagnostic/development/summary.json).
- Open PRs: none for the library.
- Running jobs: None. GCP attempt x315-block-a finished, instance and disk absent. Checkpoint worktree removed.
- Scratch: x315-block-a operator copies match the pushed data. Local deletion was blocked. No running worker.
- Open decisions: none for Eric. Investigate whether noisy block rates explain widening without losing the sparse protection of X151-F18.
- Next step: Finish the production rule and deterministic witnesses and review before safety work. Keep X313 count and label changes in sync.
