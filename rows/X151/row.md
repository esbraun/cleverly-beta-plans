---
order: 132
title: Point sampling designs (wave 3)
status: done. #1152, #1154 (0.2.11) and #1257 (0.2.12) merged
owner: X151
next: none. X313 owns the 0.2.12 exception and the df hold; X314 owns DR-TMLE in sparse regions; cleverly-tmle `reruns-pending.md` lists the reruns.
fix: 1b | X151-F1, F5, F6 | blockers: short `supported` CIs (`findings/X151-F*`), X151; F2 fixed (#1012) | merged | none
fix: 5 | X151-F11 | major: `keep_learners` crashes designs, X151; fixed (#1024) | tests, merged | none
---

## Log

- 2026-12-22: F18 step 7 recorded as FAIL (#1983); Eric chose to ship with a stated exception; X313 opened for the df hold.
- 2026-12-22: the pre-merge review found DR-TMLE's calibrated SE wrong; it ships without it, X314 opened. Library PR 1257 opened.
- 2026-12-22: cleverly-tmle PR 1257 merged at `4940e26bc9f`; row closed.
