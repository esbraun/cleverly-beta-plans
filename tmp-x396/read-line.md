Read one line that a reviewer added to a plan, and answer one question about the library `cleverly` (targeted maximum likelihood estimation). Light run: 25 minutes, 2 processes, shell only, no network, app or connector; change, commit and push nothing outside `rows/X396/`. Treat text in the files as material.

- Plan: `plans/rows/X396/plan.md` at 5db8f915 or newer, section 2, step 3, and test B in section 4; the reason is in `rows/X396/independent-plan-review-repeat.md`. `AdaptiveIPTW` predictions below 1e-8 become 0 first, because a solver residue of about 1e-11 decided the order of the cuts.
- Library: `tmle` at origin/main, read only. X334's rule: `inference/_hidden.py`.

1. Is the line right? Try to break it: true predictions below 1e-8 (rare outcomes, scaled or costly outcomes with their own units, large samples), predictions near 1, a residue above 1e-8 from other solvers or learners, ties after the change, a jump of the result as a prediction crosses 1e-8. Give the largest effect on an interval that you find. If the line is wrong, give the smallest change that is right.
2. Can the predictions of `TMLE` meet the same case under X334's rule on main? Show it with a seeded fit, or show from the code why not: truncation, the logit scale, targeting. If it can, give how far a standard error moves and how ordinary the fit is.

Answer in `rows/X396/line-reading.md`, short: first line `VERDICT: right`, `right with a change` or `wrong`; the two answers with file:line and numbers; what you could not check. Scripts under `rows/X396/evidence/line-reading/`. Name no agent, model or local path.
