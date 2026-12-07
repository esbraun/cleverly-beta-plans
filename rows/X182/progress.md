# X182 progress

## Current state

- State: three label fixes in flight on cleverly-tmle.
  - X182-F5 (g_bounds truncation, blocker): PR #1010 on `claude/project-thread-luuit9`, reviewed;
    CI rerunning after two test fixes (planned-fits parity counted the condition builder as a
    deferred refusal; the G65 held fixture fits at (0.01, 0.9), narrower than its study's
    (0.01, 1.0)) and a band fix (each condition stated once in a band's reason).
  - X182-F7 (nuisance_bound floor): branch `claude/x182-f7` (builds on F5), implementation
    reviewed (no blockers), targeted batches pass (6,750 and 3,674). PR after #1010 merges.
  - X150-F6 (unsolved score equation reads experimental), taken from X150 on 2026-12-06: plan rev 2
    in rows/X182/fixes/F6-X150/ after review 1; implementation on `claude/x182-f6` (builds on
    F7), 11 new tests pass, targeted batch running. Needs its implementation review, then PR
    after F7.
- Branches: plans `claude/project-thread-luuit9`; cleverly-tmle `claude/project-thread-luuit9`
  (#1010), `claude/x182-f7`, `claude/x182-f6`.
- Open PRs: cleverly-tmle #1010. No plans PR yet (open one with the row's plans commits when F5
  merges).
- Running jobs: none outside this thread.
- Open decisions: none.
- Inbox: X151-F12 (blocker: a two-phase or case-control fit with user weights keys as unweighted
  and reads supported) taken from X151 on 2026-12-07, after #1010 merges; finding and repro on
  plans branch claude/project-thread-04a0pn; change its fix-table owner to X182 when started.
  X182-F8 (in-sample clustered label not monotone at 40 clusters, from X151) filed
  2026-12-07; triage after the label fixes. The in-sample case-control item from X145 is the B2 in-sample adaptive shortfall (not a
  wrong label); add a record note in the minors batch. The dose-curve support classification
  record (X145, confirmed by X148 on 2026-12-06) is X182's with X158.
- Next step: merge #1010 when green; restart the branch from main for F7, PR, merge; then F6
  review, PR, merge; then the minors batch (F2 citations, F4, kinds_of / T_REFERENCE_SLUGS,
  p03 docstring, record note), the dose-curve record, the refusal-table cross-check against
  X145's output, and A7 with a longer generator.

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
