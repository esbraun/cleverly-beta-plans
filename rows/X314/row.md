---
priority: S3
title: [Give DR-TMLE a variance that holds in sparse regions](scope.md)
status: Planning against cleverly-tmle `main` @ b8da26d12e79
owner: Codex X314
next: Derive the calibrated, or otherwise stabilised, influence curve of the DR-TMLE estimate.
---

## Log

- 2026-12-22: opened from X151-F18's review and the refit of its `DRTMLE_scale` cell.
- 2026-12-23: Codex X314 claimed the row for planning.
- 2026-12-23: Claim merged in #2369. Planning compares a single mechanism in the curve and correction with changing only the sparse-arm diagnostic.
- 2026-12-23: X315 and X314 (planning at b8da26d12e79) may share the F44 roadmap, variance calibration and inference docs. First ready lands first, subject to existing dependencies. X315 takes prior merges before its PR and preserves the other route and its evidence. No hold requested.
