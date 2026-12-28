# X343 independent review of the finished change: check

Checked 2026-12-28. The [report](independent-review.md) read cleverly-tmle `440a2eeb` against `f51e492a`. During the check the row pushed a repair, `6ad822cd`, which is judged in section 2. **After the check: 0 blockers, 1 major, 7 minors.** All eight findings are factually right. The repair closes the major. It changes which intervals show, so the reviewer reads that change once more ([early challenge](../../guide/early-challenge.md)), and the hold stays until then.

| finding | reported | checked | new or on main | must close before | at `6ad822cd` |
| --- | --- | --- | --- | --- | --- |
| B1, a silent cell cancels its own evidence | blocker | **major** | the interval is on main, bit for bit; the netting is new | the study | closed, with two texts to add |
| M1, a contrast keeps a label that its own share clears | major | minor | the label is new, the convention is main's | the merge | documented; keep |
| M2, the intercept gate counts two populations | major | minor | new | the study | closed |
| M3, three gates pass on a short sample | major | minor | new | the study | closed |
| m1, the band message | minor | minor | new | the merge | closed |
| m2, storage above the stated maximum | minor | minor | new | the merge | closed |
| m3, the size of a top group has no boundary test | minor | minor | new | the merge | closed |
| m4, descriptions | minor | minor | new | the merge | closed |

## 1. The findings

### B1

**Reproduced.** 1,000 samples of the review's law, and 4,000 more under other nettings, gave the same picture. The scripts are `evidence-review/net_cost.py` and `net_variants.py`.

1. *How often.* A sample is silent with probability (149/150)^150 = .367. It was in 1,492 of 4,000 (.373). No interval of a silent sample covers, and all others do, so the coverage is .627 (Monte Carlo error .008).
2. *Main.* The same. On 1,000 samples the estimate, the standard error, both limits and the status equal main's to the bit, and main shows all 1,000. The rule does not make this fit worse. It fails to help.
3. *Why.* Without the netting the silent share is .20 and the interval is withheld. The rows whose silence is in question are part of the leading set that varies, and the distance between their cell and the next one is read as noise.

**Severity: major.** The rule misses, on one node and with the silent rows found, the defect that it is for. No interval gets worse than on main, which is how the [third check](independent-plan-review-3-check.md) rated the same kind of miss. It needs outcomes whose noise inside a cell is small against the distance between cells. With the other costs spread by a fifth of their mean it is the same (0 of 407 silent samples withheld), and with 24 rows a cell and a spread of half the mean 268 of 334 stayed shown. So the law is not a freak.

### M1

**Reproduced**: a + 0 V, a + .1 V and a + .25 V carry the label at shares of 0, .0005 and .003. Main has the same convention for its label of few rows: with 30 rows in the group, the contrast a + 0 V keeps `sparse_arm_plugin` although its own rows are many. The interval, its limits and the estimate do not change, and the label errs to the careful side.

**Severity: minor. Keep the behaviour.** To change it for this label alone would give two rules for one status. To change it for both is a change of main's labels, outside this row. The sentence that `6ad822cd` adds to `inference.md` is the right answer. A row for both labels can be opened if the owner wants contrasts to clear them.

### M2 and M3

**M2 is right, and errs to the strict side.** The numerator counts attempts that the denominator leaves out, so the gate can fail a good rule where a matched count would pass it. `6ad822cd` reads one fit for each replicate, which also fixes the sample size.

**M3 is right for `gates.csv` and not for the verdict.** The table passes 9,460 of 9,999. But the study declares its gates with `unaccountable_clause`, under which a gated row that lost a replicate is red at any bound (`working_model_few_events_properties.py`, `PROPERTY_RULES`). So no cell could be published green on a short sample. The table should still not say that it passed. Read in the code, not run. Fixed for all four gates, with a test.

### The minors

- **m1** reproduced: the message names point 2 and is silent on point 1.
- **m2** reproduced: 4,081 numbers against 3,600.
- **m3** reproduced: with four rows in place of three, all 40 tests of `test_silent_outcomes.py` pass at `440a2eeb`.
- **m4** right on each line by reading.

## 2. The repair at `6ad822cd`

What chance explains is read twice, from the outcomes about their mean and from the residuals, and the smaller one counts. So it can only withhold more than before, never less.

**It closes B1.** 1,000 samples a law. "Silent" samples have no cost in the treated group; none of their intervals covers. No sample with a cost was withheld on any law.

| law | silent | silent and shown, before | now | with no netting | covers, shown now |
| --- | --- | --- | --- | --- | --- |
| the review's | 407 | 407 | 0 | 0 | 1.000 |
| cells drawn at random | 366 | 366 | 0 | 0 | 1.000 |
| cost probability .02 | 57 | 57 | 0 | 0 | .999 |
| other costs spread by .2 of their mean | 407 | 407 | 0 | 0 | 1.000 |
| the untreated at two levels, .1 and .5 | 407 | 407 | 0 | 0 | 1.000 |
| other costs follow a covariate | 407 | 407 | 0 | 0 | 1.000 |
| the review's, 24 rows a cell | 334 | 334 | 0 | 0 | 1.000 |
| spread .5, 24 rows | 334 | 268 | 1 | 0 | .997 |
| two levels, 24 rows | 334 | 334 | 0 | 0 | 1.000 |
| a covariate, 24 rows | 334 | 334 | 71 | 51 | .902 |
| **spread .5** | 407 | 407 | **407** | 407 | .593 |
| **spread 1, exponential** | 397 | 397 | **397** | 397 | .603 |

