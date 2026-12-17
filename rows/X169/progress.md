# X169 progress

## Current state

- State 12-17: F1 items 2-3 in cleverly-tmle PR #1205 (`claude/x169-f1-price`), thread "Finish X169
  audit row". Selection priced as serial work (`longitudinal/_selection_cost.py`, calibration
  `fixes/F1/probes/p05_*`, timings `fixes/F1/calibration/`, held-out and R0 checks within
  0.79-1.31x), `SurvivalCTMLE._cost_serial_work`, CostWarning before the selection with any
  learner. R0 price about 12,000 core-hours (4,500 to 63,000). Opus-medium implementation
  review: no blocker, 1 major + 9 minors, all remediated. Study moved: none.
- Next: CI green on #1205, admin merge (merge commit), then close the row: drop fix-table 9p,
  TRACKER row 150 and Open rows entry via plans close-row, tell the coordinator.
- Earlier work (F2 #1150, F3/F4 #1133, F1 item 1 #1134) all merged; see Log.
- Running jobs: none. Open decisions: none.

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
- 2026-12-10: implementation phase started. F2 blocked fit + witnesses pushed; minors PR #1133;
  move-comparison script reviewed and smoke-tested; runner brief written.
- 2026-12-10: F1 item 1 + docs implemented, reviewed (Opus medium), PR #1134 opened.
- 12-10: F2 guard constants fitted (12 records), docs subsection written, calibration files in `fixes/F2/cal`; targeted tests pass.
- 12-10: F2 implementation review remediated; guard refit over 25 records (factor 1.9); calibration moved into cleverly-tmle tests/diagnostics; #1133 re-running one CI shard (timing-budget noise, 1577 s vs ~750 s on main).
- 2026-12-11: #1133 and #1134 merged; main merged into F2; comparison runner re-requested.

## 12-12: comparison done, regeneration next
- Comparison runner finished (plans #1595 merged): 188 of 30,400 records change selection identity, 0 errors; null control rounding only; block witness 5 flips. Opus-medium design review: rounding-driven near-tie flips (single-block regime is ulp-identical, max coef gap 1.3e-15), no defect, no design change. GO after brief fixes (applied).
- Per plan rule the study regenerates: brief `rows/X169/fixes/F2/brief-regen.md` (tmle branch claude/x169-f2-regen at 7d1beb65; ckpt branch claude/x169-f2-regen-ckpt). Runner requested from coordinator.
- Next: merge claude/x169-f2-regen into F2 branch, refresh method-evidence page (`python -m tests.studies.evidence.document`), targeted tests + docs_impact, open F2 PR. PR body: regenerated artifacts reflect everything since 659c05bf; only the 188-record move is attributed to F2.
- Optional follow-up (not F2, after 0.2.11): greedy selection tie tolerance with fixed tie order (~2.2% of records flip under ulp noise).
- 12-12 14:56Z: regen exit 0, all gates pass (tmle 08ffff43, 7h36m on 4 cores). Fast-forwarded into F2 branch, evidence page refreshed (5683494e). F2 PR tmle #1150 opened, in CI; merge when green, then F1 items 2-3 after X138 part A (#1098).
- 12-12 18:28Z: CI fixes on #1150 (planted-collinearity draw kept away from the alias tolerance; interval-audit screen row; prose paragraph split); CI green; #1150 merged (`eaae9225`). TRACKER row 9q dropped.
- 2026-12-13 23:05Z: PAUSED (Eric: non-release work pauses). Nothing running, no uncommitted work. Resume: F1 items 2-3 on tmle `claude/x138-cost` after X138 part A (#1098) lands.

- 2026-12-17: resumed (thread "Finish X169 audit row"). X138 part A (#1098) on main with serial-work hooks. p05 calibration (12 cells + R0 check), price + warning implemented, review remediated, PR #1205 opened.
