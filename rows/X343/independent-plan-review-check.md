# X343: check of the independent plan review

Reviewed: [plan.md](plan.md) rev 5. Review: [independent-plan-review.md](independent-plan-review.md). Checked by a session that did not write the plan, at cleverly-tmle `018cb821`, which is on main since. Scripts and a tried patch are in [evidence-review/](evidence-review/).

**No blocker. Three majors: two from the challenge, one found by this check. The competing-risk probe has the slip the review names, but no measurement in the plan has to be redone. The idea stands.**

| # | finding | verdict | reviewer | here | new or older | close before |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | the hazard rule is undefined for contrasts over causes or horizons | confirmed: a difference of two causes is never withheld | blocker | **major** | new, in the plan | code |
| 8 | a continuous dose cannot be served from the inputs the plan passes | confirmed, and the defect is there: coverage .45 | major | **major** | new, in the plan | code |
| E1 | *(this check)* the calibration slope of a score is shown as `supported` and covers 0 to .30 | | | **major** | older; the plan has no probe or study cell for it | code (the plan text), study |
| 2 | with replicate refits a contrast over causes has no record of its own | confirmed | blocker | minor | older, on main | merge |
| 3 | the competing-risk probe leaves out 686 of 853 observed outcomes | confirmed as a slip; it changes no decision | blocker | minor | new, in the probe | code |
| 4 | the score assessment gives a false reason | confirmed | major | minor | new | merge |
| 5 | "too small, never too large" is wrong for clusters | confirmed | major | minor | new, text | code |
| 6 | the variance and noise claims are too strong | confirmed as text; one test cannot pass as written | major | minor | new, text | code |
| 7 | the study's evidence and sampling rules do not line up | partly confirmed | major | minor | new, study | design review |
| 9 | two definitions of the stop rule | confirmed | minor | minor | new, text | code |

"Today" below is the interval that main shows. A coverage is a share of the shown intervals; its Monte Carlo error is at most .05 for 100 fits, .03 for 300.

## Finding 3: must the measurements be redone? No

`oth.compzone` takes the cells seen at the last node only. `cell_outcomes` also takes the rows whose event, of either cause, came earlier. On the reviewer's draw I get the same counts: 853 observed, 167 in the probe, 686 left out. The share is 0 before and after the correction.

`crcheck.py` runs the probe unchanged and then corrected, on the same fit. The probe's published numbers come back exactly.

| law, 100 draws | outcomes left out | shown today | withheld, probe | withheld, corrected | decisions changed |
| --- | --- | --- | --- | --- | --- |
| published: 2 nodes, 24 rows, risk .15, own cause at .3 | 46% | 82: 1.000 | 58: 1.000 | 58: 1.000 | 0 |
| published: 2 nodes, 40 rows, risk .2, both at .2 | 55% | 92: .957 | 59: .932 | 59: .932 | 0 |
| published: 2 nodes, 300 rows, equal risks of .05 | 18% | 100: .990 | 0 | 0 | 0 |
| published: 10 nodes, 300 rows, equal risks of .01 | 18% | 100: .990 | 1: 1.000 | 1: 1.000 | 0 |
| the reviewer's: 40 rows, risk .35 for each cause | 82% | 100: .980 | 10: 1.000 | 10: 1.000 | 0 |
| 24 rows, risk .35, own cause at .1 | 81% | 66: .985 | 55: 1.000 | 55: 1.000 | 0 |
| 24 rows, risk .3, both at .1 | 74% | 65: 1.000 | 54: 1.000 | 54: 1.000 | 0 |

- **Why nothing moves.** On these laws the leading rows decide, and the probe reads those at every node. The slip touches only the silent directions. The largest change of a share is .012, on the ten-node law, where 8 fits take the label in place of 10. The plan does not report that count.
- **What rests on the probe.** The two-cause lines of [results.md](probes/results.md) section 3, and the two-cause half of one line of the plan's cost table. No other probe has the slip: `hazone` and `sim.py` read `cell_outcomes`. The study has no competing-risk cell.
- **The other objection fails.** Under an identity link the loading of a coefficient of the first cause is exactly 0 in the block of the second, so the first cause's vector is the right one for both residuals.
- **What was never measured.** The slip does matter for an average over many cells, where the silent directions decide. No probe covered one with two causes. `contrasts.py`, 300 draws, 600 rows, three modifiers and their products:

| estimate, risks of the two causes | shown today | withheld, corrected rule | withheld with the slip |
| --- | --- | --- | --- |
| average effect, .05 and .10 | 244: .980 | 0 | 21: 1.000 |
| average mean, .05 and .10 | 271: .956 | 0 | 23: .870 |
| average effect, .03 and .20 | 144: .979 | 4: .750 | 38: .947 |
| average mean, .03 and .20 | 201: .940 | 5: .400 | 40: .850 |

The corrected rule does well there: what it keeps covers .954 to .986. **Do:** take the observed cells from `cell_outcomes` in `oth.py`, each at the node that shows it, add these four lines to the results, and name `cell_outcomes` in section 2.2.

