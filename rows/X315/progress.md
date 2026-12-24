# X315 calibrated variance

## Current state

- State: Reviewed diagnostic on `codex/x315-variance` @ fb2d39d7d9ed includes X237. Waiting for a shared GCP slot. No VM launched.
- Branches: Library `codex/x315-variance` @ fb2d39d7d9ed includes 92073d3da04. Plans `codex/x315-sync` @ f4b81b84abcc includes the updated brief and repeats.
- Open PRs: none for the library.
- Running jobs: none. All studies and expensive checks require the shared launcher. The preliminary preview found three slots occupied. Check again before launch.
- Scratch: none
- Open decisions: none for Eric. Investigate whether noisy block rates explain widening without losing the sparse protection of X151-F18.
- Next step: Recheck both repositories and capacity, then run the [smoke brief](diagnostic-brief.md) with a separate runner. Confirm timings and ownership before development.
