# X157 progress

## Current state

- State: audit started 2026-12-07, pinned cleverly-tmle main `4e57880a`.
- Findings: X157-F1 (major, one-intervention `IncrementalEffect` returns no estimate; shared fix
  with X156's one-policy MTP effect half).
- Branches: plans `claude/project-thread-5qwg4g`.
- Open PRs: the claim PR.
- Running jobs: none.
- Open decisions: none.
- Scratch: `/tmp/audit-X157` (generated data and harness records; deleted at the end).
- Next step: promises.md (C1), then probes.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed; venv built at main 4e57880a; X157-F1 filed from the X145 observation
  (`probes/p01_single_incremental.py`).
