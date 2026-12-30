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

## Where each finding goes in plan rev 2

| finding | answer | section |
| --- | --- | --- |
| Blocker 1 | adopted: the learned-rule condition holds for a fit only | 1 (R1), 3, T2 |
| Blocker 2 | adopted, for one lost replicate or more, because main keeps the fit as soon as one draw is `nan` | 1 (R5), 2.5, 3, T3 |
| Major 1 | adopted: the check moves to C-TMLE's `_repeat_draws` | 1 (R4), 3, T6 |
| Major 2 | adopted for `cv_evaluation=True`; the finite missing-arm case is named | 1 (R6), 3, T2 |
| Major 3 | adopted: the rescued refit stays and the claim is qualified. No study code combines a bootstrap with a fold setting | 1, 5, T3 |
| Major 4 | adopted: the claim is limited, with the exact factor between the two variances | 2.1, T5 |
| Major 5 | adopted in the advice. The flag is outside this row, since it needs no weight at all: [X391](../X391/scope.md) | 1, 2.1, 3 |
| Minor 1 | adopted: the open interval (0, 1), and the builder's contract named as such | 2.3, 3, T4 |
| Minor 2 | adopted: the gate by setting and target, 45 refusals, and a second control with in-sample, `retarget` and bootstrap | 2a, T5, T7 |
| Minor 3 | adopted: every fold concerned is named, with a text for unweighted fits; the example is corrected | 2a, 3 |
| Route notes | taken: planned fits, shared levels, jackknife and replicate refits, saved results | 2a |

On the updated [trial patch](probes/trial.patch), `rule.py`, `allfail.py`, `later.py`, `reuse.py` and `limits.py` give the results that the report asks for, and `change.py` still shows the rescued draw. Writing rev 2 found one more defect of the same fold, which the report does not have: a fold-targeted working model loses its interval for a false reason (R7).
