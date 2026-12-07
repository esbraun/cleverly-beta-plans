# X143 progress

## Current state

- State: part 1 (X175-F2 blocker, X176-F2 major) done on cleverly-tmle branch
  `claude/project-thread-1qxgmk` @ 50e0494d. Plan rev 5 (4 plan reviews), implementation reviews 1
  and 2 remediated (loop ended). SH replay: "study moved: none". Acceptance (plan section 3) all
  pass: `evidence/part1/acceptance/README.md`.
- Branches: cleverly-tmle `claude/project-thread-1qxgmk`; plans `claude/x143-plan-rev2`.
- Open PRs: plans #1442.
- Running jobs: slow notebook checks and `nox -s docs` in the cloud session.
- Open decisions: none.
- Next step: open the cleverly-tmle part 1 PR, merge after green CI; then part 2.
- Part 2: X181-F4 (major) balance over time, 162 s and +3.4 GB at 100k; evidence
  `audit-evidence-X181.md` (plans #1426); closes when under 30 s and 1 GB. Build and measure on
  top of X177's cleverly-tmle #1046 (branch `claude/x177-f4`, per-arm GEMMs in the time bands,
  about 5x per draw; work-cap constants moved to `_balance_time_bands.py`), or after it merges.
  X177's draw-pricing template: plans `rows/X177/fixes/F4/measure/fit.py`.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; part 1 prototypes (separation row generation, dual quantile LP).
- 2026-12-07: implementation pushed; plan review 1 REVISE; rev 2 written; X181-F4 handed over.
