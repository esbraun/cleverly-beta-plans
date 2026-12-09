# X161 progress

## Current state

- State: fixing. Audit done at tmle 7f92b9e2 (promises, probes, coverage, findings, R0, R1 parts A and B, fuzzer C4). Plans #1484, #1485 merged.
- Open PRs: cleverly-tmle #1091 (F2-F5), #1094 (F1). Both reviewed; both wait on red main (#1088). Merge main in after #1088 merges, admin-merge on green.
- Running jobs: none. Scratch: /tmp/x161 (this thread; delete at close-out).
- Open decisions: none.
- Next step: merge #1091 and #1094; close-out plans PR (row closed, fix entries 1g and 9j closed).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: claimed by thread "Deliver audit row X161".
- 2026-12-09: probes p01-p09 (labels, fold separation, degenerate rules, refusals, edges, invariances, point regimes, smoke, plan); L0 scale cells; R1 brief.
- 2026-12-09: R1 part A read (plug-in, in-sample, thread_limit=4, n_jobs=4): usable, F1 confirmed at R1; n_jobs=4 breaches with X150-F8 (recorded in both). cleverly-tmle F5 + F2-F4 fix on claude/project-thread-rapiq2 (f116afb8), implementation review next. Runner B (blip, EP) pending.
- 2026-12-09 05:xx: cleverly-tmle #1091 (F2-F5; implementation review remediated: refute's in-place refits unbind the rule) and #1094 (F1; review remediated: block memory order, chunk tests) open. Both wait on red main (#1088, its notebook tests fail on every PR); merge main in once #1088 merges, then admin-merge on green. TRACKER: X161 fixing; fix table 1g (F5), 9j (F1). Next: R1 part B (runner thread "Run X161 R1 scale part B"), X145 fuzzer read for C4, close-out.
- 2026-12-09 06:3x: R1 part B read (runner branch `claude/x161-r1-runner-b`, 5359afe): blip 812 s, EP rule 3138 s, both usable, no memory finding; tables copied to `scale/`.
