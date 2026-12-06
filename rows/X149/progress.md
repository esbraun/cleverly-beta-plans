# X149 progress

## Current state

- State: audit phase, C2 probes under way against cleverly-tmle main 7fec4e78 (pinned).
- Branches: plans `claude/project-thread-dl8s29`.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Probes so far: p01 helpers by hand (30/30), p02 fit intervals by hand (39/39), p03 bands
  (21/22: a clustered band built by `simultaneous_bands()` without `cluster=` is too narrow,
  candidate F1), p04 bootstrap (11/11; label note), p05 replicate weights (13/13).
- Next step: p06 cluster jackknife, p07 edge cases and refusals, then promises.md, findings,
  coverage.md.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: venv at main 7fec4e78; probes p01 to p05 written and run (`probes/`).
