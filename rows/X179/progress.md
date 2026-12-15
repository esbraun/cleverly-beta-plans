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
- Running jobs: scale runners A and B started 12-15 and pushing checkpoints (B: R1-history and
  R0-glm done; A: R1-default fit running). Requested 12-15 (brief `scale/brief.md`, pinned
  5535a74b, branches `claude/x179-scale2-a`/`-b`). The 12-07 runners died with no results.
- Done locally: R0 LTMLE history cell (`scale/local/R0-ltmle-history/record.json`) -> F7.
- Open decisions: none.
- Next step: read the runners' records into
  coverage.md C6 and F1; write the F1 fix plan (cost statement before the swaps; default
  flexible alternative) for plan review.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed by the X172 thread after X172 closed.
- 2026-12-07: promises.md (P1-P26); probes p01-p05; findings F1-F3 filed; X131 takes the PIT half of F3.
- 2026-12-07: F4-F6 filed; findings review (F3 to minor); coverage.md; X142 evidence.
- 2026-12-15: resumed; F7 filed and reviewed; fix table 9u-9w; minors PR started; runners re-requested.
- 2026-12-15: minors PR #1157 reviewed (route-wiring test added) and merged; runners A/B running.
