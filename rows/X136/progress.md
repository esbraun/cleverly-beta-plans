# X136 progress

## Current state

- State: A1 (#1022) and A2 (#1057) merged. Part B1 (fingerprint and construction copies; plan
  section 11, plan review 5, implementation review 4 remediated) is cleverly-tmle PR #1086. A
  red-main fix found on the way (`RepeatFit.projection`, mypy and a runtime crash) is #1083.
- Branches: cleverly-tmle `claude/project-thread-8jhxx3-b1` (B1), `claude/main-mypy-repeat-estimates`
  (#1083); plans `claude/project-thread-8jhxx3`.
- Open PRs: cleverly-tmle #1083, #1086 (typecheck red until #1083 merges).
- Running jobs: none. Scratch: `/tmp/x136b` (probe.py, LTMLE R0 records).
- Open decisions: meaning of `threads_per_fit=None` (Eric's card; main implements "library sets
  nothing").
- Next step: merge #1083 then #1086 on green; then plan B2 (section 11.5 has the LTMLE `n_jobs`
  first reading; also memory preflight A4, mediation per-fold full predictions, exposure ranking
  kept data, `to_frame` per tuned-policy fit), then Part C (Eric's call).

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; `n_jobs` measured with the X145 harness (plan section 1); plan rev 1.
- 2026-12-07: plan review 1 (amend then implement); A1 and A3 implemented; R1 n_jobs=4 measured back to back; plan rev 2.
- 2026-12-07: implementation reviews 1 (fix then ready) and 2 (ready); cleverly-tmle PR #1022 opened.
- 2026-12-07: Eric asked for user-set threads per fit; plan reviews 3 and 4; plan revs 4 and 5; A2 implemented on its branch.
- 2026-12-07: #1022 merged; implementation review 3 of A2 remediated; A2 rebased on main and opened as #1057; X163-F9 taken into Part B.
- 2026-12-07: #1057 merged; Part B assessed; B1 plan rev 6, plan review 5, implementation review 4; #1083 (red main) and #1086 (B1) opened.
