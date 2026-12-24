# X315 calibrated variance

## Current state

- State: Plan rev 2 passed [repeat review](plan-review2.md) with minor inventory fixes. Implement the development diagnostic only.
- Branches: Plans `main` @ c8af43684c55 and `codex/x315-review2` @ 617ad01fa059. Library `main` @ b8da26d12e79. No studies launched.
- Open PRs: none for the library.
- Running jobs: none. All studies and expensive checks require the shared launcher. The preliminary preview found three slots occupied. Check again before launch.
- Scratch: none
- Open decisions: none for Eric. Investigate whether noisy block rates explain widening without losing the sparse protection of X151-F18.
- Next step: Recheck ownership and shared files, implement the paired diagnostic and its design tests, then review the code and design before GCP smoke.
