# X176 progress

## Current state

- State: fixing. Findings F1 (blocker, label), F2 (major, time, X143 fixed it in #1048), F3 and F4
  (major), F5 to F11 (minor). The T11 E-value worked example is reproduced from the local read
  (`sources.md`), which added F11 (docs).
- Probes run against the pinned commit: from now on from the worktree `/tmp/audit-X176/pinned`
  (`4e57880a`), since `/home/user/cleverly-tmle` holds fix branches. p13 and p14 ran at the pin
  (p14 before the F1 branch existed; p13 touches `_rule_bound.py`, which no fix changes).
- Fix plans: F1 rev 3 (implemented), F3 rev 5 (approved with changes by plan review 3, folded in),
  F4 rev 2 (approved with changes, folded in).
- Merged: F3+F7 #1045, minors #1049 (F5, F6, F8, F9, F10, F2's cost label), F2 by X143 #1048.
- Open: F1 #1039 (`claude/x176-f1-gamma-licence`, main merged in, tutorial re-executed, CI
  rerunning), F4 #1061 (`claude/x176-f4-tipping-speed`), F11 #1065 (`claude/x176-evalue-sd`,
  docs only). Admin-merge each when green.
- Scale: harness R0 cells done (`rows/X143/audit-evidence-X176.md`, with the F4 re-time); R1 not
  run on purpose (no X176 analysis fits a learner that depends on the fit's learner).
- Open items: none beyond the open PRs. The 2017 article PDF (asked of Eric) would only confirm
  the vignette's reproduction.
- TRACKER: fix-table entries X176-F1 to F4 and status "fixing".
- Next step: merge #1039, #1061, #1065 when green; then close the row (findings dispositions,
  TRACKER) and delete `/tmp/audit-X176`.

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
- 2026-12-07: #1045 and #1049 merged; F2 fixed by #1048. F4 PR #1061 opened. T11 E-value worked example reproduced from `sources.md`; F11 (docs) filed and fixed in #1065.
