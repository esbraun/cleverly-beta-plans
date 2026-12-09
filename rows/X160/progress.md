# X160 progress

## Current state

- State: audit phase done, pending findings review. Pin cleverly-tmle `6547af18`.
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
- Branches: plans `claude/project-thread-beu2vb`. Open PRs: none.
- Running jobs: none. R1 cells wait for a runner: [brief-scale-R1.md](brief-scale-R1.md).
- Scratch: `/tmp/audit-X160` (outputs, scale records), `/tmp/x160w` (library worktree at the pin).
- Open decisions: none.
- Next step: findings review (plan section 5), then fix rows for confirmed blockers and majors
  (X160-F2).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: promises.md (36 promises, R1-R20 and T1-T16).
- 2026-12-09: probes p01 to p22 run against `6547af18`; outputs in `probes/out/`.
- 2026-12-09: R0 scale cells (5) and pilots through the X145 harness; `records/table.md`.
- 2026-12-09: findings X160-F1 to F5 filed; F6 (plan cost) checked and dismissed, F2 edited to
  drop its F6 mention.
- 2026-12-09: coverage.md, R1 brief and specs, `table.py`, X136 evidence file. Audit phase done.
