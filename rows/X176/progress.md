# X176 progress

## Current state

- State: audit phase done at cleverly-tmle `4e57880a` apart from the open E-value worked example;
  fixing. Findings F1 (blocker, label), F2 (major, time, owned by X143), F3 (major), F4 (major,
  time), F5 to F10 (minor). Findings reviews 1 to 3 done; review 3's points addressed; review 4
  (confirmation) next.
- Probes run against the pinned commit: from now on from the worktree `/tmp/audit-X176/pinned`
  (`4e57880a`), since `/home/user/cleverly-tmle` holds fix branches. p13 and p14 ran at the pin
  (p14 before the F1 branch existed; p13 touches `_rule_bound.py`, which no fix changes).
- Fix plans: F1 rev 3 (implemented), F3 rev 3 (review 2 asked for revision: rev 4 next), F4 rev 2.
- Branches: plans `claude/project-thread-r1ma0h`; cleverly-tmle `claude/x176-f1-gamma-licence`
  (F1 code, implementation review 1 points fixed; the point-treatment tutorial is re-executing
  because its cell printed the removed `limit_reading`).
- Scale: harness R0 cells done (`rows/X143/audit-evidence-X176.md`); R1 not run on purpose (no
  X176 analysis fits a learner that depends on the fit's learner).
- Open items: T11 E-value worked example waits on the local first-hand read (`sources.md`,
  requested 2026-12-07 through the coordinator).
- Next step: F1 PR once the notebook is re-executed and implementation review 2 passes;
  fix-table entries X176-F1 to F4 and TRACKER status "fixing" in a plans PR; F3 rev 4, then F3
  (+F7) PR, F4 PR on F3's branch, minors PR.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed by thread "Audit sensitivity bounds (X176)".
- 2026-12-07: promises.md, probes p01-p11, coverage draft, findings F1-F3, F5-F9.
- 2026-12-07: plans #1424 merged (claim, findings F1-F10, coverage, probes p01-p12, fix plans F1, F3).
- 2026-12-07: findings review 2; F1 raised to blocker; p13, p14; F4 plan; plan review 1 of F1, F3, F4.
- 2026-12-07: X143 evidence file and harness R0 cells (e2a7677); findings review 3; F1 implemented on `claude/x176-f1-gamma-licence`.
