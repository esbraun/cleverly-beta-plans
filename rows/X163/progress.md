# X163 progress

## Current state

- State: audit in progress (C1 to C5 and C7 probed at cleverly-tmle `7fec4e78`; C6 waits on X145's harness).
- Branches: plans `claude/project-thread-tv7w2e`.
- Open PRs: the plans PR for this step.
- Running jobs: none kept (tutorial slow-tier run is in the session only).
- Open decisions: none.
- Findings (review 1 done): X163-F1 (major, string covariates crash), F4 (major, positivity violation silent under supported), F2 and F5 (minor), F3 (nit, root cause in X149's inference/results.py).
- Next step: fix plans for F4 then F1 in rows/X163/fixes/F<n>/; tutorial slow-tier run; scale cells with the X145 harness and the X137 evidence file.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md, probes p01 to p13, coverage.md and findings X163-F1 to F3 written.
- 2026-12-06: findings review 1 (findings-review-1.md): F1-F3 confirmed (F1 amended, F3 moved to shared inference), F4 and F5 added; fix-table entries X163-F4, X163-F1.
