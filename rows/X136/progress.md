# X136 progress

## Current state

- State: Part A1 in cleverly-tmle PR #1022 (reviews done; CI queued repo-wide since 04:00 UTC).
  X150-F8 closed by Eric (12-06 8:41 PM PT) as a documented cost of a user-chosen `n_jobs`.
  Part A2 (Eric: the user sets fits at once and threads per fit) implemented per plan rev 5 on
  cleverly-tmle branch `claude/project-thread-8jhxx3-a2` (built on A1): setting and task
  handoff, `threads_per_fit` on every estimator and `Runtime`, refits, default-library forests,
  provenance, docs; `tests/unit/test_threads_per_fit.py` with 11 mutation controls that fail.
  Five notebooks (`with thread_limit(1):`) are being re-executed.
- Branches: cleverly-tmle `claude/project-thread-8jhxx3` (A1), `claude/project-thread-8jhxx3-a2`
  (A2); plans `claude/project-thread-8jhxx3`.
- Open PRs: cleverly-tmle #1022; plans #1408 (revs 1-5, CI queued).
- Running jobs: notebook re-execution (local to the session).
- Open decisions: meaning of `threads_per_fit=None` (Eric's card; working assumption "library
  sets nothing beyond joblib's per-worker share", which the branch implements).
- Next step: notebooks, docs-impact, A2 implementation review; merge #1022, then open the A2 PR
  on main; then plan Parts B and C.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; `n_jobs` measured with the X145 harness (plan section 1); plan rev 1.
- 2026-12-07: plan review 1 (amend then implement); A1 and A3 implemented; R1 n_jobs=4 measured back to back; plan rev 2.
- 2026-12-07: implementation reviews 1 (fix then ready) and 2 (ready); cleverly-tmle PR #1022 opened.
- 2026-12-07: Eric asked for user-set threads per fit; plan reviews 3 and 4; plan revs 4 and 5; A2 implemented on its branch.
