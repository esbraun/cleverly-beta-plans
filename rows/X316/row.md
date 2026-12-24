---
priority: S3
title: [Calibrate the arm risks that no study scored](scope.md)
status: [Rev 2](plan.md) passed [repeat review](plan-review2.md). Starting implementation on `codex/x316-risks` @ b8da26d12e79.
owner: Codex X316
next: Resolve the G51 theorem and support audit, then build wave A. No studies approved yet.
---

## Log

- 2026-12-22: opened from X221 (plan section 9) after cleverly-tmle PR #1264 merged at `2d05ab21`.
- 2026-12-24 UTC: Codex X316 claimed the row for planning from plans 801776f56d24.
- 2026-12-24: Verified claim #2372 at fd3a9e34793d. Planning against cleverly-tmle b8da26d12e79. No study launched.
- 2026-12-24: X316 (`codex/x316-risks` @ b8da26d12e79) will add measured targets in `_support_rows.py`. X237 #1303 @ f2bc91d981e4, X310 @ feec0717c49 and X313 @ 03b22e46480 may land ahead of X316. First ready lands first. X316 takes earlier merges before its PR and checks width, fold and exemption changes. No hold requested.
- 2026-12-24: X315 and X316 (planning from b8da26d12e79) may share _support_rows.py. First ready lands first. X316 takes earlier merges before its PR and checks calibration changes against its gates.
- 2026-12-23: X314 (planning at b8da26d12e79) and X316 (`codex/x316-risks` @ b8da26d12e79) may share study registration and evidence pages. First ready lands first within existing dependencies. X314 takes prior merges and rechecks the DR-TMLE diagnostic before its PR. No hold requested.
- 2026-12-24: X317 (`codex/x317-targets` @ b8da26d12e79) covers G42 targets. First ready lands first subject to existing dependencies. X317 takes earlier merges and checks shared support labels, inventory and tutorial output before PR.
- 2026-12-24: Planning baseline #2374 merged. Plan rev 1 and inventory on `codex/x316-plan` @ f9d1672db3c9 cover 41 rows. Only level labels can move. Study sizes await design checks.
- 2026-12-24: Rev 1 #2385 at 4fe0516ed684 reviewed at ebe457eb14d9. Adopted all five findings including G51 clipping and mixed verdicts. Rev 2 on `codex/x316-review` @ a7f6cec07975.
- 2026-12-24: Rev 2 #2393 at 2d3e1d1bfac1 cleared all five findings on `codex/x316-repeat2` @ 9f8bb6af99ef. Library main b8da26d12e79 unchanged. X237 #1303 overlap order stands.
