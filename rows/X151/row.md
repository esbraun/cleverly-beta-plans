---
order: 132
title: Point sampling designs (wave 3)
status: #1152 and #1154 merged, v0.2.11 published, row open
owner: X151
next: library PR 1257 (F18 with F5's 0.2.12 constants, the FAIL registered as the exception) merges on green CI; then tell RELEASE-0.2.12, the re-run, batch B and X228 threads, and close this row. X313 and X314 hold what stays open.
fix: 1b | X151-F1, F5, F6 | blockers: short `supported` CIs (`findings/X151-F*`), X151; F2 fixed (#1012) | merged | none
fix: 5 | X151-F11 | major: `keep_learners` crashes designs, X151; fixed (#1024) | tests, merged | none
---

## Log

- 2026-12-22: F18 step 7 recorded as FAIL (#1983); Eric chose to ship with a stated exception; X313 opened for the df hold.
- 2026-12-22: the pre-merge review found DR-TMLE's calibrated SE wrong; it ships without it, X314 opened. Library PR 1257 opened.
