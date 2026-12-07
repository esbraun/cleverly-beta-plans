# X176 progress

## Current state

- State: audit phase finishing at cleverly-tmle `4e57880a`. Findings F1 (blocker, label), F2
  (major, time, owned by X143), F3 (major), F4 (major, time), F5 to F10 (minor) filed in the
  plan's `findings/`. Findings reviews 1 and 2 done; review 2's points addressed (rev of F1, F2,
  F4, F6, F9; coverage C2, C7, T11; p13 `_rule_bound.py`, p14 grid against single calls).
- Fix plans: F1 rev 3, F3 rev 3 (with F7), F4 rev 2, all after plan review 1; review 2 of F3
  pending (review 1 asked for revision).
- Branches: plans `claude/project-thread-r1ma0h` (#1424 merged; branch restarted from main).
- Running jobs (scratch `/tmp/audit-X176`, deleted at the end): harness cells R0-tipping,
  R0-tilt, R0-evalue (free functions; the facade caches, so its warm repeats were cache hits).
- Open items: T11 E-value worked example waits on the local first-hand read (`sources.md`,
  requested 2026-12-07 through the coordinator). R1 (CatBoost) tipping cell not run yet.
- Next step: X143 evidence file; findings review 3 (until clean); fix-table entries X176-F1 to F4
  and TRACKER status "fixing"; then F3 (+F7) PR, F4 PR on F3's branch, F1 PR, minors PR.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed by thread "Audit sensitivity bounds (X176)".
- 2026-12-07: promises.md, probes p01-p11, coverage draft, findings F1-F3, F5-F9.
- 2026-12-07: plans #1424 merged (claim, findings F1-F10, coverage, probes p01-p12, fix plans F1, F3).
- 2026-12-07: findings review 2; F1 raised to blocker; p13, p14; F4 plan; plan review 1 of F1, F3, F4.
