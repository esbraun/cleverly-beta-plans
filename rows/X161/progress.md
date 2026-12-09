# X161 progress

## Current state

- State: auditing (thread "Deliver audit row X161", claimed 2026-12-09).
- Branches: plans `claude/project-thread-rapiq2`.
- Open PRs: none.
- Running jobs: R1 CatBoost cells, two runners under [scale/brief-R1.md](scale/brief-R1.md) (branches `claude/x161-r1-runner-a`, `-b`). Scratch: /tmp/x161 (this thread; delete at the end).
- Open decisions: none.
- Pinned cleverly-tmle `7f92b9e2`. Probes p01-p09 in `probes/`; L0 cells in `scale/R0-table.md`.
- Next step: promises.md, findings, coverage.md; read the R1 tables when the runners report.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: claimed by thread "Deliver audit row X161".
- 2026-12-09: probes p01-p09 (labels, fold separation, degenerate rules, refusals, edges, invariances, point regimes, smoke, plan); L0 scale cells; R1 brief.
- 2026-12-09: R1 part A read (plug-in, in-sample, thread_limit=4, n_jobs=4): usable, F1 confirmed at R1; n_jobs=4 breaches with X150-F8 (recorded in both). cleverly-tmle F5 + F2-F4 fix on claude/project-thread-rapiq2 (f116afb8), implementation review next. Runner B (blip, EP) pending.
- 2026-12-09 05:xx: cleverly-tmle #1091 (F2-F5; implementation review remediated: refute's in-place refits unbind the rule) and #1094 (F1; review remediated: block memory order, chunk tests) open. Both wait on red main (#1088, its notebook tests fail on every PR); merge main in once #1088 merges, then admin-merge on green. TRACKER: X161 fixing; fix table 1g (F5), 9j (F1). Next: R1 part B (runner thread "Run X161 R1 scale part B"), X145 fuzzer read for C4, close-out.
