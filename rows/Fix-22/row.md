---
title: Let the fast longitudinal bootstrap run when a panel has fewer than ten distinct rows
status: merged
owner: none
next: nothing
---

## Log

- 2026-12-29: Fix-22 opened from the independent challenge of X345's plan, and repeated on main `3447345d`. With one yes/no covariate, a yes/no treatment and a yes/no outcome a panel of any size has at most eight distinct rows. The fast bootstrap calls `subset`, which needs ten (`longitudinal/frequency.py:199`), so the fit fails: "subset has 6 rows; need at least 10". The smallest repair returns the panel itself when it has fewer distinct rows than that. In the script it then gives the ordinary answer in every draw.
- 2027-01-01: [Built](build-report.md) on codex/small-1 (839a4c13), together with the docs sentence of X410.
- 2027-01-02: independent review of the build: no blocker, major or minor in it. The review found one more defect of the same cause: with a continuous outcome a draw of fewer than ten distinct rows was dropped as failed (7 of 40 draws on 16 distinct rows), because the outcome scale was read through `subset`. Fixed with a test, read independently, one minor wording point applied. Merged in cleverly-tmle #1411 (ac34465b). No study rerun.
