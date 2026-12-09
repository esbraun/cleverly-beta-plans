# X164 progress

## Current state

- State: auditing and fixing. Findings review 1 done: X164-F3 (blocker), X164-F1 (major), X164-F2 (minor). F1 and F3 fixed in cleverly-tmle #1093 (two implementation reviews, CI pending). Eric chose a declared study for alarm A1. Pinned cleverly-tmle main `7f92b9e2`.
- Branches: plans `claude/project-thread-l5sit3`; code `claude/project-thread-l5sit3` (#1093).
- Open PRs: cleverly-tmle #1093 (F1, F3); this plans PR.
- Running jobs: scale runners A (R1, threads), B (R0, n), C (p, R2) per brief-scale.md, once the coordinator starts them; results on plans branches claude/x164-scale-A/B/C.
- Open decisions: none (A1: Eric chose the declared study).
- Next step: merge #1093 on green CI; write the A1 study declaration and get its design review; p08 for the review's coverage gaps; minors PR (F2 and any new minors); read the scale runners and write the X136/X137 evidence files.
- Scratch: /tmp/x164 (probe outputs; delete at row close).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: claimed by thread "Deliver audit row X164"; audit started at cleverly-tmle `7f92b9e2`.
- 2026-12-09: promises.md, probes p01 to p06, findings X164-F1 and X164-F2.
- 2026-12-09: p06 (SDR against LTMLE and truth), p07 (alarm A1 beside LTMLE), scale route and runner brief; coverage.md draft.
- 2026-12-09: findings review 1 (F3 added); fix PR cleverly-tmle #1093 for F1 and F3 after two implementation reviews; Eric chose a declared study for A1.
