# X392 independent review of plan Rev 1

**Verdict: amend, then implement.** 0 blockers, 1 major, 5 minors. The amendment is text only. No rule, study size or test has to change, so it needs no second reading.

Read: plan at plans commit `14801888`, library at cleverly-tmle main `65054849` (the plan was written at `f692d5fe`).
Scripts and outputs: [independent-plan-review/](independent-plan-review). Run them from the plans checkout, with cleverly-tmle beside it and that folder on the Python path. They patch the installed library in memory and compare main with the plan on the same draw.

## What I checked

| claim | result |
| --- | --- |
| The derivative | Derived first, then compared. The score of row i at the target is `X[(d_t+d_r)e - d_t]`, so its derivative is `XX'e(1-e)(d_t+d_r)`. With known probabilities the mean of `d_a` given W is the true arm mean for any outcome regression. The plan's matrix, influence curve and "no first-order term" are right. |
| It repairs the defect | Six-point law of the scope, own seeds, 300 draws, shown slopes of the projection. Coverage at 2,000 rows .725 to .912, at 6,000 rows .785 to .937. SE over true spread .66 to 1.05 and 1.08. |
| It matters outside that law | Smooth bell-shaped risks with an ordinary main-effects logistic fit (`wrongq` in `laws.py`), 400 draws. Projection slope coverage .854 to .954 at 200 rows, .820 to .943 at 600. So the repair is worth making. |
| It does no harm elsewhere | Seven designs, 200 and 600 rows, both routes: ordinary, few events, varying probabilities, skewed score, weights with zeros, clusters, wrong regressions. Where today's intervals are too long, coverage comes down towards .95 (largest falls .958 to .930 and .972 to .945, with .925 and .932 for the true matrix). The one low cell that falls is varying probabilities at 200 rows, projection slope, .922 to .897, with .890 for the true matrix. |
| Points stay | Equal on every draw replayed from the study. |
| Units | Score times .001, times 10,000 and plus 100, outcome times .001 and 1,000. The SE scales as it should. Remaining differences come from the penalized learner, and are on main too. |
| Hard inputs | An arm of one value stays withheld. A constant outcome and one dominant weight are refused as today. Six clusters and 80% zero weights work. |
| `ep_assessment`, which the plan could not open | Both tables read here. 7,200 primary rows, all `cate_projection` on the difference scale. 2,300 property rows of EP curves on the difference scale (`ep_assessment.py:116`). No log ratio, no declared probabilities. The study **stands**. |
| Exposed cells of `few_cluster_point_estimands` | 252, all passing today, nearest lower bound .9206 against .90. Agrees with the plan. |

## The blending rule

**It is sound, and almost never used.** It fired in 1 of 11,099 fits of my designs. It uses only row weights and the smallest eigenvalue, no interval, guard or label.

**Was it set before its test draws? Not provably, and it does not matter.** All first files came in one commit (`80c08532`). `early.md` says that the signed matrix was tried first and failed on 2 of 150 draws of 40 rows, and the blend was then tried on the same draws. That run is no independent test of it. The rule has no constant that was tuned, however: the floor is the norm of the weights and the steps are halves. My draws are new, and it behaves the same on them.

**A simpler form does not do better.** Inverse-probability totals `Y/g` are never negative, and gave the same coverage and noise. They still need a floor when few events carry the matrix, and it fired on the same draw. Keep the plan's form.

## The rerun

**The rerun is needed.** I first expected that a note in `recorded-before.md` would do. The replay says otherwise. 300 registered draws per law and count (100 to 399), both known fits, `W1` coefficient:

| clusters | fit | coverage today | with the plan | change (simulation error) |
| --- | --- | --- | --- | --- |
| 9 | in sample | .9486 | .9395 | -.0090 (.0028) |
| 9 | stacked | .9538 | .9438 | -.0100 (.0033) |
| 10 | in sample | .9633 | .9557 | -.0076 (.0026) |
| 10 | stacked | .9619 | .9571 | -.0048 (.0029) |

The shipped entries are 9 and 10. The weakest cell (`unequal_share`, 9 clusters, stacked) moves by -.030 (.014), which takes its committed lower bound from .939 to about .909 against the gate of .90. This is comparable to the margin, which is the second reason of "When a study reruns". From 15 clusters on, 80 draws per law show a largest change of -.008 (.003), at 39, well inside the margins.

**The size is right, not too large.** The shipped entries need only the known fits at 9 clusters and up. The complete keys cost 27 expected CPU-hours, keep the paired estimated fits and leave one clean ladder. I would not cut them.

## Findings

**M1 (major). The stated cost holds for one design only.** The plan, the row's log and the text for users say "5 of 703". On the scope's own law, which the scope names as the one to judge the repair on, about one shown interval in five goes at 120 rows.

| design | shown today | lost | gained | lost / gained with the true matrix |
| --- | --- | --- | --- | --- |
| my seven designs, 200 and 600 rows | 21,980 | 13 | 3 | 19 / 38 |
| of these, few events at 200 rows | 1,371 | 10 | 3 | 15 / 34 |
| scope's law, 120 rows | 387 | 74 | 31 | 27 / 35 |
| scope's law, 600 rows, logistic learner | 211 | 5 | 0 | 0 / 3 |

The plan's own `probes/paired.txt` has it too: 43 of 195 at 120 rows. It is not caused by the artificial regressions: with a logistic learner 34 of 193 go. That law has almost no events at one end of the score in one arm. All lost intervals contained the truth there, so what goes is not mostly wrong intervals. The true matrix loses fewer, so part of the loss is noise in the new matrix.
*Fix:* give both figures in section 1, in `row.md` and in the text for users. For the latter: "In most designs almost none is lost. When one arm has hardly any events at one end of the score, about one in five disappeared at 120 rows and one in forty at 600." I still recommend the change: the alternative is coverage of .73 to .85 with no warning. The owner should see the second figure, because the decision was made on the first.

**m1. Section 5 expects no new calibration reds.** Declare the expected fall of the table above before the run, and that a red at 9 or 10 clusters raises the entry by the existing rule. The laws' limits differ by at most 3%, so the fall is noise of the new matrix with few clusters, not the defect being repaired.

**m2. Say in section 7 that coverage of slopes falls by .5 to 1 point at 9 and 10 clusters.** I tried a milder form, which starts the blend at one less the norm of the cluster masses. It recovers less than half (-.0052 and -.0038 at 9 clusters, -.0052 and -.0043 at 10). Not worth another rule.

**m3. `ep_assessment` can be closed** with the row in the table above.

**m4. Line numbers.** `influence.py` and `tmle.py` moved on main. The code named by the plan has not changed. The builder should go by function name, after PR 1382.

**m5. Section 2a, blending.** Say that the 40-row draws led to the rule, and cite the new draws here as its test.

## Limits of this review

I replayed 15 clusters and up with 80 draws per law, and counts below 9 not at all. `projection_thin_cells` I judged from the plan's 400 pairs. I did not repeat the plan's 35 route probes. The build review should test them on the real plumbing.
