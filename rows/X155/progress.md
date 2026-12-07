# X155 progress

## Current state

- State: audit (C1 to C7, T3) done; findings F1-F7 filed; findings review 1 confirmed F1, F2,
  F4, F5 (texts of F2 and F5 corrected after it). Row is "fixing".
- Pinned commit: cleverly-tmle main `4e57880a` (later probes on `bcf54f01`, same riesz code).
- Scratch: `/tmp/audit-X155` (generated data and outputs; never committed).
- Fix PRs (cleverly-tmle), each reviewed by Opus medium, waiting on CI, then admin-merge as a
  merge commit and tell the coordinator:
  - F1 blocker: #1035 (`claude/project-thread-qmmow1`), fixes/F1/.
  - F4 blocker: #1050 (`claude/x155-f4`), fixes/F4/.
  - F5 major: #1051 (`claude/x155-f5`), fixes/F5/. Merge #1051 before or with #1035 (#1035's
    planned_fits builds every fold dictionary: 11.9 GB at R0 on main's tuple levels).
  - F3 minor: branch `claude/x155-f3` (seeding only), tests pass, review not yet run.
- Not started: F2 (major; build on main after #1035 merges, it needs `Tensor.n_terms`), F6 and
  F7 (minors), and the band_note grammar nit ("the balance tests reads").
- Plans PR: #1439 (`claude/x155-claim`), plans-check queued.
- Running jobs: none.
- Open decisions: none. F7 is information for Eric (default direct fit 11-17 min at n = 600).
- Next step: merge PRs as CI turns green; review and PR F3; build F2 on main; F6/F7.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed; X155-F1 filed (blocker) and fixed on a branch.
- 2026-12-07: F4 #1050 and F5 #1051 opened after reviews (F4 two rounds, F5 one); F3 built; p12
  (689 s at n = 600, p = 1,025) and p14 (no overlap: 837 s, `extreme` silent) filed as F7 and F6;
  findings review 1 done; p15 assessment checks pass.
