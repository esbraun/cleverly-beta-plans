# X182 progress

## Current state

- State: audit phase, findings review running. Probes p01 to p13 run on cleverly-tmle 7fec4e78.
  Findings: X182-F1 (major: C-TMLE on rr/or/arm means raises a bare ValueError at defaults while
  available_methods lists it), F5 (major, possibly blocker: g_bounds stays out of the support key,
  so heavy truncation reads supported; input from X163), F2 (minor: 12 stale cell citations), F4
  (minor: method keyword refused as "tmle option"), F6 (minor: one-sided g_bounds raises a bare
  ValueError), F3 (nit: repr marker).
- Branches: plans `claude/project-thread-luuit9` (pushed).
- Open PRs: none yet; the plans PR opens after the findings review.
- Running jobs: none outside this thread.
- Open decisions: none.
- Next step: apply the findings review; open and merge the plans PR; send F1 and F5 to the
  coordinator for fix-table entries; read X145's support cross-check and composition fuzzer when
  they land, to close the two pending coverage items (full refusal table, automated cross-check).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md; probes p01 (row cells vs artifacts), p02 (label surfaces), p03 (licensed
  kinds have passing cells: all pass), p04 (available_methods vs fit); findings F1 to F3.
- 2026-12-06: probes p05 to p13; coverage.md; findings F4 to F6; findings review started.
