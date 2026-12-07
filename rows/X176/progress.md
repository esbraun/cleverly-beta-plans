# X176 progress

## Current state

- State: audit phase done at cleverly-tmle `4e57880a` apart from the open E-value worked example;
  fixing. Findings F1 (blocker, label), F2 (major, time, owned by X143), F3 (major), F4 (major,
  time), F5 to F10 (minor). Findings reviews 1 to 4 done; review 4 confirmed review 3's points
  and its two small points are fixed: the findings phase is clean.
- Probes run against the pinned commit: from now on from the worktree `/tmp/audit-X176/pinned`
  (`4e57880a`), since `/home/user/cleverly-tmle` holds fix branches. p13 and p14 ran at the pin
  (p14 before the F1 branch existed; p13 touches `_rule_bound.py`, which no fix changes).
- Fix plans: F1 rev 3 (implemented), F3 rev 5 (approved with changes by plan review 3, folded in),
  F4 rev 2 (approved with changes, folded in).
- Branches and PRs: plans `claude/project-thread-r1ma0h` (#1443). cleverly-tmle F1 #1039
  (`claude/x176-f1-gamma-licence`) and F3+F7 #1045 (`claude/x176-f3-tipping-null`): reviewed,
  CI queued, admin-merge when green. F4 `claude/x176-f4-tipping-speed` (04679b0f, carries F3):
  implementation review fixes done, 30-law sweep 120/120 agree, harness R0-tipping 127.7 s to
  6.9 s; PR body drafted, opens after #1045 merges. Minors `claude/x176-minors` (F5, F6, F8, F9,
  F10, F2's cost label and docs): implementation review running.
- Scale: harness R0 cells done (`rows/X143/audit-evidence-X176.md`, with the F4 re-time); R1 not
  run on purpose (no X176 analysis fits a learner that depends on the fit's learner).
- Open items: T11 E-value worked example waits on the local first-hand read (`sources.md`,
  requested 2026-12-07 through the coordinator). Tell X178 about `assessment.family_bound_refusal`
  when the minors PR opens.
- TRACKER: fix-table entries X176-F1 to F4 and status "fixing".
- Next step: merge #1039 and #1045 when green; open F4 and minors PRs; close the row when all
  fixes merge.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed by thread "Audit sensitivity bounds (X176)".
- 2026-12-07: promises.md, probes p01-p11, coverage draft, findings F1-F3, F5-F9.
- 2026-12-07: plans #1424 merged (claim, findings F1-F10, coverage, probes p01-p12, fix plans F1, F3).
- 2026-12-07: findings review 2; F1 raised to blocker; p13, p14; F4 plan; plan review 1 of F1, F3, F4.
- 2026-12-07: X143 evidence file and harness R0 cells (e2a7677); findings review 3; F1 implemented on `claude/x176-f1-gamma-licence`.
- 2026-12-07: findings review 3 remediation (f7ccb4b); F3 plan revs 4 and 5 (plan reviews 2 and 3); fix-table entries (3d09a1d); findings review 4 clean apart from two wording points, fixed.
- 2026-12-07: F4 implementation review (approve with changes) fixed at 04679b0f: curvature floor documented as a heuristic and raised to the measured coarse curvature; crossing brackets bisected before brentq; tests for the secant rule, neighbour slopes, interval search and a three-crossing bracket. Sweep rerun 120/120; R0-tipping 6.9 s.
