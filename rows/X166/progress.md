# X166 progress

## Current state

- State: auditing (thread "Audit positivity, truncation and balance (X177)", which took X166 on
  2026-12-07). Promises, probes p01-p14, findings X166-F1 to F8 and the coverage draft are on
  branch `claude/x166-audit`. X146-F9, which this row owns, is fixed by cleverly-tmle #1084
  (merged 2026-12-07).
- Findings: F1 major (g-formula projection memory, about 13 GB at R0), F8 major (the
  longitudinal memory guard predicts 0.3x the peak with a `GLM` density learner), F2 to F7
  minor.
- Branches: plans `claude/x166-audit`. cleverly-tmle: none open.
- Open PRs: none yet. The plans PR for the audit opens once the findings review is done.
- Running jobs: R0 (100k x 100) gcomp and ipw cells in the cloud session (`/tmp/audit-X166`).
  They are not needed to resume: rerun them from `/tmp/audit-X166/X166-R0-*.json`, whose
  specs are copied in `rows/X137/audit-evidence-X166.md`.
- Scratch: `/tmp/audit-X166` (harness records), `/tmp/wt-main` (cleverly-tmle main worktree).
- Open decisions: none.
- Next step: fill in the R0 rows of coverage.md, write the X137 and X142 evidence files, run
  the findings review (an Opus subagent), add the fix-table entries for F1 and F8, then fix them
  and open the minors PR.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed (thread "Audit positivity, truncation and balance (X177)").
- 2026-12-07: promises.md, probes p01-p13, findings F2-F7. X146-F9 fixed (#1084).
- 2026-12-15: resumed after the pause; F1 (scale ladder to 20k x 100), F8 (guard probe p14 on
  main `5535a74b`), coverage draft.
