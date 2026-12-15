# X179 progress

## Current state

- State: auditing, resumed 2026-12-15 after the usage pause (thread "Audit nuisance validation
  tools (X179)").
- Branches: plans `claude/x179-audit` (rebuilt from main 12-15); cleverly-tmle
  `claude/project-thread-hl16lg` (minors PR, worktree `/home/user/x179-minors`).
- Findings (all reviewed): F1 major (default swaps' cost, owner X179, fix table 9u); F4 + F7
  major (history basis/SVD memory and time, owner X142, 9v); F2, F3, F5, F6 minor (9w; F3's
  censored PIT half fixed on X131's Part C branch `claude/x131c-on21` 39c185dd, not yet merged;
  F5 mostly fixed on main by `with_article`).
- Minors merged: cleverly-tmle #1157 (merge 0452affd, 12-15): `flagged` is `True` or `None` on
  every check (F3 learner half), classifier-route parametric swap takes a penalized logistic
  treatment classifier (F2), TR sentence on continuous-time survival (F6); test
  `tests/unit/test_learner_check_flags.py`. Worktree `/home/user/x179-minors` can go.
- Running jobs: none. Runner A (R1-default) timed out at 5 h without finishing the default
  call (records `scale/a/`), confirming F1 at scale. Runner B finished
  12-15 (records in `scale/b/`): R1-glm default checks with a GLM swap took 8,853 s (2.46 h,
  1,662 learner fits) on a 155 s CatBoost fit; R0-glm 1,137 s; R1-history 23.6 s, 3.11 GB. Requested 12-15 (brief `scale/brief.md`, pinned
  5535a74b, branches `claude/x179-scale2-a`/`-b`). The 12-07 runners died with no results.
- Done locally: R0 LTMLE history cell (`scale/local/R0-ltmle-history/record.json`) -> F7.
- Open decisions: none.
- F1: plan `fixes/F1/plan.md` rev 3; implemented, implementation-reviewed and fixed on
  cleverly-tmle `claude/project-thread-hl16lg` (bfeac4cb, worktree `/home/user/x179-f1`);
  targeted tests 4,852 passed, mypy clean, docs_impact passes with the body in
  `fixes/F1/pr-body.md`. The PR is NOT open: the coordinator put a hold on new cleverly-tmle PRs
  (CI pool saturated, 12-15 21:19Z). Open it with that body once the hold lifts.
  Time pricing is inert until X138's COSTS land; the fix states fit counts meanwhile.
- Next step: open the F1 PR (body `fixes/F1/pr-body.md`) when the coordinator lifts the CI
  hold, merge on green, then close fix-table 9u. After that the row waits only on X142 (9v) and
  X131 Part C (9w, F3's PIT half).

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
