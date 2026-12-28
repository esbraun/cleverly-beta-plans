# X340: check of the independent review of the finished change

Checked: the [review](independent-review.md) of cleverly-tmle `6952f661` (PR 1329), merge base `d613cd90`, against plan rev 15.
Environment: Python 3.13, one BLAS thread. Scripts are the `finished_*` files in [evidence-review/](evidence-review/). [finished_fixes.patch](evidence-review/finished_fixes.patch) holds all fixes below and their tests. It was tried on a scratch copy and is not reviewed code.

**0 blockers, 1 major, 5 minors. All six findings are real, and none is a fault of the reach.** So the end condition of section 2a (one more confirmed blocker in the reach) is not met. The fixes change the gates of the study and a diagnostic number, so a short repeat is due before the pilot. The hold stays until then.

| finding | their rating | verdict | checked severity | new or older | must close before |
| --- | --- | --- | --- | --- | --- |
| 1 B1 does not gate its added draws alone | blocker | confirmed; at the real shares the present gate already holds them at .90 | minor | new | the pilot |
| 2 a withheld estimate of a weighted clustered fit has other plug-in numbers | blocker | confirmed; main does the same wherever its 5% line withholds | minor | older, reached by more estimates | the merge |
| 3 no gate compares the recorded pair with the decision | major | confirmed for one cell; the study as a whole catches a rule that ignores either number | minor | new | the pilot |
| 4 the pilot declares K4 with no added draw | major | confirmed; the declared gate would be red | minor | new | the pilot |
| 5 no test fails without the raw-zero reading | major | confirmed on all four test files of the change | **major** | new | the merge |
| 6 the warning rounds onto the cut | minor | confirmed | minor | new | the merge |

## 1. The added draws of B1

The contrived records pass both gates and the pilot, as reported (`finished_gate_records.py`). They assume that one shown draw in ten has a ratio of .95 or more, and that all of those cover.

What the cell really gives, from 52,000 fits on a stream of this check (`finished_cells_consistency.py`, `finished_b1_size.py`):

| draws | share | coverage |
| --- | --- | --- |
| all shown | .376 of all | .9153 |
| added (ratio under .95, reach under .65) | .935 of the shown | .9143 (Monte Carlo error .0021) |
| shown with a ratio of .95 or more | .065 of the shown | .930 |

At 30,000 draws the present gate passes only when the shown intervals cover .9073 or more. With the real shares the added ones then cover at least .9009, even if every other shown interval covers. So the sentence of section 5, that nearly all shown draws are added, is right, and the gate cannot hide what the report fears. It rests on a share that nobody checks, and the fix is one condition.

**Fix.** The gate `added` runs on B1 too, and the pilot reads the added draws of B1. **Power:** about 10,540 added draws pass with probability .993 at .9143, and .82 at two Monte Carlo errors below. The pilot reopens the plan by chance with probability .01. No new size is needed. The design test must multiply this gate in.

## 2. Plug-in numbers of a withheld estimate

Reproduced to the last digit (`finished_clusters.py`). Two things happen when an estimate is withheld on a clustered fit.

- **The multiplier** is 1.96 in place of the t quantile (2.29 here). That is the documented rule of `stamp_inference`: a withheld estimate keeps the normal reference of its diagnostic. It is no defect.
- **The standard error** is not computed on the weighted mass. It moves by .00004 of itself for the level and by .001 for the contrast. A fit with weights or clusters alone does not move.

At the bound .7, where the 5% line withholds too, main gives the same kind of numbers: .014293559, and .014308934 on the weighted mass. So the behaviour is older, and the new rule brings it to estimates that main showed. No interval that is shown changes, and no status can be wrong: a derived estimate with a withheld input is withheld. The slightly different ratio of a derived contrast was minor 1 of the [implementation review](implementation-review.md) and is stated in a docstring.

**No study reads it.** The few-cluster study counts a withheld interval as a miss and uses its own t reference. K4 has equal weights, and none of its 600 draws was withheld. Among the study modules that this change edits, one has a clustered cell (`law_c` of `longitudinal-repeated-crossfit`). It has no weights and far more than 40 clusters.

