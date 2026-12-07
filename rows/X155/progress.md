# X155 progress

## Current state

- State: audit (C1 to C7, T3) done; findings F1-F7 filed; findings review 1 confirmed F1, F2,
  F4, F5 (texts of F2 and F5 corrected after it). Row is "fixing".
- Pinned commit: cleverly-tmle main `4e57880a` (later probes on `bcf54f01`, same riesz code).
- Scratch: `/tmp/audit-X155` (generated data and outputs; never committed).
- Merged on cleverly-tmle main (by Eric, 2026-12-07 16:31-16:36Z): F1 #1035, F4 #1050, F5 #1051,
  F3 #1052 (minor, seeding only).
- Open, reviewed, CI queued (main merged in after conflicts): F2 major #1054 (`claude/x155-f2`),
  F6 minor #1055 (`claude/x155-minors`). Main's prose-ledger red (longitudinal-estimators.md:434)
  is X137's, fixed by its #1059.
- F7 minor is information for Eric (default direct fit 11-17 min at n = 600); band_note nit is
  X132's file, dropped.
- Plans PR: #1439 (`claude/x155-claim`).
- Running jobs: none. Open decisions: none.
- Next step: admin-merge #1054 and #1055 on green CI; then close the row (TRACKER, findings) and
  tell the coordinator (release thread wants the row close).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed; X155-F1 filed (blocker) and fixed on a branch.
- 2026-12-07: F4 #1050 and F5 #1051 opened after reviews (F4 two rounds, F5 one); F3 built; p12
  (689 s at n = 600, p = 1,025) and p14 (no overlap: 837 s, `extreme` silent) filed as F7 and F6;
  findings review 1 done; p15 assessment checks pass.
- 2026-12-07 16:50Z: #1035, #1050, #1051, #1052 merged; #1054 (F2) and #1055 (F6) open, main merged in.
