# X160 progress

## Current state

- State: fixing. F2 fix (option A) in cleverly-tmle #1114; minors F1, F3, F4, F5 on library
  branch `claude/x160-minors` (PR after #1114 merges). R1 cells done (2026-12-09, at the pin).
  Pin cleverly-tmle `6547af18`.
- Findings (plan `findings/` folder):
  - [X160-F1](../../external-review/library-audit-2026-12-06/findings/X160-F1.md) minor:
    candidate order moves the max-T adjusted p-values (up to 0.010).
  - [X160-F2](../../external-review/library-audit-2026-12-06/findings/X160-F2.md) blocker:
    default `keep_fits=True` memory grows with the square of the candidate count; out of memory
    at R0 with 100 candidates (6.57 GB at 20).
  - [X160-F3](../../external-review/library-audit-2026-12-06/findings/X160-F3.md) minor: a
    negative `multiplier_seed` fails after every fit.
  - [X160-F4](../../external-review/library-audit-2026-12-06/findings/X160-F4.md) minor: a bad
    candidate is reported as a covariate; a bare string is split per character.
  - [X160-F5](../../external-review/library-audit-2026-12-06/findings/X160-F5.md) nit: the guide
    shows `ate[2 vs 0]`, the engine prints `ate[2.0 vs 0.0]`.
  - F6 (plan cost of `rank_exposures_plan`) dismissed: below every section 4 line; recorded in
    [coverage.md](coverage.md) C6 and `rows/X136/audit-evidence-X160.md`.
- Coverage: [coverage.md](coverage.md); R1 cells done ([R1-table.md](probes/scale/records/R1-table.md)).
- Branches: library `claude/x160-f2-keep-fits` (#1114), `claude/x160-minors`.
- Running jobs: none.
- Open decisions: Eric's F2 card (A keep fits and rebuild on read, recommended; B
  `ranking.fit(candidate)`; C default `keep_fits=False`); work went ahead on A.
- Next step: merge #1114 (after #1089, #1103 and the scikit-learn cap #1120), open the minors PR,
  then the F2-confirmation reruns (R0-rank100, R0-rank20, both -nokeep, -validate, -assess,
  R1-rank20, R1-rank100; brief [fixes/F2/brief-rerun.md](fixes/F2/brief-rerun.md), PIN filled in at
  merge) on the merged fix; then remove fix row 1i and close.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: promises.md (36 promises, R1-R20 and T1-T16).
- 2026-12-09: probes p01 to p22 run against `6547af18`; outputs in `probes/out/`.
- 2026-12-09: R0 scale cells (5) and pilots through the X145 harness; `records/table.md`.
- 2026-12-09: findings X160-F1 to F5 filed; F6 (plan cost) checked and dismissed, F2 edited to
  drop its F6 mention.
- 2026-12-09: coverage.md, R1 brief and specs, `table.py`, X136 evidence file. Audit phase done.
- 2026-12-09: X160-F2 fix implemented on `claude/x160-f2-keep-fits` (commits b05c91d5 store and
  strip, ca02a12d candidate-major composers, 9fe79494 tests, 79811260 docs, c3ad9478 CI durations).
  Memory m=32/m=8 retained ratio 3.97 (controls 8.16 and 10.16); 116/116 digests bit-identical to
  the pin; retention module 54 passed, ranking modules 236 passed, assessment modules and the
  capability sweep 4033 passed, ranking notebook slow test passed, docs build `-W` clean,
  docs_impact PASS (one waiver for `assessment.md`). Rerun cells still owed.
- 2026-12-09: R1 cells (CatBoost, n=100k, p=100, at the pin; plans #1522): curve 164 s / 1.26 GB;
  rank20 `keep_fits=True` 3,628 s / 6.92 GB (21.7 designs above data); rank20 `keep_fits=False`
  3,363 s / 1.32 GB; rank100 `keep_fits=False` timed out at the 5 h budget (cold fit 16,750 s,
  2,000/2,000 fits, 1.71 GB). Kept fits cost about 5x the peak memory at 20 candidates, which
  confirms F2 with CatBoost; the reruns on #1114 measure the fix.
