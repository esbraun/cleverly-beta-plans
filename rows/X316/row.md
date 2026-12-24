---
priority: S3
title: [Calibrate the arm risks that no study scored](scope.md)
status: [Plan rev 1](plan.md) and [target inventory](inventory.md) ready for independent review
owner: Codex X316
next: Review the merged revision against cleverly-tmle b8da26d12e79 before implementation.
---

## Log

- 2026-12-22: opened from X221 (plan section 9) after cleverly-tmle PR #1264 merged at `2d05ab21`.
- 2026-12-24 UTC: Codex X316 claimed the row for planning from plans 801776f56d24.
- 2026-12-24: Verified claim #2372 at fd3a9e34793d. Planning against cleverly-tmle b8da26d12e79. No study launched.
- 2026-12-24: X316 (`codex/x316-risks` @ b8da26d12e79) will add measured targets in `_support_rows.py`. X237 #1303 @ f2bc91d981e4, X310 @ feec0717c49 and X313 @ 03b22e46480 may land ahead of X316. First ready lands first. X316 takes earlier merges before its PR and checks width, fold and exemption changes. No hold requested.
- 2026-12-24: X315 and X316 (planning from b8da26d12e79) may share _support_rows.py. First ready lands first. X316 takes earlier merges before its PR and checks calibration changes against its gates.
- 2026-12-24: Planning baseline #2374 merged. Plan rev 1 and inventory on `codex/x316-plan` @ f9d1672db3c9 cover 41 rows. Only level labels can move. Study sizes await design checks.
