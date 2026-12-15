# X166 progress

## Current state

- State: fixing. The findings review is done. Findings: F1 blocker (g-formula projection
  memory), F8 and F9 major (guard with a `GLM` density learner; sequential IPW memory at R0),
  F2, F3, F4, F6, F7 minor. F5 was merged into X182-F4.
- cleverly-tmle branches and PRs:
  - F1: PR #1158, `claude/x166-f1-projection-memory`. Implementation review done, its four changes
    pushed (a35c8a67). Merge on green CI.
  - F9: `claude/x166-f9-ipw-memory` (12fcdc3b). Implementation review running. R0 rerun
    pending (it was lost in a container restart). Spec: `/tmp/audit-X166/X166-R0-ipw.json` with
    cell id `X166-R0-ipw-fix`, on the F9 worktree's src.
  - F8: `claude/x166-f8-glm-guard`. Detection and term are written; the `GLM_*` constants are
    placeholders until the grid records arrive. Next: copy the records to
    `tests/diagnostics/x106_j2d_memory/glm/`, add the generator LP for the GLM family, write the
    record tests and mutations, update the docs (longitudinal-tmle.md "Memory" and
    scope-and-refusals.md), then review and open the PR.
  - Minors: `claude/x166-minors` (F2, F3, F4, F6, F7, and the g-formula covariate advice).
    Targeted tests pass (301). Implementation review running.
- Running jobs: the F8 grid in a runner thread (brief `rows/X166/fixes/F8/run/BRIEF.md`, results
  to plans branch `claude/x166-f8-grid`).
- Open decisions: none.
- Next step: merge #1158, F9 PR, minors PR, then F8 once the grid returns. Then close the row.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed (thread "Audit positivity, truncation and balance (X177)").
- 2026-12-07: promises.md, probes p01-p13, findings F2-F7. X146-F9 fixed (#1084).
- 2026-12-15: resumed after the pause; F1 (scale ladder to 20k x 100), F8 (guard probe p14 on
  main `5535a74b`), coverage draft.
- 2026-12-15: findings review (CHANGES, addressed); F1 fix and review (#1158); F9 fix; minors
  F2-F7; F8 plan reviewed, grid handed to a runner; fix-table entries; X137 and X142 evidence.
