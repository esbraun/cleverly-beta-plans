# X179 progress

## Current state

- State: fixing, waiting only on X131 Part C (thread "Audit nuisance validation tools (X179)").
- Findings (all reviewed): F1 major FIXED (cleverly-tmle #1169, 90cf30d4); F4 + F7 major FIXED
  by X142 part 1 (#1184, 69c0b783; F7's remaining redraw time accepted by Eric as a stated,
  bounded cost, 2026-12-16); F2, F6 and F3's learner half fixed by #1157; F5 mostly fixed on main
  by `with_article`; F3's censored PIT half is on X131 Part C, cleverly-tmle #1173 (fix table 9w).
- Scale records: `scale/a/`, `scale/b/`, `scale/local/`.
- F1's time pricing stays inert until X138's `learners._cost.COSTS` are calibrated.
- Running jobs: none. Branches: none open on cleverly-tmle. Open decisions: none.
- Next step: when #1173 merges, confirm the censored PIT reads `passed=None` (not True) on a
  non-flag, remove fix-table 9w, then `python tools/plans.py close-row X179`.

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
- 2026-12-16: F4/F7 confirmed fixed by X142 part 1 (#1184); fix-table 9v removed.
