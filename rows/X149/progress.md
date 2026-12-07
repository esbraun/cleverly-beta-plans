# X149 progress

## Current state

- State: done. Fixes merged. F1 in cleverly-tmle #1005; F2, F3, F4, X163-F3 and X159-F2 (the band
  critical value floored at the pointwise z, handed over by X159) in #1017. C6 scale passed
  (`scale.md`).
- Branches: none open in cleverly-tmle; plans `claude/project-thread-dl8s29`.
- Running jobs: none. Scratch: `/tmp/audit-X149`, worktree `/tmp/claude-0/tmle-main`.
- Open decisions: none. The `repeats=2` + `simultaneous=True` late refusal (X145 fuzz) was
  left to X150 as an engine-settings check.
- Next step: none; C4 and C5 read (pass). Row closes when this plans PR merges.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: venv at main 7fec4e78; probes p01 to p05 written and run (`probes/`).
- 2026-12-06: probes p06-p09, promises.md, coverage.md, findings X149-F1 to F4.
- 2026-12-06: findings review 1 (Opus, fresh): F1-F4 confirmed; gaps closed (promises 46-51, probes p10-p12); X149-F1 added to the fix table.
- 2026-12-06: F1 fix PR cleverly-tmle #1005; C6 scale cells on the X145 harness (scale.md).
- 2026-12-07: #1005 (F1) merged; minors PR #1017 (F2-F4, X163-F3, X159-F2) reviewed and merged.
- 2026-12-07: C4 fuzzer and C5 cross-check read on main 90ae450c (pass); probe p13.
