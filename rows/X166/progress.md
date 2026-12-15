# X166 progress

## Current state

- State: fixing. The findings review is done. Findings: F1 blocker (g-formula projection
  memory), F8 and F9 major (guard with a `GLM` density learner; sequential IPW memory at R0),
  F2, F3, F4, F6, F7 minor. F5 was merged into X182-F4.
- cleverly-tmle PRs, all reviewed, each merges on green CI (#1158 first):
  - F1: #1158 (`claude/x166-f1-projection-memory`).
  - F9: #1163 (`claude/x166-f9-ipw-memory`). R0 100k x 100 after the fix: 2.45 GB, 4.6
    designs, 666 s (before: 8.15 GB, 21.9 designs, 820 s); psi and SE identical.
  - Minors: #1162 (`claude/x166-minors`; F2, F3, F4, F6, F7, covariate advice). May conflict
    with #1158 in gformula.py around `_regimen_fit`; merge main if GitHub says so.
  - F8: #1166 (`claude/x166-f8-glm-guard`). Review items addressed; ten R=4 cells
    (`rows/X166/fixes/F8/run/out/*R4*`) widened the regimen range to 2-4, constants unchanged.
- Running jobs: none.
- Open decisions: none.
- Next step: merge the four PRs on green, then a close-row plans PR.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-07: claimed (thread "Audit positivity, truncation and balance (X177)").
- 2026-12-07: promises.md, probes p01-p13, findings F2-F7. X146-F9 fixed (#1084).
- 2026-12-15: resumed after the pause; F1 (scale ladder to 20k x 100), F8 (guard probe p14 on
  main `5535a74b`), coverage draft.
- 2026-12-15: findings review (CHANGES, addressed); F1 fix and review (#1158); F9 fix; minors
  F2-F7; F8 plan reviewed, grid handed to a runner; fix-table entries; X137 and X142 evidence.
- 2026-12-15: F8 R=4 cells done (10, all ok); PR #1166 opened. #1158, #1162, #1163 await CI.
