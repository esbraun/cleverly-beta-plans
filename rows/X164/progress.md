# X164 progress

## Current state

- State: auditing and fixing. Findings: X164-F3 (blocker), X164-F1 (major), X164-F2 (minor), X164-F4 (minor, p08). F1 and F3 fixed in cleverly-tmle #1093 (two implementation reviews, CI pending). A1 declared study: plan Rev 2 with pilot in `studies/A1-plan.md`, design review next. Pinned cleverly-tmle main `7f92b9e2`.
- Branches: plans `claude/project-thread-l5sit3`; code `claude/project-thread-l5sit3` (#1093).
- Open PRs: cleverly-tmle #1093 (F1, F3); this plans PR. Plans #1494 merged.
- Running jobs: scale runners A (R1, threads), B (R0, n), C (p, R2) per brief-scale.md, once the coordinator starts them; results on plans branches claude/x164-scale-A/B/C.
- Open decisions: none (A1: Eric chose the declared study).
- Next step: Opus design review of A1 (`studies/A1-plan.md`, driver, reader, design test), fix findings, write the runner brief; merge #1093 on green CI; minors PR (F2, F4); read the scale runners and write the X136/X137 evidence files.
- Scratch: /tmp/x164 (probe outputs; delete at row close).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: claimed by thread "Deliver audit row X164"; audit started at cleverly-tmle `7f92b9e2`.
- 2026-12-09: promises.md, probes p01 to p06, findings X164-F1 and X164-F2.
- 2026-12-09: p06 (SDR against LTMLE and truth), p07 (alarm A1 beside LTMLE), scale route and runner brief; coverage.md draft.
- 2026-12-09: findings review 1 (F3 added); fix PR cleverly-tmle #1093 for F1 and F3 after two implementation reviews; Eric chose a declared study for A1.
- 2026-12-09: plans #1494 merged. p08 probe closes review 1's coverage gaps (F4 minor: integer column names). A1 driver, gate reader, design test and plan; 200-draw pilot (G1 yes, G2 no on the pilot; controls flip; design test passes); treatment model shown correctly specified (clip never binds).
