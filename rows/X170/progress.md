# X170 progress

## Current state

- State: plan-phase audit done at cleverly-tmle main f29d9f85 (0.2.10), thread "Deliver audit row X170". Coverage: [coverage.md](coverage.md); promises: [promises.md](promises.md). The findings were checked by an Opus medium findings review and corrected.
- Findings:
  - X170-F1: minor crash, degenerate inputs (no events, empty `baseline`, folds below 2, missing time column, a one-level drawn treatment raising `CapabilityError`).
  - X170-F2: minor refusal, unvalidated settings and a silent fold cut.
  - **X170-F3: BLOCKER, time.** The default walk is about quadratic in n, so R0 is projected at about 4.2 h on one core, nearly all library overhead. No cost is stated before the fit. Fix row 9r.
  - X170-F4: major (provisional), memory. The default budget fills about 0.65 x free RAM (9.4 GB at 30k) with blocks that buy no time at 10k. Fix row 9s; runner C's R0 peak decides major against blocker.
  - String covariates: X163-F1 residual (line added there).
  - `utils/memory.check_max_memory_bytes` raises `DataError` for 0: shared helper, flagged to the coordinator (F2).
- Branches: plans claude/project-thread-2zn8yw. Plans claude/x170-scale-route holds route commit 2a78792f3, which the runners read; delete it after runner C's cells are registered.
- Running jobs: scale runner C (R0 and n ladder, [brief-scale.md](brief-scale.md)), started 12-10 21:03Z. It reports to this row's thread and pushes to plans claude/x170-scale-C. Runners A (R1) and B (threads) were skipped for 0.2.11 to save usage; run them with the F3 fix's re-measure.
- Open decisions: none.
- Next step:
  1. When runner C reports, register its cells. Confirm F3 on the measured R0 overhead, and settle F4 (blocker if the R0 peak passes 12 GB).
  2. Implementation phase (Opus medium): minors batch PR F1+F2, then the F3 fix plan (cheaper final pass and off-grid diagnostic, or a factored walk; otherwise the cost stated before the fit) with F4 riding on it. The fix plan goes to Opus review first.
- Scratch: /tmp/audit-X170 (cloud session disk; deleted at phase end).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: audit restarted at f29d9f85; probes law.py, p01, p02 committed.
- 2026-12-10: probes p03-p06, tutorial refit, promises.md, coverage.md; findings F1, F2, F3; scale pilots 10k/30k and the 1 GB budget cell; runner brief; plans PR.
- 2026-12-10: findings review remediated (F1, F2 corrected; F3 to blocker on the overhead line; F4 filed); p ladder, influence-curve cell, probes p07 (study API, global state) and p08 (preview refusals, dtypes); runners A/B skipped for the release; fix rows 9r, 9s.
