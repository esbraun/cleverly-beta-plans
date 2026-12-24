# X315 calibrated variance

## Current state

- State: Planning after claim #2370. The current roadmap holds four multi-arm contrasts, two ATC bounds, three case-control cells and three augmented case-cohort cells. Confirm both complete-case and refusal accounting before interpreting the bounds.
- Branches: plans `main` @ 801776f56d24 and cleverly-tmle `main` @ b8da26d12e79 are the starting commits. No implementation yet.
- Open PRs: none for the library.
- Running jobs: none. All studies and expensive checks require the shared launcher. The preliminary preview found three slots occupied. Check again before launch.
- Scratch: none
- Open decisions: none for Eric. Investigate whether noisy block rates explain widening without losing the sparse protection of X151-F18.
- Next step: land the plan and diagnostic design, then independently review them. Check the shared files and ownership again before implementation.
