# Answers to the six questions of build report 3

2027-01-01 · independent review · questions in [build-report-3.md](build-report-3.md), code read at `4faa773c`, X385's at `ce2f794c`. No answer changes an interval, a status or a line.

**1. Ratio of disjoint arms. Use overlapping policies, as built.** X352 widens a ratio only where two policies share followers, and its plan and `test_disjoint` leave two static arms out on purpose. The witness of the widening is therefore `ey1` to `ey_obs`, in both directions, with the plain log interval as the control that must fail. The interval of two static arms is X395's work and has its own tests. After the join with main, run the same witness again and add no rule here.

**2. Score assessment. Measure the bias by the formula of plan 2.2, once per arm, against the standard error of the reported estimate.** This is the same choice as for the adaptive trial, because there is no arm mean here. For a row and arm, `h` is the derivative of the estimate in the prediction of that arm, with its sign, times the observation weight:

| estimate | `h` for the two arms, before the weight |
| --- | --- |
| risk difference of a score | `_ScoreLoading.risk` |
| calibration coefficient | `sign * slopes @ inv(jacobian).T`, its column, turned back to the scale of the score as the curve is |
| paired risk difference | the two columns of `_PairLoading` |

Then `w = h(1 − g/g_b)`, with g the fitted chance of the arm before limits times the chance to be observed, and g_b the chance that targeting used. A yes/no outcome takes the larger of the two sums, any other outcome two standard deviations times `mean|w|`. The setting `truncated` no longer decides anything that is printed. It stays in the internal licence, like the other settings.

[score_bias.py](evidence/build-answers-3/score_bias.py) does this outside the library ([output](evidence/build-answers-3/score_bias.txt)), on the six-cell law of the tests with chances from 0.25 to 0.75. Limits that touch nobody, (0.2, 0.8), give exactly 0 on every estimate. With (0.3, 0.7), on the difference scale, the risk difference reads 1.06 and 1.29, the paired one 1.39 and 0.92, and the slope 1.00 and 1.08, so all three carry the mark. (Corrected on 2027-01-02: the script had left out the step back to the scale of the score and gave 0.17 and 0.18, see the [review of the join](build-review-3.md).) These two cases are the test. Setting `h` to 1, or reading the limited chance as g, must fail it. `poor_overlap` has no reading for a score: print "not checked".

**3. Dose curves. The note goes and nothing replaces it.** The mapping was wrong: this number is the degrees of freedom of the influence curve and not of a design, and clustered and replicate designs are refused here, so `few_clusters` cannot occur. The mapping is corrected.
- The interval already uses these degrees of freedom and the skewness. Its [study](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/method-evidence/dose-response-near-floor.md) covers 0.946 to 0.962 just above the floor of 60, and 0.939 or more at the two pairs with a heavy tail. A caution on a fit that covers is what this row removes.
- 250 is only the number below which the table prints the degrees of freedom in full. The table goes on doing that.
- `few_rows` by window (under 60) and, for an outcome that is not yes/no, `heavy_tail` stay. `heavy_tail` counts the rows that hold the variance, so it reads the same thing at a line where it matters.
- `result.few_rows_pairs` and the mark in the curve plot then list the pairs that carry `few_rows`, so that one name has one meaning.

Test: the pair with 186 degrees of freedom carries no caution and prints its number. The pair with 36 effective rows carries `few_rows`.

**4. Undefined reach. The withholding is right, the sentence is not.** Where no reach can be computed the ratio alone decides, as `longitudinal/_omission.py` says. Change the words in step 4, in these places, and no decision:
- `plain_reason`: "… (bound_ratio below 0.95, with an omission_reach of at least 0.65 or one that cannot be computed) …"
- `reason`, both sentences about the reach: "… and its omission_reach is at least 0.65, or cannot be computed: an upper bound clips, or the plan has a modified dose, an odds tilt, trimmed ratios or a policy whose retention is not predicted for each arm. Then the ratio decides alone."
- the same clause in `docs/technical-reference/inference.md` and in the docstrings of the status and of `omission_reach`.

An estimate that is shown and has no reach keeps "limits_bind not checked". It never gets a count of infinity. Test: the witness with the upper limit 0.95 gives the new clause in both summaries and in the refusal. The replay lists these texts as allowed changes, and a changed status still fails it.

