# X137 progress

## Current state

- State: part 1 (X168-F5, survival fit memory). Plan `plan-survival-memory.md` rev 3: reviews 1
  and 2 (amend then implement) remediated; review 2 granted the audit README amendment of the
  pooled 1M line (8 GB plus M_train per process). Code A to C, witnesses and memory tests on the
  branch, bit-identical on the X168 route; mypy and ruff clean.
- Branches: cleverly-tmle `claude/project-thread-4ejr6p` @ 3b9fc051; plans
  `claude/project-thread-4ejr6p` (plans PR #1409).
- Open PRs: plans #1409. None in cleverly-tmle yet.
- Running jobs (scratch, this session only): shadow run of the 40 survival test modules with the
  branch-counting plugin (`/tmp/x137/shadow`); after-R0 harness cells (`/tmp/x137/after-r0`).
- Open decisions: none.
- Residuals recorded for F5's disposition: (a) the p = 20 rung (part 2), (b) pooled 1M
  cross-fitted, judged against the amended line, (c) single-fold whole prediction stack (part 2).
- Guard: X168-F6 adds the pooled term on cleverly-tmle `claude/project-thread-xf4rn5`
  (`pooled_phases()` holds the stack count); this part sets the count after its change and
  refits with X168's `rows/X168/fixes/F6/cal/` scripts.
- Next step: p = 20 attribution on both models (`peak3.py`), shadow counts, before/after ladders
  in alternation, then the implementation review, E on F6's branch, docs and the PR.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: part 1 claimed (X168-F5). Baseline R0 on b8768726: iterated mean 11.1 designs (0.90 GB above data), hazard one step 14.2 (1.14 GB). Prototype A-C bit-identical; plan rev 1 written.
- 2026-12-07: plan reviews 1 and 2 remediated (rev 3); code @ 3b9fc051; baseline R0 pooled: iterated mean 7.11 GB (88.0 designs), hazard 9.82 GB (121.5).
