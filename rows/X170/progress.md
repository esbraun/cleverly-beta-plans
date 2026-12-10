# X170 progress

## Current state

- State: implementation phase, thread "Fix X170 survival fit-time blocker". **Eric 12-10 22:30Z chose "Ship with F3 open" for 0.2.11** (card: amend threshold and state cost / hold 0.2.11 / ship open). F3 work is parked until after the release.
- Findings:
  - X170-F1, X170-F2 (minors): fixed in cleverly-tmle PR #1135 (branch claude/project-thread-3oplpk), with `utils/memory.check_max_memory_bytes` now raising `MethodConfigurationError`. Merges on green CI.
  - **X170-F3: BLOCKER, time, OPEN for 0.2.11 by Eric's choice.** Fix plan: [plan-f3.md](plan-f3.md) (Opus review 1 remediated). No exact linear-cost walk exists (section 2), so the plan pairs exact speedups with a cost statement before the fit and a dated threshold amendment.
    - S2 (gather the one-hot rows in `evaluate_rows`) is implemented and parked on cleverly-tmle branch claude/x170-f3 (f8782019, built on the minors branch). It is exact against the product and the continuous-survival modules pass (683). It is not yet measured at scale.
    - Still to do after the release: S1, S4, C1-C3 (the cost statement uses X171's planned_fits "walk" field), the amendment, and the re-measure (plan section 6).
  - X170-F4: major (provisional), memory. X171-F6 (branch claude/x171-f6) caps the default resident budget at 2 GiB in `_memory.default_budget`, which covers this engine. Verify at R0 in the re-measure, and correct the TR sentence on the budget (plan section 5).
- Branches: tmle claude/project-thread-3oplpk (PR #1135), tmle claude/x170-f3 (parked S2). Plans claude/x170-scale-route: delete after runner C's cells are registered.
- Running jobs: scale runner C (R0 + n ladder), reporting to the audit thread; results to plans claude/x170-scale-C.
- Open decisions: none.
- Next step:
  1. Merge PR #1135 on green CI.
  2. Register runner C's cells when they land, and settle F4's severity.
  3. After 0.2.11 ships: resume F3 from plan-f3.md on claude/x170-f3, rebased on X171-F6 once that merges.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: audit restarted at f29d9f85; probes law.py, p01, p02 committed.
- 2026-12-10: probes p03-p06, tutorial refit, promises.md, coverage.md; findings F1, F2, F3; scale pilots 10k/30k and the 1 GB budget cell; runner brief; plans PR.
- 2026-12-10: findings review remediated (F1, F2 corrected; F3 to blocker on the overhead line; F4 filed); p ladder, influence-curve cell, probes p07 (study API, global state) and p08 (preview refusals, dtypes); runners A/B skipped for the release; fix rows 9r, 9s.
- 2026-12-10: impl phase. Minors PR tmle #1135. F3 plan written and its Opus review remediated. Decision card; Eric chose to ship 0.2.11 with F3 open. S2 parked on tmle claude/x170-f3. F4 is covered by the X171-F6 2 GiB cap (pending verification).
