# X169 progress

## Current state

- State: implementation phase (thread "Implement X169 survival C-TMLE fixes"). Plans Rev 2
  merged (plans #1550).
- F2: blocked g2 Newton fit and witness tests on cleverly-tmle `claude/project-thread-67n30p`
  (`6497b537`, `4934a8ef`). p04 after-numbers (g2 full-set peak above start, before -> after):
  10k x 100 0.52 -> 0.05 GB, 30k x 100 1.57 -> 0.16 GB, R0 100k x 100 5.24 -> 0.37 GB (57 s).
  SurvivalCTMLE memory guard DONE on the same branch (`f5f796cd`, `6ff907a2`, `45b1a30d`):
  own `_memory_check` -> `_memory_guard.check_selection`, LongitudinalMemoryError (plan said
  MemoryLimitError: note in PR), preview note, technical-reference subsection "The collaborative
  selection in the guard". Opus-medium implementation review (1 blocker, 2 majors, 4 minors) all
  remediated (`e12eb146`, `eabfd120`, `b847ce41`): constants refit over 25 whole-fit peaks
  (11 tracemalloc, 14 RSS; T 5-40, every horizon up to 40 kept arm-horizons, selection_folds=10
  and penalty=False measured no extra peak): base 11.3, plan 34.64, kept 17.94, width 3.59,
  stack 4 (fixed count of fitted censoring rows). Margined ratios traced 1.35-1.54, RSS
  1.10-1.90; SELECTION_FACTOR 1.9. Range n 2k-30k, T 5-40, w 7-20, kept 1-40, folds 1-2. The
  calibration now lives in cleverly-tmle `tests/diagnostics/x169_f2_memory/` (the copies in
  `fixes/F2/cal` are superseded). Tiny-block whole fit equals dense. Docs build and docs_impact
  pass (4 waivers drafted). Shared-test edits: engine-options refusal row for the
  SurvivalCTMLE budget removed; retention rebuild test compares the streamed fit to the
  one-piece reference at atol 1e-11 (worst 4.4e-16) and the cached rebuild to the bit.
- F2 move comparison: script `fixes/F2/probes/compare_moves.py` (Opus-medium design review
  applied: identity columns include clipped and n_steps, null, mutation and multi-block
  controls); runner brief `fixes/F2/brief-moves.md` sent to the coordinator. Smoke run
  (1 replicate per cell): identical moves, estimate gaps 1e-14, selftest PASS. Note: every
  study fit is a single g2 block (stack at most 4,000 rows), so the comparison covers the alias
  change and layout rounding; the multi-block sums are covered by unit tests and the
  `--block-rows 512` witness.
- Minors: cleverly-tmle PR #1133 (F3 inference row, F4 MethodConfigurationError in
  SurvivalCTMLE and point CTMLE) MERGED 12-11 (a814f328).
- F1 item 1 + docs: cleverly-tmle PR #1134 (`claude/x169-f1-count`): `PlannedFits.search_work`
  counts pairs, solves (range) and Newton fits; summary table; cost paragraphs in the docstring,
  survival-fitting, collaborative-tmle, run-time-and-memory, methods-learners. Opus-medium
  implementation review: no blockers, 2 majors (R0 n, timing settings) fixed. MERGED 12-11
  (a1d96b03). Main merged into the F2 branch 12-11 (7d1beb65; docs conflict only, 593 targeted
  tests pass, docs build clean).
- Branches: tmle `claude/project-thread-67n30p` (F2), `claude/x169-minors` (#1133),
  `claude/x169-f1-count` (#1134); plans
  `claude/project-thread-67n30p`; runner results `claude/x169-f2-moves` (+ `-ckpt`).
- Running jobs: the comparison runner. The first runner thread (12-10) never ran (settings-load
  error); a new runner was requested from the coordinator 12-11 on the same brief (OLD 4b50873d,
  NEW 4934a8ef: later F2 commits change only the guard and docs, so moves are unaffected).
- F2 MERGED 12-12 18:28Z: cleverly-tmle #1150 (squash `eaae9225`), regenerated
  survival-ctmle study included, all gates pass, CI green.
- Running jobs: none.
- Open decisions: none.
- Next step: F1 items 2-3 (price the selection, cost warning) built on X138 part A's branch
  (tmle `claude/x138-cost`, PR #1098) once it lands; see the x138 API notes in the F1 plan.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: thread "Deliver audit row X169" took the row. Audit run: promises.md, probes p01-p04
  and an R0 harness cell, coverage.md, findings X169-F1, F2, F3; X140 evidence in
  `rows/X140/audit-evidence-X169.md`.
- 2026-12-10: findings review 1 (Opus medium): F1, F2 major confirmed, F3 minor, F4 minor added,
  coverage corrections applied. Remediation plans F1, F2 written. R0 cell record summarised.
- 2026-12-10: plan review 1 (Opus medium): both plans revise, 1 blocker, 10 majors; Rev 2 applies all.
  F2 now never builds the stack. Plans PR opened.
- 2026-12-10: implementation phase started. F2 blocked fit + witnesses pushed; minors PR #1133;
  move-comparison script reviewed and smoke-tested; runner brief written.
- 2026-12-10: F1 item 1 + docs implemented, reviewed (Opus medium), PR #1134 opened.
- 12-10: F2 guard constants fitted (12 records), docs subsection written, calibration files in `fixes/F2/cal`; targeted tests pass.
- 12-10: F2 implementation review remediated; guard refit over 25 records (factor 1.9); calibration moved into cleverly-tmle tests/diagnostics; #1133 re-running one CI shard (timing-budget noise, 1577 s vs ~750 s on main).
- 2026-12-11: #1133 and #1134 merged; main merged into F2; comparison runner re-requested.

## 12-12: comparison done, regeneration next
- Comparison runner finished (plans #1595 merged): 188 of 30,400 records change selection identity, 0 errors; null control rounding only; block witness 5 flips. Opus-medium design review: rounding-driven near-tie flips (single-block regime is ulp-identical, max coef gap 1.3e-15), no defect, no design change. GO after brief fixes (applied).
- Per plan rule the study regenerates: brief `rows/X169/fixes/F2/brief-regen.md` (tmle branch claude/x169-f2-regen at 7d1beb65; ckpt branch claude/x169-f2-regen-ckpt). Runner requested from coordinator.
- Next: merge claude/x169-f2-regen into F2 branch, refresh method-evidence page (`python -m tests.studies.evidence.document`), targeted tests + docs_impact, open F2 PR. PR body: regenerated artifacts reflect everything since 659c05bf; only the 188-record move is attributed to F2.
- Optional follow-up (not F2, after 0.2.11): greedy selection tie tolerance with fixed tie order (~2.2% of records flip under ulp noise).
- 12-12 14:56Z: regen exit 0, all gates pass (tmle 08ffff43, 7h36m on 4 cores). Fast-forwarded into F2 branch, evidence page refreshed (5683494e). F2 PR tmle #1150 opened, in CI; merge when green, then F1 items 2-3 after X138 part A (#1098).
- 12-12 18:28Z: CI fixes on #1150 (planted-collinearity draw kept away from the alias tolerance; interval-audit screen row; prose paragraph split); CI green; #1150 merged (`eaae9225`). TRACKER row 9q dropped.
