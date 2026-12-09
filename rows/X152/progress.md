# X152 progress

## Current state

- State: audit done; waiting on the fix PRs to merge, then close. Pinned cleverly-tmle main
  `7f92b9e2`. Probes p00-p16 done; R0 and R1 scale cells read; findings review done and its
  coverage gaps closed (p15); [coverage.md](coverage.md) complete.
- Findings: F2 (blocker, CDE level coding) cleverly-tmle #1089; F4 (blocker, an arm with no
  respondent reads `supported`) and F1 (major, complete `ey_obs` fits 20 learners) and F3
  (minor, all-zero outcome) cleverly-tmle #1103, which builds on #1089. TRACKER fix rows 1f,
  9j, 1h.
- Branches: cleverly-tmle `claude/project-thread-beu2vb` (#1089), `claude/x152-f1-f3` (#1103);
  plans `claude/project-thread-beu2vb`.
- Running jobs: none.
- Open decisions: none.
- Next step: merge #1089, then #1103, on green CI; plans PR removes fix rows 1f, 9j, 1h and
  closes the row (`tools/plans.py close-row`).
- Scratch: `/tmp/audit-X152`, `/tmp/x152w` (delete at row end).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: claimed; probes p00-p09; F2 blocker filed and fixed in #1089; F1, F3 filed; R0
  cells read; R1 runner brief written.
- 2026-12-09: promises (36), probes p10-p14, smoke and tutorials pass; coverage.md.
- 2026-12-09: R1 read, F1 raised to major; findings review; F4 blocker found by the review's
  route-edge probe and fixed in #1103 (per-arm and per-stratum identification refusal); p15, p16.
