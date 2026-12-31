# X412: check of the independent plan review

## Round one

[Report](independent-plan-review.md) on rev 1. The session that wrote the plan ran all ten scripts of [evidence/review-1](evidence/review-1) at cleverly-tmle `83bee4ba`. Every output
came back the same, apart from the last digits of some floating-point numbers. **No finding is disputed and none is made smaller.**

The answer to most of them is a smaller first version. Rev 2 covers yes/no outcomes without strata, and the group rule has one step less and no list of set sizes.

| finding | verdict | what the check found | change in rev 2 |
| --- | --- | --- | --- |
| 1. The declared design is lost in a refit | confirmed, blocker | `with_treatment` drops the declaration by design (`data/causal_data.py:2441`). On the same draw the refit's probabilities vary by 0.137, and by 0 with the declaration put back. My prototype passed the probabilities in anew, so it could not show it | Each draw puts the declaration of the drawn rows back. Test 3, with a mutation. The new prototype draws from the fit's stored data object, so it uses this path |
| 2. The screen can reward a wrong table and reject a right one | confirmed, major | The binomial numbers hold. The detection count alone also accepts a table that is always low, and nothing limited false alarms | Section 5 is new: A compares the table with an independent program or an exact sum, in both directions; B counts detection, with an open region; C limits low rows on ordinary laws. The median criteria are gone, and X391 and X406 are reported and cannot stop the row |
| 3. Populations that cannot exist for bounded outcomes | confirmed, blocker | A mean of .02 with SD .2 has no distribution on [0, 1]. The prototype never ran this generator | Outcomes that are not yes/no are refused. A yes/no outcome always exists at any risk |
| 4. One treated person in a stratum stops the check | confirmed, major | Reproduced. Without strata, an arm with 1 to 4 people gives a recorded `DataError` or a withheld interval in TMLE and DR-TMLE ([run](evidence/plan-2/thin_errors.txt)) | Fits with strata are refused |
| 5. All five rows reassure at a coverage of 61% | confirmed, major | The set that matters lies between two of the doubling steps. With every set as a candidate the prototype shows a row under 90 in 12 of 12 data sets of this law (median 86), and its rows agree with the exact values within 1.3 simulation errors ([run](evidence/plan-2/exact_rows.txt)) | Every set of least likely people is a candidate. That is one rule less than rev 1 and one pass over sorted people |
| 6. Predictions that differ by fold act as a confounder | confirmed, major | All 20 cells differ, and the two averages differ by .002 | Both predictions are averaged over people with the same covariates. Test 4. The effect of copies across folds is stated as a limit |
| 7. A ratio whose truth does not exist | confirmed, major | Reproduced for the risk ratio and the odds ratio | Refused when it is the fitted population, left out and named when it is another row. Test 5 |
| 8. One arm at a time can miss a biased contrast | confirmed, major | At 10,000 rows the interval covers 0.68 (400 data sets). Moving both groups at once shows a row under 90 in 12 of 12 (median 82) | A comparison gets one group per arm, and both move at once in opposite directions. The remaining gap, cancelling within an arm, is stated |
| 9. The limits are no limits on all means | confirmed, major | A t interval of [0, 0] from two zeros. A yes/no outcome has no such case | The t limits are gone with the other outcomes. The text calls the limits a rule for picking a scenario. The table prints the plain mean risk of the group, not the one weighted by followers |
| 10. Refusals and replay at several entry points | confirmed, minor | Read each place in the code | Direct fits, contrasts made later, all classes that can be saved, frozen folds, case-control samples and weights columns are in sections 1 to 3 and test 10. Each draw has its own refit seed |
| 11. A low row can be routine for a sound interval | confirmed, minor | The prototype shows a low row in 12 of 12 data sets of this law, and in 0 of 107 data sets of nine ordinary fits with fair or good overlap | The text under the table says what a low row means. The law is in the screen, reported |
| 12. Nothing shown, counts at the edge, tolerances | confirmed, minor | | "None shown" and not 0%. A Clopper-Pearson range replaces the standard error. The 5% rule is gone: the second coverage prints whenever a draw is missing. Tests 2, 6 and 8 |

The rule changed (findings 5, 6 and 8), so the plan goes back for the second round.

## Round two

[Report](independent-plan-review-2.md) on rev 2: no blocker, 4 majors, 2 minors. All six scripts of [evidence/review-2](evidence/review-2) ran at `83bee4ba` and gave the same output, apart from last digits.
**No finding is disputed and none is made smaller.** The group rule, the five populations and the scope stay as in rev 2, apart from one more refusal.

| finding | verdict | what the check found | change in rev 3 |
| --- | --- | --- | --- |
| Major 1. "Your data do not rule out" is not true of every row | confirmed | On the challenge's data set the fitted risk .495 and the halfway risk .654 lie below the lower limit .765 | The rows are called scenarios. The printed text no longer says what the data allow. Section 0 says that fitted and halfway risks can lie outside the limits |
| Major 2. ATT or ATC with zero total weight | confirmed | The score divides by zero. The library itself shows an interval there: 0.90 and 0.92 coverage with a right outcome model, 0.65 and 0.56 with a wrong one, with a `PositivityWarning` that names 100% of the units ([run](../X419/evidence/zero_weight.txt)) | Refused, with a test of both kinds of weight. The library's part is row [X419](../X419/scope.md) |
| Major 3. Criterion A can certify a wrong group and does not see lost intervals | confirmed | Losing half of the intervals leaves the coverage of the shown ones at .95 | The second program finds the groups itself, and failed, withheld, shown and both coverages are compared. Three controls must fail. An alarm in C includes a row with under 90% shown |
| Major 4. A difference outside the chosen group stays hidden | confirmed | Coverage .674 and .765, every row above .90, in 24 of 24 samples of each law | Taken as the review proposes: printed as a limit, stated in the docs, both laws reported beside criterion B. No new move is added |
| Minor 1. Conditions of the probabilities in section 5 | confirmed | | Exact tests in A. One margin in C, so its probabilities hold for the whole criterion, and the joint probability of the seven laws is stated |
| Minor 2. Thin arms can show an interval | confirmed | My own output says so | The table of routes is corrected, and a real thin arm joins test 8 |

The review says that it would clear this form and that a comparison of the texts is enough.

## Text comparison of rev 3

It found the six changes in the plan, three gaps in section 5 and a list of wordings. All are taken in rev 4. The rule, the call and the refusals did not change.

| gap | change in rev 4 |
| --- | --- |
| Coverage among shown when nothing is shown, in criterion A | Skipped there, and the rate of shown draws decides |
| `grid.py` had an exact reference for coverage only | Failed 0, withheld 0, shown 4,000, and the coverage by an exact binomial test |
| Two descriptions of what ends the row | One repair in all. A second miss of any criterion law ends it. Reported laws never do |

While fixing the list I found that the failing laws of X391 and X406 have an outcome that is not yes/no, which this version refuses. They left the screen.
