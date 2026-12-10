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
  selection in the guard". Constants fitted to 12 whole-fit peaks (`fixes/F2/cal`: p07
  tracemalloc at 2k/4k, p06 RSS at 8k/30k; `fit.py`): base 52.68, plan 5.47, kept 27.66,
  width 2.49, stack 4 (doubles of n T / per stacked row). Draw covers each traced peak before
  the 1.35 margin; margined 1.22-1.48 over the records; SELECTION_FACTOR 1.5. Pooled fit, two
  folds and the g2 block measured no extra peak, so no terms. Range n 2k-30k, T 20, w 7-20,
  arm-horizon pairs 1-4, folds 1-2. Shared-test edits: engine-options refusal row for the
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
  SurvivalCTMLE and point CTMLE), reviewed, CI running; merges when green.
- F1 item 1 + docs: cleverly-tmle PR #1134 (`claude/x169-f1-count`): `PlannedFits.search_work`
  counts pairs, solves (range) and Newton fits; summary table; cost paragraphs in the docstring,
  survival-fitting, collaborative-tmle, run-time-and-memory, methods-learners. Opus-medium
  implementation review: no blockers, 2 majors (R0 n, timing settings) fixed. CI running; no
  study needed. Base is main `f29d9f85`, not the F2 branch: expect a small conflict in
  `_Mechanisms` at the second merge.
- Branches: tmle `claude/project-thread-67n30p` (F2), `claude/x169-minors` (#1133),
  `claude/x169-f1-count` (#1134); plans
  `claude/project-thread-67n30p`; runner results `claude/x169-f2-moves` (+ `-ckpt`).
- Running jobs: the comparison runner, once the coordinator starts it.
- Open decisions: none.
- Next step: Opus-medium implementation review of the F2 branch; F2 PR after the
  comparison passes (or after a study regeneration if moves differ); F1 items 2-3 after F2 and
  X138 part A (tmle `claude/x138-cost`, PR #1098).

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
