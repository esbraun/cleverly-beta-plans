---
order: 121
title: Collaborative covariate searches (C-TMLE, survival C-TMLE) at wide p (scaling review 2026-12-03)
status: done, cleverly-tmle #1320 merged 2026-12-25 (36006ebb); not a statistical row
owner: thread "Build faster C-TMLE searches [X140]", claimed 2026-12-25
next: nothing
scaling: S7 | X140 Collaborative covariate searches | greedy C-TMLE p(p+1)/2 fits per branch and unbounded cache; SurvivalCTMLE 2p^2 solves | mostly guards and memory; the search is the analysis
---

## Log

- 2026-12-24: claimed for the plan phase.
- 2026-12-24: not a statistical row, so it takes no place in the early challenge trial: the plan changes no estimate, interval, label, decision rule or study. A cheaper survival search stays a possible later row (coordinator; plan section 9).
- 2026-12-24: file overlap checked. Batch H (X230) edits the search-cost text of `collaborative-tmle.md` and batch E (X279) a refusal text in `ctmle.py`; X140 changes neither text's function. `crossfit.py` is not touched. X137's remaining parts share at most `_memory_guard.py`, in different constants.
- 2026-12-24: plan rev 4 also edits three functions of `hazard.py` (`_score_parts`, `_score_block`, `solve_per_horizon`), so read X137's state before part B.
- 2026-12-25: implementation phase claimed. X137 merges first; X140's part B builds on its hazard walk change (`_closed_scale`, cleverly-tmle f6c19d1f).
- 2026-12-25: X140 (cleverly-tmle #1320 at 38840381b4dd) goes first on `docs/roadmap.md`. X314 at 26a892ca2a3b remains held. Build its later F44(f) edit on the merged roadmap.
- 2026-12-25: merged as cleverly-tmle #1320. Results equal the old ones. Acceptance: point search memory 0.11 to 0.57 of the old, survival fits 0.33 to 0.42 of the old time, every primary limit met; one secondary limit missed (A-greedy wall time 1.089 against 1.05), read as timing noise by a later check (same work, five more pairs at a median 0.94). A cheaper survival search is a possible later row, and a statistical one (`plan.md` section 9; roadmap X62 part (f) holds the refusal).
