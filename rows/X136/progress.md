# X136 progress

## Current state

- State: A1 #1022, A2 #1057, B1 #1086 merged. B2a (mediation design buffer, 9l) is cleverly-tmle
  PR #1161 (branch `claude/project-thread-8jhxx3-b2`), implementation review 5 remediated,
  acceptance cells in `rows/X136/X162-scale/b2a/` (1M x 100 extrapolates to 7.4 GB). CI running;
  merge on green.
- 9e and 9m: Eric (card, 2026-12-15) accepted the `n_jobs` memory as a documented cost; the guide
  sentence is in #1161. Close 9e, 9l, 9m in TRACKER when #1161 merges.
- B3 (point memory guard, plan 12.3 rev 9, plan review 7, implementation review 6 with its
  remediation check: merge) is on branch `claude/project-thread-8jhxx3-b3` (8dec317d), no PR yet:
  the coordinator put a hold on new cleverly-tmle PRs (2026-12-15 21:19Z, Actions pool saturated).
  Open it when the hold lifts; PR body needs `rows/X136/b3-deviations.md` and the docs waivers
  (user-guide conditional-effects.md, data-design.md, estimands.md need no change).
- Running jobs: default-library calibration cell (`/tmp/x136c/cal/default-100k-j1`, reported
  only; review 7 finding 6b). Scratch `/tmp/x136c`.
- Open decisions: meaning of `threads_per_fit=None` (Eric's card).
- Next step: merge #1161, plans PR with TRACKER closures; open and merge B3; then Part C (saved
  size) options for Eric.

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
- 2026-12-15: #1161 opened (B2a); A4 calibrated, plan rev 9, review 7; B3 implemented, implementation review 6 remediated (merge).
