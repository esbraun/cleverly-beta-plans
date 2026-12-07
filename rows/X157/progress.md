# X157 progress

## Current state

- State: probes C1-C7 done at cleverly-tmle main `4e57880a` except the tutorials and runner B's
  IPSI R2/default cells. Findings review 1 done (`findings-review-1.md`): F3 is a blocker.
- Findings: F1 (major, fix by X156 in cleverly-tmle #1034), F2 (major, maybe blocker:
  `Stochastic` DataFrame densities read by position), F3 (major, label: support key ignores the
  factor range), F4 (minor), F5 (nit), F6 (major, IPSI memory, owner X137), F7 (major, guard
  refuses parallel IPSI), F8 (minor, false truncation warning on incremental fits), F9 (minor, degenerate mechanism
  not reported). F2 stays major.
- Branches: plans `claude/project-thread-5qwg4g`; runner branches `claude/x157-scale-A` (plans
  #1448), `claude/x157-scale-B`.
- Open PRs: plans #1448 (runner A results); this row's findings PR.
- Running jobs: runner B.
- Open decisions: none.
- Scratch: `/tmp/audit-X157` (generated data and harness records; deleted at the end).
- Next step: F3 fix (cleverly-tmle, branch `claude/x157-f3-factor-range`), then F2, F7, a minors
  PR (F4, F5, F8, F9); tutorials in between.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed; venv built at main 4e57880a; X157-F1 filed from the X145 observation
  (`probes/p01_single_incremental.py`).
- 2026-12-07: C1 to C5 probes (p02-p09), F2-F5 filed (plans #1433). L0 ladders for both routes;
  runner A's R1 cells (plans #1448); F6 and F7 filed with X137 evidence; p10 edges, F8 filed.
- 2026-12-07: point R1 cell; findings review 1 (F3 blocker, sent to coordinator); F9 filed;
  fix-table entries; dropout probe law fixed.
