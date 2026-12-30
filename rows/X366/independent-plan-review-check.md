# X366: answers to the independent challenge of plan rev 1

By the plan's session, 2026-12-30. The [report](independent-plan-review.md) read plan rev 1 (`41817bd6`) and cleverly-tmle `3447345d`. Its scripts were run again on Linux, on that commit and on the trial patch. Every number in the report came out the same.

**The answer to the verdict.** Every finding is confirmed. None is disputed or downgraded.

| finding | verdict | what the rerun shows |
| --- | --- | --- |
| Blocker 1: R1 takes away a right stacked `retarget` of a learned rule | confirmed (`rule.py`, `narrow.py`) | main gives 5.812116 (SE .107195), equal to the limit with weights of 1e-10. The trial refuses it. Without that condition the value returns |
| Blocker 2: losing every bootstrap draw loses the parent fit | confirmed (`allfail.py`) | main gives 5.379306 (SE .036303) beside an empty bootstrap; the trial raises `RuntimeError` |
| Major 1: C-TMLE finds a bad later repeat only after a search | confirmed (`later.py`) | a learner that raises runs first, on both versions |
| Major 2: `retarget` does not check the realized folds again | confirmed (`reuse.py`) | one cluster in a fold gives .420832 with a `nan` SE under `influence_curve`; an arm missing from both strata gives a finite .762029 that a fit refuses. Same on both versions |
| Major 3: a finite ATT bootstrap interval moves | confirmed (`change.py`) | [.310744, 2.012465] becomes [.312417, 2.004278], through one more usable draw |
| Major 4: dropping the rows of weight 0 is not lossless | confirmed (`limits.py`, `oracle2.py`) | a ridge of 100 gives .787510 with the rows and .785212 without; 80 gives .787510 again |
| Major 5: the advice can lead to an interval of width 0 | confirmed (`single.py`) | one row per fold gives 3.0, SE 0. Same on both versions |
| Minor 1: a tiny positive share still fails late | confirmed (`limits.py`) | an arm of weight 1e-300 gives the late `ValueError` |
| Minor 2: T7 mixes the triggers and misses the stop cases | confirmed (`gate.py`) | 45 refusals expected for 15 seeds, 180 for 60 |
| Minor 3: R3's text, and the missing-outcome example | confirmed (`missing.py`, and by reading the trial patch) | that request meets an older `CapabilityError` |

`direct.py` is an early draft in the reviewer's folder: its strata and missing-outcome calls stop at their arguments, and `reuse.py` and `missing.py` replace them. `study.py` and `headers.py` were not run again. The report claims no finding from them.
