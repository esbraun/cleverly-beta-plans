# X157 progress

## Current state

- State: probes C1-C7 done at cleverly-tmle main `4e57880a` except the tutorials and runner B's
  IPSI R2/default cells. Findings review 1 done (`findings-review-1.md`): F3 is a blocker.
- Findings: F1 (major, fixed by X156's cleverly-tmle #1034, merged), F2 (major, maybe blocker:
  `Stochastic` DataFrame densities read by position), F3 (major, label: support key ignores the
  factor range), F4 (minor), F5 (nit), F6 (major, IPSI memory, owner X137), F7 (major, guard
  refuses parallel IPSI), F8 (minor, false truncation warning on incremental fits), F9 (minor, degenerate mechanism
  not reported). F2 stays major.
- Branches: plans `claude/project-thread-5qwg4g`; runner branches `claude/x157-scale-A` (plans
  #1448), `claude/x157-scale-B`.
- Open PRs: plans #1448 (runner A results), plans #1449 (findings, plans); cleverly-tmle #1053
  (F3, F10 fix), #1056 (F2 fix).
- Running jobs: runner B.
- Open decisions: none.
- Scratch: `/tmp/audit-X157` (generated data and harness records; deleted at the end).
- Next step: merge #1053 on green CI; then F2 (Stochastic DataFrame density), F7 (guard worker
  share, coordinate with X163), a minors PR (F4, F5, F8, F9). Plans CI queue is backed up
  (80+ queued runs); merge #1448 and #1449 when green.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed; venv built at main 4e57880a; X157-F1 filed from the X145 observation
  (`probes/p01_single_incremental.py`).
- 2026-12-07: C1 to C5 probes (p02-p09), F2-F5 filed (plans #1433). L0 ladders for both routes;
  runner A's R1 cells (plans #1448); F6 and F7 filed with X137 evidence; p10 edges, F8 filed.
- 2026-12-07: point R1 cell; findings review 1 (F3 blocker, sent to coordinator); F9 filed;
  fix-table entries; dropout probe law fixed.
- 2026-12-07: tutorials reproduce; F10 filed; F3/F10 plan (rev 3, two reviews), implemented,
  implementation review 1 fixed; cleverly-tmle #1053 opened.
- 2026-12-07: F2 fix reviewed, cleverly-tmle #1056 opened; F7 plan rev 1 (measure first);
  F1 fixed by X156's #1034 (merged a0967d8d).