The other repair, which takes the silent part out of the leading set, was tried too. It misses all 407 with the untreated at two levels, so the residuals are the better choice. Both together gain nothing that matters.

**The registered cells stay as they are.** Each fit below was read under both nettings (`evidence-review/net_cells.py`): the first attempts of the pilot stream in all 28 cells of the new study, and of the declared stream in five cells of `projection-thin-cells`. The counts are of intervals that the older count of deciding rows would show. No interval comes back anywhere, and no fit whose deciding rows vary is withheld in a cell with a decision gate.

| cell | fits | withheld before | now | with no netting |
| --- | --- | --- | --- | --- |
| `rows_hazard`, A V | 600 | 55 | 56 | 63 |
| `rows_competing`, A V of cause 1; of cause 2 | 400 | 40; 48 | 42; 48 | 55; 79 |
| `rows_binary`, V | 400 | 1 | 2 | 2 |
| `packed_ratio`, `dense_hazard` | 400 each | 0 | 0 | 0 |
| `loss_terms` (limit 12%), d; first modifier | 1,000; 946 | 41; 51 | 44; 51 | 99; 97 |
| `loss_nodes` (limit 10%), V | 400 | 14 | 15 | 291 |
| `loss_confounded` (limit 1%), both | 500 | 0 | 0 | 0 |
| `hazard_causes`, silent fits | 174 | 168 | 169 | 173 |
| `average`, the intercept | 228 | 2 | 3 | 7 |
| `hazard_140`, A V | 400 | 1 | 1 | 1 |
| `competing_200`, all | 200 | 0 | 0 | 0 |
| the other 21 cells of the new study | 400 to 500 each | | no change | |

- The two samples of `rows_binary` are withheld on main already, as `constant_arm_cell_plugin`, so nothing changes for a user and the census of plan 5.2 stands.
- `rows_hazard` and `rows_competing` were declared to read red. They still do, by one or two intervals in 400 to 600 more.
- The last column shows why the netting has to stay: without it `loss_nodes` loses 73% of its intervals.
- The pilot counts in the design module come from the old netting. The changes are a few in 1,000 and no gate comes near its limit, but the counts of `loss_terms`, `loss_nodes` and `hazard_causes` should be read again before the declaration.

**Its tests hold it.** Of the 46 tests run on each mutant, 2 fail with the first reading alone and 14 with the second alone. The two rule modules pass (162 tests), and so does the design module (60). Estimate, standard error and limits equal main's to the bit on 1,000 fits of the review's law.

### Is the limit that stays acceptable?

Yes. It is not B1. The row reports 10 of 60 silent samples shown when the other costs follow a covariate closely, at shares of .07 to .10. Here it is 71 of 334 with 24 rows a cell, and 51 of those stay with no netting at all. So the netting is not the cause. The cause is the size that the rule gives a silent group: at most the residual variance of the other rows. A cost that nobody has seen can be any size, and no reading of the data bounds it.

The last two lines of the table show the same limit on plainer data, and larger. When the other costs vary by half their mean, every silent sample stays shown at a share near .03, and none of those intervals covers. Main shows them too, with no label. Now 407 of 407 carry the label at a spread of .5, and 352 of 397 at a spread of 1.

It is acceptable only when the reader is told, and two texts still say too little:

1. **The label.** `CONSTANT_OUTCOME_REASON` and `vocabulary.CONSTANT_OUTCOME` say that the interval "can be slightly too short". On these laws it never covers when the group is silent. Add: "It can be far too short when that group could have had a value far from all the others, such as one very large cost."
2. **"Known misses"** in `inference.md` does not list it. The new sentence stands under the formula, where a user does not look for a miss. Add the case with its numbers: 150 rows a cell, a cost of 150 times the usual one with probability 1/150, other costs that vary by half their mean. All intervals of the 407 samples without that cost show, and none covers.

### What the repair costs

A group that cannot have the outcome loses its interval on the same data. With costs of exactly 0 in one of four cells by design, the old rule withheld none of 1,000 intervals. The new one withholds all 1,000 with 150 rows a cell, and 996 with 24. They covered .935 and .948. This is the trade that the plan makes for every silent group. The sentence on structural zeros in "What it costs" speaks of 24 rows among 600. It should say that this also happens with 150 rows a cell when the other outcomes vary little.

## 3. Recommendation

1. Take `6ad822cd` as the repair, and add the two texts and the cost above. They change no number.
2. The reviewer reads the netting of `6ad822cd` once, and nothing else. This is due because the repair changes which intervals show. The study starts after that, because its gates read the rule.
3. Keep the label of M1 as it is.

No decision for the owner of the project follows from this check.