## Finding 1: contrasts of a hazard fit

Two parts of section 2.2 fail for a contrast over causes.

- **The leading rows.** The plan reads them from the plan's weight, "the same for every cause". For the difference of the same coefficient of two causes that sum is 0 in every row, so there are no leading rows and no silent part, and nothing is ever withheld.
- **The silent part.** The quotient is not linear in the combination, so the `(k, p)` array of code row 2 cannot hold it for contrasts.

For one cause and one horizon the quotient is exact. The fix is a simplification: take $\ell = \eta/(w \max_c H)$ with the solved $\eta$, as for every other fit, and send the silent parts through the walk's own linear map ($P_t - A_t$ applied cell by cell). `contrasts.py` rebuilds $\eta$ that way to a relative $2\cdot10^{-13}$.

| law, 300 draws | contrast | shown today | withheld, plan | withheld, fix | kept, fix |
| --- | --- | --- | --- | --- | --- |
| two causes, 24 rows, risk .15, own at .3 | one cause | 238: .996 | 160: 1.000 | 161: .994 | 77: 1.000 |
| | difference | 238: .950 | **0** | 172: .936 | 66: .985 |
| | sum | 238: .945 | 177: .932 | 177: .932 | 61: .984 |
| two causes, 40 rows, risk .2, both at .2 | difference | 249: .996 | **0** | 200: .995 | 49: 1.000 |
| two causes, 40 rows, risk .25, both at .1 | difference | 180: 1.000 | **0** | 166: 1.000 | 14: 1.000 |
| two horizons, 24 rows, risk .15 at .2 | group by horizon | 166: .759 | 127: .685 | 127: .685 | 39: 1.000 |
| two horizons, 40 rows, risk .25 at .2 | group by horizon | 269: .755 | 116: .431 | 116: .431 | 153: 1.000 |

- On one cause the fix gives the plan's decision in all 609 shown fits of five hazard laws, the 12- and 20-node laws included (`solved.py`), and in all but 1 of the 745 single-cause fits with two causes.
- The predicted 0/0 at a cancelling early node did not change a decision with two horizons.
- **Why not a blocker.** No interval gets worse than today, and on the laws tried the differences that slip through cover .950 to 1.000. It is a gap in a stated claim, with a small fix. The fix also has a cost: 72% to 92% of the differences between causes are withheld although they cover. That belongs in the cost table.
- **Rounding.** In 11 of 5,100 readings a whole block had a loading of 0 up to rounding ($5\cdot10^{-17}$). The $10^{-9}$ cut must be taken against the largest loading before cancellation, not against the block's own.
- **Tests to add.** The difference of two causes with a silent group is withheld; the identity for $\eta$; two horizons with the group-by-horizon term.

## Finding 8: continuous doses, and records from different designs

**Continuous dose: confirmed.** `msm_coefficients` gets the integration grid: 128 to 140 dose nodes, none of them a row's own dose. The received dose does not index it, so code row 9 cannot build $\varphi$, and without $\varphi$ neither $\ell$ nor the silent directions exist. The plan has no probe or test of this route, and lists point `msm` as covered.

The defect is there (`dose.py`: 600 rows, a uniform dose, risk .35 against .05 in the group, 200 draws):

| group | varies | no event |
| --- | --- | --- |
| 24 rows | 144: .931 | 56: **.446** |
| 40 rows | 173: .931 | 27: **.370** |

**Do:** pass `MSMSet.observed_design` and `observed_weights` (`msm.py:1454`), which exist. Add the route to the table of section 2a, a probe and a test at a dose that is no grid node.

**Records from different designs: confirmed as text.** `derived_deciding` then reads each input by itself, as it says. Section 2a should say so for separate fits and separate blip nodes, and pin it with a test.

## E1: the score route is worse than the plan assumes

The plan leaves `assess_score()` unprobed, and the row is S2 because the bad intervals read `experimental`. For the calibration slope they read `supported`. `scorecov.py`: 24 scores near 1 and the others near 0, risks .02 and .12 by arm in the high group, .4 elsewhere, 300 draws. Main at `581e1a3a` gives the same numbers as `018cb821` at 600 rows.

| fit | no event in the high group, reads `supported` | no event, reads `experimental` | one arm without an event | both arms vary |
| --- | --- | --- | --- | --- |
| 600 rows, in sample | 63: **.286** | 1: .000 | 194: .948 | 42: 1.000 |
| 600 rows, five folds | 63: **.302** | 1: .000 | 194: .964 | 42: 1.000 |
| 2,000 rows, in sample | 32: **.000** | 18: .000 | 200: .930 | 50: 1.000 |
| 2,000 rows, five folds | 26: **.000** | 24: .000 | 200: .960 | 50: 1.000 |

The planned rule catches every silent fit and keeps every varying one. It also withholds every fit with one silent arm, as the plan says for projections. So the route needs the rule, and three things change:

