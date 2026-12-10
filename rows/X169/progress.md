# X169 progress

## Current state

- State: audit done at cleverly-tmle `4b50873d` (promises, probes, coverage, findings F1-F4);
  findings review 1 done (`findings-review-1.md`, both majors confirmed, F4 added); remediation
  plans `fixes/F1/plan.md`, `fixes/F2/plan.md` Rev 2 after plan review 1
  (`fixes/plan-review-1.md`, all findings applied). Plan phase done.
- Findings: X169-F1 major (time: default unusable at R0, `planned_fits` omits the selection),
  X169-F2 major (memory: g2 censoring fit 5.24 GB above input at R0), X169-F3 minor (docs:
  inference table says `SurvivalDRTMLE` takes `simultaneous=True`), X169-F4 minor (api:
  `_validate_settings` raises plain ValueError, not MethodConfigurationError). R0 harness cell
  timed out at 30 min inside the greedy selection (`probes/scale/R0-probe-record.md`).
- Branches: plans `claude/project-thread-rbs1wi`.
- Open PRs: none yet.
- Running jobs: none.
- Open decisions: none.
- Next step (implementation phase, Opus medium): F2 (blocked g2 Newton + guard + the 1,600-replicate
  move comparison) and F1 item 1 + docs as cleverly-tmle PRs; then F1 items 2-3 after F2 and X138
  part A (with the three X138 extensions in the F1 plan agreed with that thread); one minors PR
  (F3, F4) alongside.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: thread "Deliver audit row X169" took the row. Audit run: promises.md, probes p01-p04
  and an R0 harness cell, coverage.md, findings X169-F1, F2, F3; X140 evidence in
  `rows/X140/audit-evidence-X169.md`.
- 2026-12-10: findings review 1 (Opus medium): F1, F2 major confirmed, F3 minor, F4 minor added,
  coverage corrections applied. Remediation plans F1, F2 written. R0 cell record summarised.
- 2026-12-10: plan review 1 (Opus medium): both plans revise, 1 blocker, 10 majors; Rev 2 applies all.
  F2 now never builds the stack. Plans PR opened.
