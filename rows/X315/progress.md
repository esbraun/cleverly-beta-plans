# X315 calibrated variance

## Current state

- State: Implementing the paired development diagnostic on `codex/x315-variance` @ 0250ac1bfed. No default changes.
- Branches: Plans `codex/x315-diagnostic` @ b3fe98c8be5d, library `codex/x315-variance` @ 0250ac1bfed from b8da26d12e79.
- Open PRs: none for the library.
- Running jobs: none. All studies and expensive checks require the shared launcher. The preliminary preview found three slots occupied. Check again before launch.
- Scratch: none
- Open decisions: none for Eric. Investigate whether noisy block rates explain widening without losing the sparse protection of X151-F18.
- Next step: Finish the law adapters, guard and driver. Review the implementation and quantitative declaration independently before any GCP smoke.
