# X164 progress

## Current state

- State: fixing, last step. F1-F4 merged (cleverly-tmle #1093, #1101). F6 went to X137. F5 (fix 9u; 9p went to X169-F1 on main) is implemented on cleverly-tmle `claude/x164-f5` (Eric chose C: rate default `g_bounds="auto"` plus the withheld status `truncated_cumulative_plugin`).
- F5 study `cumulative-bound-rate` ran at tmle 634a64bb (checkpoint branch `claude/x164-f5-ckpt` 4953080e): 0 red gates (90 pass, 364 trend, 302 reading), 128 of 128 properties pass, T2 selectivity not refuted on both estimands (never5 shown coverage 0.958, CP 0.910 to 0.984; ate5 0.930, CP 0.854 to 0.974). Registered on `claude/x164-f5`, with the parametric g-formula regeneration (`claude/x164-f5-pgf` 923010e8, only the withheld shared-g LTMLE rows moved; merged into `claude/x164-f5`).
- Branches: plans `claude/x164-f5` (#1513); code `claude/x164-f5`.
- Running jobs: none.
- Open decisions: none.
- Next step: open and merge the cleverly-tmle F5 PR, then close the row (TRACKER, fix-table 9u removed, coverage.md, memory).
- Scratch: /tmp/x164 (probe outputs, worktrees `minors`, `scaleB`); delete at row close.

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
- 2026-12-09: A1 read at 128k (plateau, routes to F5 major). Diagnosis q05/q05b/q05c: the default cumulative bound causes it. Findings review 3 accepted with changes; X164-F5 filed; fix-table 9p (renumbered 9u 12-11).
- 2026-12-11: F5 study passed and registered; pgf regeneration committed and merged into the F5 branch; plans #1513 brought up to main (fix 9p renumbered 9u).
