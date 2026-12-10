# X169 progress

## Current state

- State: implementation phase (thread "Implement X169 survival C-TMLE fixes"). Plans Rev 2
  merged (plans #1550).
- F2: blocked g2 Newton fit and witness tests on cleverly-tmle `claude/project-thread-67n30p`
  (`6497b537`, `4934a8ef`). p04 after-numbers (g2 full-set peak above start, before -> after):
  10k x 100 0.52 -> 0.05 GB, 30k x 100 1.57 -> 0.16 GB, R0 100k x 100 5.24 -> 0.37 GB (57 s).
  The SurvivalCTMLE memory guard is in progress (whole-fit calibration probes running).
- F2 move comparison: script `fixes/F2/probes/compare_moves.py` (Opus-medium design review
  applied: identity columns include clipped and n_steps, null, mutation and multi-block
  controls); runner brief `fixes/F2/brief-moves.md` sent to the coordinator. Smoke run
  (1 replicate per cell): identical moves, estimate gaps 1e-14, selftest PASS. Note: every
  study fit is a single g2 block (stack at most 4,000 rows), so the comparison covers the alias
  change and layout rounding; the multi-block sums are covered by unit tests and the
  `--block-rows 512` witness.
- Minors: cleverly-tmle PR #1133 (F3 inference row, F4 MethodConfigurationError in
  SurvivalCTMLE and point CTMLE), reviewed, CI running.
- F1 item 1 + docs: not started (branch planned `claude/x169-f1-count`).
- Branches: tmle `claude/project-thread-67n30p` (F2), `claude/x169-minors` (#1133); plans
  `claude/project-thread-67n30p`; runner results `claude/x169-f2-moves` (+ `-ckpt`).
- Running jobs: the comparison runner, once the coordinator starts it.
- Open decisions: none.
- Next step: finish the F2 guard; F1 item 1 + docs; implementation reviews; F2 PR after the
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
