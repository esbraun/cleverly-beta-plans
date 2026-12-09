# X164 progress

## Current state

- State: auditing and fixing. Findings: X164-F3 (blocker), X164-F1 (major), X164-F2 (minor), X164-F4 (minor, p08). F1 and F3 fixed in cleverly-tmle #1093 (two implementation reviews; main merged in after the red-main fix #1088, CI running). A1 declared study: plan Rev 5 (`studies/A1-plan.md`), three design reviews (the third approved; its fixes folded in), self-test and design test pass; runner brief `studies/brief-A1.md` pinned to cleverly-tmle main `6547af18`.
- Branches: plans `claude/project-thread-l5sit3`; code `claude/project-thread-l5sit3` (#1093). A1 results: plans `claude/x164-a1-a/b/c`. Scale results: plans `claude/x164-scale-A/B/C`.
- Open PRs: cleverly-tmle #1093 (F1, F3); this plans PR (A1 Rev 5 + brief).
- Running jobs: scale runners A (Sonnet), B and C (Haiku pilot) per brief-scale.md; A1 runners a, b, c once the coordinator starts them.
- Open decisions: none.
- Next step: merge this plans PR; coordinator starts the A1 runners; read A1 with `python a1_read.py DIR --self-test` on the three result folders merged into one; merge #1093 on green CI; minors PR (F2, F4); read the scale runners and write rows/X136 and rows/X137 audit-evidence-X164.md plus the Haiku note.
- Scratch: /tmp/x164 (probe outputs; delete at row close).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: claimed by thread "Deliver audit row X164"; audit started at cleverly-tmle `7f92b9e2`.
- 2026-12-09: promises.md, probes p01 to p06, findings X164-F1 and X164-F2.
- 2026-12-09: p06 (SDR against LTMLE and truth), p07 (alarm A1 beside LTMLE), scale route and runner brief; coverage.md draft.
- 2026-12-09: findings review 1 (F3 added); fix PR cleverly-tmle #1093 for F1 and F3 after two implementation reviews; Eric chose a declared study for A1.
- 2026-12-09: plans #1494 merged. p08 probe closes review 1's coverage gaps (F4 minor: integer column names). A1 driver, gate reader, design test and plan; 200-draw pilot (G1 yes, G2 no on the pilot; controls flip; design test passes); treatment model shown correctly specified (clip never binds).
- 2026-12-09: A1 design reviews 2 and 3; Rev 5 (dense-control red diagnosed by a declared dense 8,000 rung, G2 suspect cells, G1-no condition); self-test (58 checks) and design test pass; runner brief written.
