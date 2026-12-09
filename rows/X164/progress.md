# X164 progress

## Current state

- State: auditing and fixing. Findings: X164-F3 (blocker), X164-F1 (major), X164-F6 (major, scale memory, owner X137), X164-F2 and F4 (minor). F1 and F3 in cleverly-tmle #1093; F2 and F4 in cleverly-tmle #1101 (F4's refusal narrowed to the roles the X163-F2 combined message does not cover, `723a573a`). X164-F5 is reserved for alarm A1.
- A1: first read on 2k, 8k, 32k routes to the conditional 128,000 rung (coverage.md C2). Runners A1-d and A1-e requested from the coordinator per `studies/brief-A1.md`.
- Scale: runners A, B, C done (#1502, #1506 for C); evidence in rows/X137 and rows/X136 audit-evidence-X164.md.
- Branches: plans `claude/project-thread-l5sit3`; code `claude/project-thread-l5sit3` (#1093), `claude/x164-minors` (#1101).
- Open PRs: cleverly-tmle #1093, #1101; plans #1506 (scale C), #1507 (A1 runner a), this plans PR (F6 and the evidence).
- Running jobs: A1-d, A1-e once started.
- Open decisions: none.
- Next step: merge #1093 and #1101 on green CI; merge #1506, #1507; read the 128k rung with `python rows/X164/studies/a1_read.py DIR --self-test`; F5 if still unclear; close the row.
- Scratch: /tmp/x164 (probe outputs, worktrees `minors`, `scaleB`; delete at row close).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: claimed by thread "Deliver audit row X164"; audit started at cleverly-tmle `7f92b9e2`.
- 2026-12-09: promises.md, probes p01 to p06, findings X164-F1 and X164-F2.
- 2026-12-09: p06 (SDR against LTMLE and truth), p07 (alarm A1 beside LTMLE), scale route and runner brief; coverage.md draft.
- 2026-12-09: findings review 1 (F3 added); fix PR cleverly-tmle #1093 for F1 and F3 after two implementation reviews; Eric chose a declared study for A1.
- 2026-12-09: plans #1494 merged. p08 probe closes review 1's coverage gaps (F4 minor: integer column names). A1 driver, gate reader, design test and plan; 200-draw pilot (G1 yes, G2 no on the pilot; controls flip; design test passes); treatment model shown correctly specified (clip never binds).
- 2026-12-09: A1 design reviews 2 and 3; Rev 5 (dense-control red diagnosed by a declared dense 8,000 rung, G2 suspect cells, G1-no condition); self-test (58 checks) and design test pass; runner brief written.
- 2026-12-09: A1 rungs 2k, 8k, 32k read (routed to 128k); F4 refusal narrowed after #1101's CI caught a pre-empted X163-F2 message; scale runners read: X164-F6 (SDR repeated-outcome memory, 17.4 GB at 1M x 100), rows/X136 and rows/X137 audit-evidence-X164.md.
