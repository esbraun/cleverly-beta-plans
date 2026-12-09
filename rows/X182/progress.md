# X182 progress

## Current state

- State (2026-12-07 19:10 UTC): every label fix is merged on cleverly-tmle: X182-F5 (#1010),
  X151-F12 (#1023), X182-F9 (#1029), X156-F8 (#1044), X182-F7 (#1060), X150-F6 (#1072) and the
  minors batch (#1074: F2 citations, F4, kinds_of/T_REFERENCE_SLUGS/T_REFERENCE_CELLS,
  disposition tests, scope-and-refusals memory row). Study moved: none for all.
- X182-F8 (no in-sample clustered row at 40+ clusters): study `clustered-in-sample-tmle`
  declared on cleverly-tmle `claude/x182-f8-study` at 0778311f; plan rev 3 passed design
  reviews 1-3 (`fixes/F8-study/`); brief Ready; Sonnet medium cloud runner requested from the
  coordinator (about 20 min wall). Checkpoints go to `claude/x182-f8-study-ckpt`.
- Running jobs: the F8 runner once started (reports to this thread).
- Open decisions: none.
- Next: read the F8 run; register row T12 in a cleverly-tmle PR on `claude/x182-f8-study`
  (limits per plan.md Registration: one line per law at 40 and 60 clusters, lowest coverage and
  SE ratio with the weakest cell, plus any 100-cluster cell under 0.94). Then the refusal-table
  cross-check against X145's output (dose-response fits write no record by design,
  `DOSE_RESPONSE_MEASURED`: exempt them), and A7 horizons. Row-level p03 still needs p01's cell
  resolution.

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
  #1093 merges, using the PR body that names the branch.
