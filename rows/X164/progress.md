# X164 progress

## Current state

- State: fixing. Findings: X164-F3 (blocker), F1, F5, F6 (major), F2, F4 (minor). F1 and F3 merged (cleverly-tmle #1093). F2 and F4 are in cleverly-tmle #1101. F6 (scale memory) went to X137. F5 (A1: the default cumulative bound under-covers at horizon 5) is fix 9p, owned by this row.
- A1: done. At 128k the deficit plateaus, which routes to F5 major. q05 isolates the default `g_bounds` (`probes/q05_a1_gbounds.py`, results in `probes/results/`). Findings review 3 kept major and listed the fix candidates (a) to (d); it recommends (b) a sample-size-rate default cumulative bound plus (d) an inference-status downgrade when a bound binds.
- Branches: plans `claude/x164-f5`; code `claude/x164-minors` (#1101).
- Open PRs: cleverly-tmle #1101; plans #1511, #1512 (A1 128k fits); this plans PR (F5).
- Running jobs: none.
- Open decisions: the F5 fix approach goes to Eric on a card after the fix plan's Opus review.
- Next step:
  - Write the F5 fix plan in `rows/X164/fixes/F5/plan.md`.
  - Run an Opus review.
  - Card to Eric.
  - Implement, add the witness, run the declared check study, then PR.
  - Merge #1101.
  - Close the row.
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
- 2026-12-09: A1 read at 128k (plateau, routes to F5 major). Diagnosis q05/q05b/q05c: the default cumulative bound causes it. Findings review 3 accepted with changes; X164-F5 filed; fix-table 9p.
