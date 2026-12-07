# X182 progress

## Current state

- State (2026-12-07 10:15 UTC): label fixes in flight on cleverly-tmle.
  - X182-F5 (g_bounds truncation, blocker): #1010 on `claude/project-thread-luuit9`, reviewed;
    CI rerunning after a HEAVY entry for an unrelated study's memory check (1 MiB over). Merge
    when green. Do not reset that branch after the merge while X159's #1027 is based on it.
  - X151-F12 (two-phase user weights key as unweighted, blocker): merged #1023 (bcf54f01).
  - X156-F8 (shift-only rows license Scale/Piecewise/ModifiedPolicy, blocker): #1044 on
    `claude/x156-f8`, based on #1010's branch; plan rev 2 and implementation reviewed and
    remediated (fixes/F8-X156/). Retarget to main after #1010 merges, then merge when green.
  - X182-F9 (CDE reason names missing data): #1029 on `claude/x182-f9`; implementation review
    running.
  - X182-F7 (nuisance_bound floor): branch `claude/x182-f7` (builds on F5), reviewed. PR after
    #1010 merges.
  - X150-F6 (unsolved score equation reads experimental): `claude/x182-f6` (builds on F7),
    reviewed. PR after F7.
- Coordination: X158-F1 (`claude/x158-f1`) edits only the T16 block of `_support_rows.py` and
  SHORTFALLS; X159-F1 (#1027) edits EP paths only and is based on #1010. Whichever lands second
  takes main in.
- Probe p03 now counts only cells that measured coverage, and has an opt-in row-cell filter
  (`P03_OWN_CELLS=1`). It is still a study-level check: X158-F1 showed a row whose own cells
  never measured its interval passing on another design's cells. A row-level version needs
  p01's cell resolution; it is in the minors batch.
- Running jobs: none outside this thread.
- Open decisions: none.
- Next: merge #1010, #1023, #1029 when green; open F7, then F6; then X182-F8 triage, the
  dose-curve support record (with X158), the minors batch (F2 citations, F4,
  kinds_of/T_REFERENCE_SLUGS, row-level p03, in-sample B2 record note), refusal-table cross-check
  against X145, A7 horizons.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md; probes p01 (row cells vs artifacts), p02 (label surfaces), p03 (licensed
  kinds have passing cells: all pass), p04 (available_methods vs fit); findings F1 to F3.
- 2026-12-06: probes p05 to p13; coverage.md; findings F4 to F6; findings review started.
- 2026-12-06: findings review (Opus subagent): F5 raised to blocker with corrected theory and fix
  design; F1, F3, F6 folded into X147-F2, X148-F9, X150-F1; coverage gaps recorded.
- 2026-12-06: F5 plan rev 3 after review 2; implementation commit 4ae2fb01 on cleverly-tmle.
- 2026-12-06: F5 PR #1010 opened; F7 confirmed (p15), planned (rev 2), implemented and reviewed.
- 2026-12-06: X150-F6 taken from X150; plan rev 2 after review 1 (which also found the band
  doubling every condition sentence, fixed on #1010); implementation on `claude/x182-f6`.
- 2026-12-07: #1010 CI: two tests moved by F5 fixed (planned-fits parity, G65 held fixture).
- 2026-12-07: filed X182-F8 from X151's coverage pass. F5: the studied bound became the narrowest
  any cell of the row ran (C12.greedy's LC1 cell ran (0.025, 0.975)); T02.binary, D12 and
  C12.greedy gain entries.
