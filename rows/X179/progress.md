# X179 progress

## Current state

- State: fixing, waiting on other rows only (thread "Audit nuisance validation tools (X179)").
- Findings (all reviewed): F1 major, FIXED (cleverly-tmle #1169, merge 90cf30d4, 2026-12-16);
  F4 + F7 major (history basis/SVD memory and time, owner X142, fix table 9v); F2, F3, F5, F6
  minor (9w): F2, F6 and F3's learner half fixed by #1157; F3's censored PIT half is on X131's
  Part C branch `claude/x131c-on21` 39c185dd, not yet merged; F5 mostly fixed on main by
  `with_article`.
- Scale records: runner A (R1-default, timed out at 5 h) `scale/a/`; runner B (R1-glm 8,853 s,
  R0-glm 1,137 s, R1-history 23.6 s / 3.11 GB) `scale/b/`; local R0 LTMLE history cell
  `scale/local/`.
- F1's time pricing stays inert until X138's `learners._cost.COSTS` are calibrated; until then
  the statement gives default-library fit counts. X143's C13 was waiting on X179-F1.
- Running jobs: none. Branches: none open on cleverly-tmle (`claude/project-thread-hl16lg`
  merged); worktrees removed.
- Open decisions: none.
- Next step: when X142 closes 9v and X131 Part C merges (9w), confirm F4/F7 and F3's PIT half
  on main, then close the row with `python tools/plans.py close-row X179`.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed by the X172 thread after X172 closed.
- 2026-12-07: promises.md (P1-P26); probes p01-p05; findings F1-F3 filed; X131 takes the PIT half of F3.
- 2026-12-07: F4-F6 filed; findings review (F3 to minor); coverage.md; X142 evidence.
- 2026-12-15: resumed; F7 filed and reviewed; fix table 9u-9w; minors PR started; runners re-requested.
- 2026-12-15: minors PR #1157 reviewed (route-wiring test added) and merged; runners A/B running.
- 2026-12-15: F1 plan rev 1-3 (two reviews); F1 implemented; runner B records added.
- 2026-12-15: F1 implementation reviewed and fixed; PR held for the CI queue.
- 2026-12-15: runner A records read into coverage C6 and F1 (default call unfinished at 5 h).
- 2026-12-16: F1 merged as cleverly-tmle #1169 (90cf30d4) after a refusal-scan allow-list fix and a main merge; fix-table 9u removed.
