# X136 progress

## Current state

- State: Part A1 merged (cleverly-tmle #1022, merge 5c33b94a). Part A2 (user-set threads per
  fit) in cleverly-tmle PR #1057, implementation review 3 remediated; CI running.
- Branches: cleverly-tmle `claude/project-thread-8jhxx3-a2` (A2); plans `claude/project-thread-8jhxx3`.
- Open PRs: cleverly-tmle #1057.
- Running jobs: none.
- Open decisions: meaning of `threads_per_fit=None` (Eric's card; #1057 implements the
  recommended "library sets nothing beyond joblib's per-worker share").
- Next step: merge #1057 when green; then plan Part B (memory preflight, copies on every fit, and
  X163-F9: LTMLE at 100k x 100, CatBoost, n_jobs=4 holds 21.8 designs; its outer-fold fan-out
  closes over the whole LongitudinalData) and Part C (saved size, Eric's call).

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; `n_jobs` measured with the X145 harness (plan section 1); plan rev 1.
- 2026-12-07: plan review 1 (amend then implement); A1 and A3 implemented; R1 n_jobs=4 measured back to back; plan rev 2.
- 2026-12-07: implementation reviews 1 (fix then ready) and 2 (ready); cleverly-tmle PR #1022 opened.
- 2026-12-07: Eric asked for user-set threads per fit; plan reviews 3 and 4; plan revs 4 and 5; A2 implemented on its branch.
- 2026-12-07: #1022 merged; implementation review 3 of A2 remediated; A2 rebased on main and opened as #1057; X163-F9 taken into Part B.
