# X399: independent review of plan rev 1

2027-01-01. **Verdict: amend, then implement. The amendment needs one more reading, because the rule changes.** Plan at plans `fd1ea8e1`. Code read and run at cleverly-tmle main `ab7b9df6`.

**1 blocker, 2 majors, 5 minors.** The rule is right for the PAR. For the PAF it brings back intervals that are wrong, and the study has no cell that would show it. A tested repair is in B1. Do not launch the study yet.

Scripts: [cover.py](independent-plan-review/cover.py) (laws and scoring), [fix.py](independent-plan-review/fix.py) (the repair), [untilted.py](independent-plan-review/untilted.py). They use their own seeds and none of the study's. "Restored" means the fits that main withholds today.

## Claims checked

| claim | verdict |
| --- | --- |
| the movement from the observed endpoint: q p + (1 − p) expit(logit q + (1 − 2v) t) | right, derived apart. An empty cut gives 1 |
| the curve and the quadratic remainder | right |
| `observed_variance` already returns the larger of both reaches, with one credit | right (`_hidden.py:519-573`) |
| the addition never lowers a bound | right |
| fold evaluation, clusters, replicates and t references do not reach the rule | right for the routes named. The tilted record is built only for a binary outcome (`_tilt_targeting.py:776`) |
| 3,724 of 4,000 for a lower limit of .92 | right: .92003 at 3,724 and .91976 at 3,723 |
| the slope control fails in `few` | right: slope-only PAR covers .905 in 2,000 fits, and a pass then has probability 3e-9 |
| the PAF keeps its delta slopes, and the study decides | **wrong for the PAF** (B1, M1) |

## Blocker

**B1. The restored PAF intervals can be badly wrong.** The movement of the mean is exact, but it goes through the ratio 1 − B/O by its slopes. The movement can be large, so the slopes fail. The worst case puts the few responders in the reference arm, where B and O move together. The plan tried them only in the treated arm.

Law `ref_p2`: n 2,000, P(W=1) .25, treatment .4, response .9 except .007 for A=0, W=1. Risks are .05, .22 (A=0) and .10, .10 (A=1), with tilt 2. 2,000 fits per law under the plan's rule:

| law | restored | restored PAF covers, plan | all PAF, plan | restored PAF covers, repair | all PAF, repair |
| --- | ---: | ---: | ---: | ---: | ---: |
| `ref_p2`, few in the reference arm | 19% | **.451** | **.893** | 1.000 | .999 |
| `ratio_p2`, few in the stratum with most events | 19% | .876 | .921 | .984 | .936 |
| `ratio_p1`, the same at tilt 1 | 25% | .895 | .931 | .974 | .948 |
| `ratio_m1`, the same at tilt −1 | 56% | 1.000 | .816 | 1.000 | .932 |
| `few`, the plan's cell | 21% | .986 | .968 | .990 | .966 |

The repair columns have 1,000 fits. Main shows no interval for the restored fits, so each miss there is new. In `ratio_m1` the misses are in intervals that main already shows, and the repair helps them too.

*Smallest repair tried* (`ratio_reach` in fix.py). For the PAF, on the same cuts and with the same q, move B and O together: each by its own mass times the exact movement, up when the cut shows only 0, down when it shows only 1, and both ways when it is empty. Take |B'/O' − B/O| as a third reach beside the slope and the exact mean movement, before the credit. The PAR does not change. Against the slope-only interval the mean PAF length is 1.00 to 1.07 times in `few`, `ordinary`, `two_p2`, `smooth` and `pm_p2` (300 to 1,000 fits). The plan's rule gives 1.00 to 1.01 in the three of those where I ran it.

*To settle in the amendment.* A downward move can take O to 0 or below, and then the ratio has no finite bound. fix.py adds nothing for that cut and keeps the other two reaches. All 55 such fits in 400 of `ratio_m1` and 48 in 300 of `few_m2` covered. Define this case in the plan. Replacing the fitted contribution of the cut by its value at the endpoint may avoid it.

The plan's other route, to restore the PAR alone, is also safe. The repair is better: it is small, and it restores both.

## Majors

**M1. The study cannot see B1.** It gates coverage over all fits, in cells whose few responders are in the treated arm. Under the plan's rule `few` passes its PAF gate (.968) although the rule is wrong. Amend as follows:

1. Add `ref_p2` as a gated cell for both targets. Rev 1's rule for the PAF is its control and must fail the same gate. At .893 it passes with probability 1e-16.
2. Store for each fit whether the old 10% test would have withheld it. In `few` and `ref_p2` gate coverage among those fits too, with the same lower 99% limit of .92. About 800 of 4,000 are expected, and at 800 the gate needs 756. At .985 that passes almost surely, and at .451 never.
3. Report length and coverage by what the few responders show (none, all 0, all 1, mixed). Coverage alone says little here: in `few` the median PAR interval has length .75 and the median PAF interval 12.6.

The cost rises from about .6 to about .8 CPU-hours.

**M2. The outcome of `multi` is known before the run, and it would stop the release for something X399 does not cause.** The plan escalates any miss below .90 before shipping. In 2,000 fits of `multi` the PAR covers **.879** under the plan's rule, against .876 among the intervals main shows today. The misses come from fits with mixed responders, which cover .789 (1,137 fits). Fits with one outcome value or none cover .98 to 1.00. Two things are mixed up in the cell:

- Its response model is wrong. W has levels 0, 1, 2 and enters as a number, so a logistic model cannot fit .9, .01, .01.
- The depth-three tree costs coverage. With indicators for W it still covers .888 (1,000 fits), and with a logistic outcome model in its place .918 (600 fits).

Use indicators for W. Add the same cell with the logistic outcome model, so that a learner miss can be told from a defect (guide/studies.md, "Nuisances in estimator studies"). Declare before the run that `multi` is descriptive, what it is expected to show, and that mixed responders are a limit the docs state. Apply the stop rule to the restored fits. In `multi` their PAR covers .907 (215 fits), so give that reading with its interval.

## Minors

1. **Lengths of intervals shown today.** The change also widens limits that main shows, by up to 10% in standard error and more for the PAF under B1. Say so in §1, the docs and the PR body.
2. **The explanation disappears.** The summary's "Missing limits" line is now the only notice of few responders. The PAR then reads `targeted`. State the limit for mixed responders in the docs, as §7 plans, and name it in the `missingness_tilt` docstring, which still describes the 10% rule (`missingness.py:545-548`).
3. **One return value.** `observed_variance` need not return a pair once the 10% test is gone. Return the bound, and compute the slope-only control in the study and the tests.
4. **Tests.** Add a reference-arm witness for B1 that fails with the delta slopes, and the case O' ≤ 0. Check the ratio reach under zero weights, a changed weight unit and reversed rows.
5. **Rule without the slope: not in this row.** The slope reach can exceed any possible change. Without it the median PAR interval in `few` falls from about .8 to .19 at the same coverage (.977, 600 fits). In `multi` coverage falls (.844 against .876 on the same 500 fits). It changes intervals shown today, so it is its own row, X425.

## Found on the way

The fit's own PAF, with no tilt, has the same fault on main. In `few` it is labelled `supported` and covers **.909** (2,999 fits, exact 99% interval about .894 to .922). With the ratio reach at tilt 0 it covers .990 (1,200 fits). This is X424. X399 should write the ratio reach so that X424 can use it.

## The plan's questions

- Endpoint or fitted start? Endpoint, with the slope kept in this row.
- Expand to mixed outcomes? No.
- Treat the PAF as fully nonlinear? Yes, as in B1.