- **Severity.** By the row's own criterion this is S1: a wrong interval under a `supported` label. `row.md` is changed.
- **Study.** The study has no score cell. Add one gated cell, for instance this law at 2,000 rows with five folds.
- **Step 3 of section 8** has its answer: today's calibration does not cover.

## Finding 2: replicate refits

Confirmed: with `replicate_variance="refit"` the two causes hold different design objects, `combine` gives nothing and the contrast has 0 records. The plain and the linearized fit have 1. It is on main today. The contrast then takes the worse of its inputs, which is the documented fallback and mostly cautious, on one uncommon route. Hence minor.

[shared-record.patch](evidence-review/shared-record.patch) keeps one record for all causes of a walk (one block in `_msm_estimates`). With it the contrast has its record. Every estimate, standard error, status, curve and count of six fits (plain, linearized and refit, two laws) is bit-identical (`bits.py`). The test of section 4 on refits must use a contrast of two causes and require a record; it fails without the patch.

## The other findings

- **4.** Reproduced (`score.py`): with 92 deciding rows the reason reads "fewer than 40 rows or clusters decide the estimate". The status, the missing interval and `experimental` are right, so only a sentence is false. Add a reason of its own to `SCORE_REASONS`, set by the silent share, and a test. On the log-ratio scale an all-zero high group stops earlier with a `separation_suspected` error; the score test must use the difference scale there.
- **5.** The arithmetic is right: two rows of one cluster with opposite loadings add $2-2\rho$, not 2. With both arms of a projection silent and pairs across arms, a share of .10 is really .053 at $\rho=.5$. The rule then withholds a little too much. Drop "too small, never too large" and say that the figure goes by rows.
- **6.** (a) At a node read by several horizons each cell has its own residual. With one residual a row, the group-by-horizon term gives 0.0 at node 1 in place of 16.2 (sum of squares, `nodes.py`), so the first test of section 4 must sum $\eta_{ic} r_{ic}$ over the cells. The rule itself reads outcomes and is not touched. (b) Two causes of one row have covariance $-p_1p_2$, which the sum leaves out. At the rule-of-three rate of 24 rows the figure for a sum of causes is 17% too high; at the reviewer's .35 a group is not silent. (c) $D$ is a bound on the noise by its raw fourth moment. Call it that.
- **7.** The two "either way" classes do differ. It does not weaken the evidence: for the study's model the rule withheld 0 of 168 either-way and 0 of 225 varying fits, so 0 of 393 however they are divided. The two coverage gates do not conflict, because the control ignores the new status. They need fixed samples in words: coverage on the first 10,000 fits that the new rule shows, control on the first 10,000 that main shows. Both are then exact binomials. Do the same for the decision gates, and use one definition of "either way".
- **9.** Confirmed. Section 5.2 counts labels and withholdings, section 2a (4) withholdings only. With 400 fits "above 1%" is the fifth. Keep one table; I would count withholdings, since a label removes no interval.

## Recommendation

Revise the plan (rev 6) and keep the rule, its cuts and its study. Before any code: findings 1 and 8, E1, the probe of 3, and the texts of 5, 6 and 9. In the implementation: 2 and 4. At the design review: 7.

**A repeat is due** ([early challenge](../../guide/early-challenge.md)), reading only the changes of rev 6: the fix of finding 1 changes the definition of the rule and what is withheld, and finding 8 and E1 change the scope and the study. The shared helpers (code rows 1 and 13) need not wait for it.

No blocker, so no hold.

**Not checked.** Several horizons and two causes together, replicate weights on the new contrasts, a weighted or confounded continuous dose, a score assessment with clusters, and the census of registered studies.

## Remediation in plan rev 6

| finding | answer |
| --- | --- |
| 1 | adopted. $\ell$ is the solved loading over $w\max H$, and the silent parts go through the walk's own linear map (2.2). The probes use it (`probes/hz.py`): no decision on the published hazard laws moved. On seven laws with two causes 1,211 of 1,253 silent differences are withheld and none of 482 varying ones. Study cell `hazard_causes`, three tests, the cost in section 1 |
| 8 | adopted. The record reads `observed_design` and `observed_weights` (code row 9). Probed: 283 of 283 silent fits withheld, 0 of 717 varying. Study cell `continuous_dose` and a test. Contrasts from different designs are named as outside the rule, with a test |
| E1 | adopted. Probed with the rule: every fit without an event is withheld and no varying one. Study cell `score_slope` at 2,000 rows with five folds, tests, S1 |
| 2 | adopted: code row 14 with the tried patch, and a test on a contrast of two causes |
| 3 | adopted: the probe reads `cell_outcomes`, which 2.2 names. The averages with two causes are in the results |
| 4 | adopted: a reason of its own in `SCORE_REASONS` (code row 10), tests, and the log-ratio case |
| 5 | adopted: the text says that the figure goes by rows and can err both ways |
| 6 | adopted: the sum test goes by cell, the covariance of two causes is named, $D$ is called a bound and its cap a choice |
| 7 | adopted: each gate has a fixed sample of its own, and one definition of "either way" serves pilot and study |
| 9 | adopted: one table in 2a (4). It counts withholdings |
