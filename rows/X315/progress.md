# X315 calibrated variance

## Current state

- State: Diagnostic reviewed and ready on `codex/x315-variance` @ 11729a2a8d05. Waiting for one of three shared GCP slots. No VM launched.
- Branches: Library `codex/x315-variance` @ 11729a2a8d05 from b8da26d12e79. Plans `codex/x315-code-review` @ c8b00e137f0e includes the runner brief and both reviews.
- Open PRs: none for the library.
- Running jobs: none. All studies and expensive checks require the shared launcher. The preliminary preview found three slots occupied. Check again before launch.
- Scratch: none
- Open decisions: none for Eric. Investigate whether noisy block rates explain widening without losing the sparse protection of X151-F18.
- Next step: Recheck both repositories and capacity, then run the [smoke brief](diagnostic-brief.md) with a separate runner. Confirm timings and ownership before development.
