---
priority: S3
title: [Calibrate the arm risks that no study scored](scope.md)
status: planning the risk study and checking the difference inventory
owner: Codex X316
next: Finish the inventory and plan on codex/x316-plan, then merge rev 1 for independent review.
---

## Log

- 2026-12-22: opened from X221 (plan section 9) after cleverly-tmle PR #1264 merged at `2d05ab21`.
- 2026-12-24 UTC: Codex X316 claimed the row for planning from plans 801776f56d24.
- 2026-12-24: Verified claim #2372 at fd3a9e34793d. Planning against cleverly-tmle b8da26d12e79. No study launched.
- 2026-12-24: X316 (`codex/x316-risks` @ b8da26d12e79) will add measured targets in `_support_rows.py`. X237 #1303 @ f2bc91d981e4, X310 @ feec0717c49 and X313 @ 03b22e46480 may land ahead of X316. First ready lands first. X316 takes earlier merges before its PR and checks width, fold and exemption changes. No hold requested.
- 2026-12-24: X315 and X316 (planning from b8da26d12e79) may share _support_rows.py. First ready lands first. X316 takes earlier merges before its PR and checks calibration changes against its gates.
- 2026-12-23: X314 (planning at b8da26d12e79) and X316 (`codex/x316-risks` @ b8da26d12e79) may share study registration and evidence pages. First ready lands first within existing dependencies. X314 takes prior merges and rechecks the DR-TMLE diagnostic before its PR. No hold requested.
- 2026-12-24: X317 (`codex/x317-targets` @ b8da26d12e79) covers G42 targets. First ready lands first subject to existing dependencies. X317 takes earlier merges and checks shared support labels, inventory and tutorial output before PR.
