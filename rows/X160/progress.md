# X160 progress

## Current state

- State: audit done; X160-F2 fix implemented (plan rev 2, option A) on library branch
  `claude/x160-f2-keep-fits`, pushed, no PR yet. Draft body `/tmp/x160-f2-body.md`. Pin
  cleverly-tmle `6547af18`.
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
- Coverage: [coverage.md](coverage.md); pending only the R1 cells (C6 usability and memory with
  CatBoost).
- Branches: plans `claude/project-thread-beu2vb`; library `claude/x160-f2-keep-fits` (HEAD
  `c3ad9478`). Open PRs: none.
- Running jobs: none. R1 cells wait for a runner: [brief-scale-R1.md](brief-scale-R1.md).
- Scratch: `/tmp/audit-X160` (outputs, scale records), `/tmp/x160w` (library worktree at the pin),
  `/tmp/x160f2w` (F2 fix worktree), `/tmp/x160_bitid.py` (bit-identity script).
- Open decisions: none.
- Next step: run the F2 rerun cells (plan "Rerun cells that confirm the fix": R0-rank100,
  R0-rank20, both -nokeep, the -validate and -assess cells, R1-rank20, R1-rank100, p08 rerun),
  put the R0 figure in the "Large runs" guide section, then open the F2 PR.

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
