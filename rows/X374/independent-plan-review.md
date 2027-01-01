# X374: independent review of plan rev 1

2027-01-01. **Verdict: implement.** Plan at plans `fd1ea8e1`. Code read and run at cleverly-tmle main `ab7b9df6`, the plan's base.

**0 blockers, 0 majors, 5 minors.** The builder folds the minors in. None of them changes the rule. Scripts: [independent-plan-review/](independent-plan-review/README.md).

## The rule, derived apart

The walk tests each state once and ends at the first one that passes. So at most one state passes, and it is the last. The ranking uses `sqrt(s'A+s)` with `A` weighted by `q(1-q)` at the initial fit. The tests use `s'G+s` or the covariance of the per-unit scores. The two orders agree only when `q(1-q)` is near constant over the cells, so a cell with a pilot risk far below the others can reverse them. "Keep the state that passed, else the old minimum" is then the only choice that never reports an unsolved state after a solved one. It leaves every walk that did not pass as it is. Ranking by the test's own ratio would also keep the passing state, but it changes unsolved walks (index 65 of the plan).

## Claims checked

| claim | verdict |
| --- | --- |
| a whole fit shows the fault | right, rerun. `msm[c]` is 0.278921 after step 1 with a false warning, and 0.270329 after step 2 without one. The ratios are 5.298 and 0.963 |
| the passing state is the better one | right, and stronger than the plan says (m1) |
| the edit gives the passing prefix | right. `check.py`, `attack.py` and `newton.py` rerun with the same numbers |
| ordinary pilots do not show it | right on my inputs. 0 of 60 array fits in each of 18 settings with a mild, flat or noisy pilot, three rules and two bounds, with a fifth of them weighted and holding zero weights. A pilot of .02 in one arm-cell showed it in 6 to 19 of 60 (`arrays.py free`) |
| Newton needs no edit | supported. No ranking reversal in 43 settings of 60 free-basis array fits (three rules, clips from .9995 to .6), nor in 120 public fits with `alpha` .7 and .8. One array fit (seed 5, .8, default test) converges under `"last"` and not under `"best"`, but there the best state is the last one. `"last"` runs another solver, which takes one more step and moves the fit by 7e-11. The planned edit would not touch it (`arrays.py newton`) |
| raw columns need no edit | supported. 0 reversals in 27 settings of 60 two-arm fits (`arrays.py raw`). The opposite contract is that of `tmle3` and is pinned in `test_best_iterate.py:215-283` |
| routes | right. I found no caller that the list leaves out |
| effect modification | no reversal in 24 fits, difference and log ratio, and the edit changes none of them (`em.py`) |
| separation still fails | right (m3) |
| existing tests | with the edit in place, all 478 tests pass in `test_projection_basis.py`, `test_best_iterate.py`, `test_projection_basis_longitudinal.py`, `test_step_bound.py` and `test_stopping_rule_engines.py` |
| studies | no rerun, agreed. The change needs `step_bound=`, `iterate="best"` and coded columns together, and no registered study sets `iterate` |

## Fit with X372

The two rows do not meet in code: X374 edits `fluctuation/iterative.py`, X372 the hazard walk in `longitudinal/hazard.py`. They also agree in rule. The one-step hazard walk never accepts a rise of its norm and takes the last of ties, so its best state is its last one, and that is the state X372's two tests pass at. Both edit `longitudinal-tmle.md`, X374 near line 468 and X372 from 2055 to 2116. Whichever merges second rebases the text.

## Minors

**m1. The plan leaves out the best argument for the rule, and its headline can mislead.** `msm[c]` alone moves away from the solved fit (0.27874), from 0.003 to 0.145 standard errors. Over all three coefficients the largest distance falls from 0.707 to 0.145. In the 13 reversals among the first 60 samples of the shifted pilot, the passing state was nearer in all 13 (`roots.py`). *Give all three coefficients and the solved fit in the PR body, and assert in the test that the largest distance falls.*

**m2. No longitudinal witness is named.** `LTMLE(msm=)` shows the fault more readily: with a rough pilot, two nodes and `scaled_var`, 6 of 6 fits warn on main and differ from `"last"` by 0.013 to 0.043. With the edit none warns and all equal `"last"`. Under the default test 3 of 6 warn falsely, with moves below 1e-9. With plain mean learners 0 of 12 do (`longi.py`). *Add seed 0 under `scaled_var` as a test. It also covers a later node that starts from an earlier node's reported state.*

**m3. The control "ignoring separation" has no input that reaches it.** In the plan's fold example the ratio is 14.75, so the new branch never runs. An event-free cell at `tol=1e-3` passes the test after 89 steps and has no finite root (`separated.py 1e-3`). It must stay `separation_suspected`, and does. *Use it for that control.*

**m4. A page is missing from §7.** The `iterate` entry of `LTMLE` at `longitudinal/estimator.py:14181-14189` states the plain minimum, and users of `LTMLE(msm=)` read it. *Add it. In the technical reference, put the exception in row D5 of the table of differences from `tmle3`, which is where the departure belongs.*

**m5. The Newton sentence.** *Keep "no example found" in the row's files and out of the docs. The docs should say only that the exception belongs to the bounded walk.*

## Open question

Keep the exception to bounded walks over coded columns: agreed. Ordinary priority is right too, since no default fit changes.
