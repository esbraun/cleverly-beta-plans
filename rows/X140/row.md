---
order: 121
title: Collaborative covariate searches (C-TMLE, survival C-TMLE) at wide p (scaling review 2026-12-03)
status: priority (Eric 2026-12-03; rank in "Scaling at wide p"); plan reviewed, ready for implementation: `rows/X140/plan.md` rev 5 (memory of point C-TMLE searches, time of the survival search, same results)
owner: X140 thread
next: the implementation phase (`rows/X140/progress.md`)
scaling: S7 | X140 Collaborative covariate searches | greedy C-TMLE p(p+1)/2 fits per branch and unbounded cache; SurvivalCTMLE 2p^2 solves | mostly guards and memory; the search is the analysis
---

## Log

- 2026-12-24: claimed for the plan phase.
- 2026-12-24: not a statistical row, so it takes no place in the early challenge trial: the plan changes no estimate, interval, label, decision rule or study. A cheaper survival search stays a possible later row (coordinator; plan section 9).
- 2026-12-24: file overlap checked. Batch H (X230) edits the search-cost text of `collaborative-tmle.md` and batch E (X279) a refusal text in `ctmle.py`; X140 changes neither text's function. `crossfit.py` is not touched. X137's remaining parts share at most `_memory_guard.py`, in different constants.
- 2026-12-24: plan rev 4 also edits three functions of `hazard.py` (`_score_parts`, `_score_block`, `solve_per_horizon`), so read X137's state before part B.
