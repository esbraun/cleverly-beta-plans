# X142 progress

## Current state

- Part 1 (9v: X179-F4, X179-F7): plan `plan-part1.md` (rev 3.1, plans #1644), code PR
  cleverly-tmle #1184 (branch `claude/x142-part1`), measurements `part1-measurements/`.
  Results: point history at 100k x 100 from 1,232 to 443 MB above the fit and 8.6 to 5.7 s;
  3.8 KB/row (was 11.6); plan only 58 MB (was 1,226); LTMLE R0 history 387 to 256 s (0.66 x),
  plan stage 127 to 7 s; coverage test 1,540 to 664 MB. Misses: plan stage 7 s against 5 s (4.5 s
  is the history windows built twice, outside 9v), H-L memory target (the factor Q alone is about
  2 designs). Study moved: none (dose supplement replay exact).
- Decided (Eric, card 2026-12-16 14:58Z): the history check's stated, bounded cost is accepted;
  F7 closes with part 1. No part 1b.
- Branches: none open.
- Open PRs: none (cleverly-tmle #1184 merged 2026-12-16; fix-table 9v closed).
- Running jobs: none.
- Next step: plans for 9z (depends on X95), the
  density hazard table (X136/X156) and 9y.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-16: X136 handed over a point shift reading (binned density, 13.5 designs at 50k x 100, `n_jobs=1`): `audit-evidence-X136.md`.
- 2026-12-16: part 1 plan reviewed three rounds (READY rev 3.1, plans #1644); implemented, two
  implementation review rounds; measured (`part1-measurements/`); PR cleverly-tmle #1184.
- 2026-12-16: cleverly-tmle #1184 merged (part 1); fix-table 9v closed; Eric accepted the history
  check's stated cost (card).
