# X169 progress

## Current state

- State: audit done at cleverly-tmle `4b50873d` (promises, probes, coverage, findings F1-F4);
  findings review 1 done (`findings-review-1.md`, both majors confirmed, F4 added); remediation
  plans `fixes/F1/plan.md`, `fixes/F2/plan.md` written, plan review in progress.
- Findings: X169-F1 major (time: default unusable at R0, `planned_fits` omits the selection),
  X169-F2 major (memory: g2 censoring fit 5.24 GB above input at R0), X169-F3 minor (docs:
  inference table says `SurvivalDRTMLE` takes `simultaneous=True`), X169-F4 minor (api:
  `_validate_settings` raises plain ValueError, not MethodConfigurationError). R0 harness cell
  timed out at 30 min in fold 1's selection (`probes/scale/R0-probe-record.md`).
- Branches: plans `claude/project-thread-rbs1wi`.
- Open PRs: none yet.
- Running jobs: none.
- Open decisions: none.
- Next step: plan review, plans PR; then implementation of F2 and F1 item 1 + docs (F1 items 2-3
  wait on X138 part A's `_cost.py` and `CostWarning`), then one minors PR (F3, F4).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: thread "Deliver audit row X169" took the row. Audit run: promises.md, probes p01-p04
  and an R0 harness cell, coverage.md, findings X169-F1, F2, F3; X140 evidence in
  `rows/X140/audit-evidence-X169.md`.
- 2026-12-10: findings review 1 (Opus medium): F1, F2 major confirmed, F3 minor, F4 minor added,
  coverage corrections applied. Remediation plans F1, F2 written. R0 cell record summarised.
