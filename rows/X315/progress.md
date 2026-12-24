# X315 calibrated variance

## Current state

- State: Plan rev 1 ready for review after claim #2370 and ordering #2373. The current roadmap holds four multi-arm contrasts, two ATC bounds, three case-control cells and three augmented case-cohort cells. Confirm both complete-case and refusal accounting before interpreting the bounds.
- Branches: plans `main` @ 801776f56d24 and cleverly-tmle `main` @ b8da26d12e79 are the starting commits. Plan `codex/x315-plan` @ 5a5f49ba042b includes diagnostic 56d12b28a520. Inventory `codex/x315-run-inventory` @ 728540ea3d08. No implementation yet.
- Open PRs: none for the library.
- Running jobs: none. All studies and expensive checks require the shared launcher. The preliminary preview found three slots occupied. Check again before launch.
- Scratch: none
- Open decisions: none for Eric. Investigate whether noisy block rates explain widening without losing the sparse protection of X151-F18.
- Next step: review plan.md and diagnostic-design.md at the merged revision, then address findings. Check the shared files and ownership again before implementation.
