# X136 progress

## Current state

- State: A1 #1022, A2 #1057, B1 #1086, B2a #1161, B3 #1172 (point memory guard, merge commit
  443ce1d6) and C #1174 (a saved result stores the data once, merge commit 92c6f7a2) merged.
  Every audit entry this row owned (9b, 9e, 9l, 9m) is closed.
- Open decisions: meaning of `threads_per_fit=None` (Eric's card, still open).
- Running jobs: none. Scratch `/tmp/x136c` can go.
- Next step: Part B4, the scope's remaining copies, none of them audit findings: mediation's
  per-fold full predictions, exposure ranking's kept per-candidate data at `keep_fits=True`,
  and `CausalData.to_frame` per tuned-policy fit. Assess each against main with the X145 harness
  at 100k x 100 before writing its plan section. Close the row if the assessment finds nothing
  worth fixing.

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
- 2026-12-16: main brought into #1172 and #1174; B3 one-column treatment reader fixed (19d91cc0); #1174 (C) and #1172 (B3) merged on green.
