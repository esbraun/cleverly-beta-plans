# X149 progress

## Current state

- State: audit phase; promises.md, probes p01-p09, coverage.md and findings X149-F1 to F4
  written against cleverly-tmle main 7fec4e78. Findings review next.
- Branches: plans `claude/project-thread-dl8s29`.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Findings: F1 major (a band built by `simultaneous_bands()` on clustered estimates without
  `cluster=` is too narrow), F2 minor (band draw count and level unchecked), F3 minor docs
  (replicate pages omit the T59 outcome condition), F4 nits.
- Pending: C4 fuzzer output, C5 cross-check and C6 scale cells wait for X145.
- Next step: findings review (fresh Opus subagent), then the fix-table entry for F1 and its fix.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: venv at main 7fec4e78; probes p01 to p05 written and run (`probes/`).
- 2026-12-06: probes p06-p09, promises.md, coverage.md, findings X149-F1 to F4.
