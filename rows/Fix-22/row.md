---
title: Let the fast longitudinal bootstrap run when a panel has fewer than ten distinct rows
status: free
owner: none
next: fix, with [dedup.py](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/evidence-review/dedup.py) as the failing case
---

## Log

- 2026-12-29: Fix-22 opened from the independent challenge of X345's plan, and repeated on main `3447345d`. With one yes/no covariate, a yes/no treatment and a yes/no outcome a panel of any size has at most eight distinct rows. The fast bootstrap calls `subset`, which needs ten (`longitudinal/frequency.py:199`), so the fit fails: "subset has 6 rows; need at least 10". The smallest repair returns the panel itself when it has fewer distinct rows than that. In the script it then gives the ordinary answer in every draw.
