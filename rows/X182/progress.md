# X182 progress

## Current state

- State (2026-12-15 ~19:00Z, this thread cmsg_013CscbJrJhves7imeu355zq1eqc9xsgThGZRYT71btgv6,
  plans branch `claude/x182-plans-f13`):
  1. X182-F13: Eric chose STRICT 2026-12-15 (card). Implemented on cleverly-tmle
     `claude/x182-f13`, PR #1160 (CI running): `cluster_size` key option, `CLUSTER_LIMITS` for
     all 31 clustered rows recomputed by `tests/studies/evidence/cluster_limits.py`. Review 1
     (Opus): no blocker; M1 fixed (G05.cross_fitted kept at (1.0, 1.0): its band and dynamic
     contrast were measured only on equal clusters). Merge on green.
  2. X182-F18 (filed from C5; score assessment ignores cluster sizes): fix on
     `claude/x182-f18` (stacked on F13), tests pass; implementation review running. PR after
     #1160 merges.
  3. C5 X145 cross-check: read (coverage.md); only F18 found.
  4. F14 (minor): open; needs a design choice with evidence (cluster count at fixed imbalance).
  5. A3: 29 pending refusal-table rows (coverage.md).
- F8, F10, F12, F15-F17, X165-F6: done (see log).
- Running jobs: none for X182.
- Open decisions: none.
- Next step: merge #1160 on green; open and merge the F18 PR; F14; the 29 A3 rows; close the row.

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
- 2026-12-07: merged #1010 (F5), #1029 (F9), #1044 (X156-F8), #1060 (F7), #1072 (X150-F6), #1074
  (minors). F8 study planned, reviewed three times, declared at 0778311f; brief Ready.
- 2026-12-09: filed X182-F10 (from X164 q03: a `step_bound=` walk held short of its score reads
  `supported`); plan `fixes/F10/plan.md`; implementation on cleverly-tmle
  `claude/project-thread-8so6ov`; PR after #1093 (X164-F3) merges. Study moved: none.
- 2026-12-09: F10 implemented, plan-reviewed and implementation-reviewed (`fixes/F10/impl-review-1.md`,
  remediated at cleverly-tmle ccd9535a; also fixes a pre-existing shared-arm `SurvivalCTMLE`
  report crash). Docs-impact passes and `nox -s docs` builds. Next step: open the cleverly-tmle PR once
  #1093 merges, with body `fixes/F10/pr-body.md`.
- 2026-12-09: plan phase for items 1 to 4: filed X182-F13 and X182-F14; plans F13 Rev 3,
  X165-F6 Rev 3, cross-checks Rev 2, each Opus-reviewed to clean; equal-size card to Eric.
  Studies moved: none. Next phase: implementation.
- 2026-12-09: implementation phase: tmle #1106 (X165-F6 + F15) opened; p19 reference_df 21/21 pass; p16 refusal table 424/453 tied, reverse check pass, filed X182-F16 and X182-F17.
- 2026-12-09: strict-p03 kinds_of found already on main (#1074); tmle #1107 (F16 doc fix, F17 coded errors) opened.
- 2026-12-09 18:2x: F10 merged (cleverly-tmle #1105, 78e72bda), CI 33/33 green; opened ahead of #1093
  on the coordinator's call (no conflict). Fix-table entry removed. Done.
- 2026-12-09: tmle #1106 merged (c75c392e), #1107 merged (f9c41e18). F13/F14 wait on #1099 and Eric's card.
- 2026-12-11: X182-F8 checked for the 0.2.11 gate: #1099 on main (3b2c9c21), committed study passes every property row, T12 tests pass on main (`test_support_rows.py`, `test_clustered_in_sample_design.py`, 123 passed). F8 closed; nothing more to run.
- 2026-12-15: resumed after the usage pause. Eric chose strict cluster sizes for F13. F13
  implemented and reviewed (PR #1160). C5 cross-check read (X145 harness, no mismatches);
  filed X182-F18 and wrote its fix (`claude/x182-f18`).