It still breaks the sentence "estimates, curves and standard errors do not change" of section 1. **Fix.** `restamp_cluster_reference` gives an estimate with this status the variance and mass that it gives a shown one, as it already does for `few_deciding_units_plugin`. The tried fix leaves plain, weighted and clustered fits, and a fit that clips nothing, bit-identical. It moves only withheld estimates of fits with both weights and clusters, main's own among them (`finished_identical.py`). The other choice is to correct the sentence and leave the code. The fix is better: it is one line, and built-in and derived contrasts then agree to 1e-10.

## 3. The recorded pair and the decision

The contrived P1 records pass every gate of P1. But a wrong rule does not get through the study:

- A rule that ignores the reach shows .83 of K4 (the gate wants .95) and .03 of B1 (it wants .15).
- A rule that ignores the ratio withholds K1, where the reach is over .65 in 18 of 20 draws.
- The retention of the observed arm in P1 gives a small reach, so its draws are shown and `withheld` is red.

In real fits of all 21 gated cells, 53,600 draws of B1, E2 and K4 among them, the recorded pair explains every decision. The gap is that S1 and P1 claim a large reach and no gate reads it, while `below_cut` exists for the ratio. **Fix.** A gate `decision` on each gated cell: no draw past both cuts is shown, and at a level with a fixed bound no other draw is withheld. A contrast can inherit its status, and `"auto"` has a second trigger, so there only the first half applies. The good records of the design test then have to agree with themselves, K4's among them.

## 4. The pilot on K4

`min(.94, nan)` is .94 in Python, so the cell is declared with no added draw. In real fits .17 of the draws are added, so this needs a broken ratio. The declared run would then be red at `added`. The cost is a wasted run and no wrong claim. **Fix.** No added draw in K4 or B1 sends the cell to the design review. A populated group under .90 still reopens the plan.

## 5. The reading of the followers with a raw 0

With this reading deleted from `_omission.py`, all tests of the four files `test_cumulative_bound_omission*.py` pass. Its effect is real. On the law of the report (`finished_zero_reading.py`, 300 draws) the rule shows 16 draws, and all of them cover. Without the reading it shows 12 more, of which 10 cover, where the unclipped fit covers all 12. The shipped code is right. It is a major because this part decides intervals, the repository asks for a nonzero witness of each such part, and test 13 of the plan lists controls for the other readings only.

**Fix.** The draw of the report as a pinned test: reach .7767 and withheld, .6308 and shown without the reading.

## 6. The warning

`bound_ratio 0.95, omission_reach 0.65` is printed for .949 and .651. A third decimal only moves the problem. **Fix.** Both numbers are rounded down: a ratio under .95 then never prints as .95, and a reach of .65 or more never prints as less. One older test pinned the rounding and reads the helper now.

## The tried patch

Each new test fails when its fix is taken out, and the three wrong pairs in the design test turn `decision` red. The test files of the change, `test_longitudinal_bounds.py` and `test_clustered_cross_fitted_ltmle.py` pass with it.

## What the report could have missed

- **Invariance** (`finished_invariance.py`): 1,872 comparisons on `LTMLE`, `SDR`, and survival by iterated means and by hazards, each plain, weighted, clustered and both. The order of the rows, the scale of the outcome and the scale of the weights move no status, and a built-in contrast equals the derived one. The largest gap in the ratio or the reach is 6e-11 with the patch.
- **The runner brief** [brief-pilot.md](brief-pilot.md) still pins `ff82e245` and 2,232 blocks. It predates S1, P1, K4 and B1, and has to be rewritten for the new commit before the pilot.
- Not checked: folds with repeats, competing risks and learned rules beyond the tests of the change.

## If the owner refuses a coverage of about .90

The reach then comes out and the ratio decides alone. Findings 1, 4 and 5 fall away with B1, K4 and the reach. Finding 3 falls away too, because `below_cut` already reads the ratio. Finding 2 stays. Of finding 6 the ratio stays. The answer is still open and this check does not take it.

## Recommendation

1. Take the six fixes. Those of 1, 3 and 4 wait for the owner's answer only if the row prefers not to do work that a no would remove.
2. Ask for one short repeat on the new commit. It reads the gates and pilot rules (1, 3, 4) and the standard error of withheld estimates (2). Findings 5 and 6 are closed by their tests.
3. Rewrite the runner brief, then run the pilot.
