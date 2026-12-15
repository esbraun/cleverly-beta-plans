# X136 progress

## Current state

- State: A1 #1022, A2 #1057, B1 #1086 and red-main fix #1083 merged. B2a (mediation design
  buffer, fix-table 9l; plan section 12.1 amended per plan review 6) is on cleverly-tmle branch
  `claude/project-thread-8jhxx3-b2` (1728c40e); targeted tests pass (1214 mediation tests).
  Opus implementation review 5 running (`impl-review-5.md`).
- 9e and 9m (`n_jobs` memory of LTMLE and SDR): Eric (card, 2026-12-15) accepted the per-worker
  cost as documented, as for X150-F8. Measured: `n_jobs=4` holds about 4 times the serial fit's
  working set (LTMLE 1.8, SDR 6.2 designs per fit) plus about 170 MB per worker; the data is
  memmapped, so no library copy is left. The guide paragraph is in the B2a branch
  (`docs/user-guide/run-time-and-memory.md`). Close 9e, 9l, 9m in TRACKER when B2a merges.
- Running jobs: acceptance cells on the B2a branch (`/tmp/x136c/acc/run.sh`, log
  `/tmp/x136c/acc/run.log`): natural multi R0 and n ladder, natural binary, interventional and
  incremental R0, then R1 (CatBoost, about 30 min). Rerun with the same script after a restart.
- Open decisions: meaning of `threads_per_fit=None` (Eric's card; main implements "library sets
  nothing").
- Next step: remediate review 5, open the B2a PR with the acceptance table, merge on green, close
  9e/9l/9m; then the memory preflight on point routes (A4), then Part C options (Eric's call).

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; `n_jobs` measured with the X145 harness (plan section 1); plan rev 1.
- 2026-12-07: plan review 1 (amend then implement); A1 and A3 implemented; R1 n_jobs=4 measured back to back; plan rev 2.
- 2026-12-07: implementation reviews 1 (fix then ready) and 2 (ready); cleverly-tmle PR #1022 opened.
- 2026-12-07: Eric asked for user-set threads per fit; plan reviews 3 and 4; plan revs 4 and 5; A2 implemented on its branch.
- 2026-12-07: #1022 merged; implementation review 3 of A2 remediated; A2 rebased on main and opened as #1057; X163-F9 taken into Part B.
- 2026-12-07: #1057 merged; Part B assessed; B1 plan rev 6, plan review 5, implementation review 4; #1083 (red main) and #1086 (B1) opened.
- 2026-12-15: resumed after the pause; 9b closed (X150-F8); B2a implemented (plan rev 7, review 6); 9e/9m accepted as documented cost by Eric.