**5. The four earlier questions are answered** in section 1 of the [first reading](build-review-2.md), and the repair at `d78172a3` has built them: R8641 goes and R6491 stays, X357's fits are right as written, each arm of the adaptive trial is read against the standard error of the difference with the pooled target not checked, and incremental mediation is counted on its exposure model. In the join the repair's version wins over the unavailable notes of this part.

**6. X385's wording. One text for differences and ratios, on one trigger.** X385's last ruling pays the whole bound for every constant level of an eligible pair, in a difference, a risk ratio and an odds ratio, also for `AdaptiveIPTW`. Its code marks such an estimate with `_restored` (`_level_loss` is set and the interval is shown), and a median over splits inherits it. So:
- `_restored`: `few_events` with count 0 and the level as its place, "Nobody among the N treated had the outcome. The interval allows for that, and it can still be too narrow." With the other value: "Everybody among the N treated had the outcome." "Treated" becomes the name of the level or the policy where that is not a treatment arm. This replaces the plain hidden-variance sentence on that estimate, so that one fact is said once.
- `_added` without a constant level: the sentence of today, that variance for unseen outcomes was added.
- a mean or a pair of static arms whose level is constant has no interval and gets no caution. Its status says why.

Build this on X385's merged code, after the join with main. If the name of the trigger changes before the merge, take the record that X385's interval reads and add no second detection. Tests: a difference and both ratios of one fit carry the same single record. Without the trigger it disappears, and with a level that has one event it gives way to the second sentence.

**7. The exported status. One public value for every shown interval.** Today `to_dict`, `to_frame`, the repr, the summaries and the assessment still export eight names for an interval that is shown: `few_cluster_plugin`, `few_cluster_estimand_plugin`, `unmeasured_estimand_plugin`, `concentrated_psu_plugin`, `sparse_arm_plugin`, `low_dose_support_plugin`, `estimated_weight_plugin` and `working_model_projection`. At 10 equal clusters an arm mean reads `few_cluster_estimand_plugin` and the difference beside it `sparse_arm_plugin`, while both carry the same caution. That is the old table of floors under another name. So:
- The public status says whether an interval is shown and, if not, why. All eight are exported as `influence_curve`. What they said is in the cautions.
- One function in the display step maps them. Every export, repr, summary, assessment and doc page reads that function. The raw attribute may keep its internal names until X414 removes them. The 20 statuses that withhold an interval keep their names and their behaviour.
- The bootstrap column of a clustered point fit gets one line for every kind of estimate: below 10 effective clusters it is a range, from 10 to 19 an interval with the caution of its estimate, from 20 plain. Ideal percentile limits cover 0.898 at 9 clusters, 0.904 at 10 and 0.929 at 20, so a line by kind reads noise. Longitudinal fits keep their line until X418.
- The refusal of the marginal sensitivity bounds (`sensitivity/marginal.py:534`, `:609`) keeps its decision here and drops the internal name from its text. X414 then removes the part of it that reads a cluster or sparse-arm status.
- The replay lists the exported status, `below_floor`, `cluster_floor` and these texts as allowed changes. Everything else stays exact.

Checked: with all 117 point floors set to 3 in memory, every estimate, interval, p-value, caution and bootstrap limit of a fit with four estimands is equal at 8, 10, 14, 25 and 39 clusters. Only the two names and the word "range" move ([floors.txt](../X414/evidence/plan-review/floors.txt)).

**8. One missing caution, found over the sweep.** The blip projections `blip_projection` and `blip_projection_censored` carry `sparse_arm_plugin` with the reason "Few rows decide this estimate" (23.6 and 8.9 rows against 24) and no caution and no note ([missing.txt](../X414/evidence/plan-review/missing.txt)). With section 7 a user would see nothing. The result type never calls the last reading, so set `few_rows` there from the same deciding rows. Call the one common reading from it. (Corrected on 2027-01-02: this answer also asked for `heavy_tail` on `dose_response`. Its outcome is yes/no, so answer 3 holds and nothing is missing there.) Test: over the sweep, every estimate with one of the eight statuses carries the caution of its line in the mapping, or a "not checked" note that names it. Delete the call for the blip and the test must fail.

Also in the join: a direct Riesz fit prints "poor_overlap not checked" once for the fit and once per arm. Once is enough.
