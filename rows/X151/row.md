---
order: 132
title: Point sampling designs (wave 3)
status: #1152 and #1154 merged, v0.2.11 published, row open
owner: X151
next: F18 step 7 (at `0d99f070`) read FAIL on its label check. Eric, 2026-12-22: ship 0.2.12 with a stated exception, no rerun; X313 owns it. Register the FAIL on cleverly-tmle `claude/x151-f18-pr`, review its new code, open and merge that PR. RELEASE-0.2.12 waits on it. See `fixes/F18/step7/result.md` and `progress.md`.
fix: 1b | X151-F1, F5, F6 | blockers: short `supported` CIs (`findings/X151-F*`), X151; F2 fixed (#1012) | merged | none
fix: 5 | X151-F11 | major: `keep_learners` crashes designs, X151; fixed (#1024) | tests, merged | none
---

## Log

- 2026-12-22: F18 step 7 recorded as FAIL (#1983); Eric chose to ship with a stated exception; X313 opened for the df hold.
