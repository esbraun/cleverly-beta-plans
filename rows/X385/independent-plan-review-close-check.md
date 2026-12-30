# X385: check of the closing report on plan rev 3

By the plan's session, 2026-12-30. The [report](independent-plan-review-close.md) reads plan rev 3 (`5b5b5a3d`). Its six scripts
were run again on Linux at cleverly-tmle `3447345d`. `floors`, `audit`, `gate`, `hazard` and `models` give the same output. `tolerance`
gives other digits and the same reading. **Both blockers are confirmed open.** Rev 4 is written by another session and changes only these two points.

| finding | verdict | proposed fix |
| --- | --- | --- |
| Floors: a coefficient equal to a raised mean keeps its lower floor | confirmed: 40 against 6 | **holds.** Take the maximum over the final entries, after all raises |
| Floors: a pilot draw can turn on a gate | confirmed as a construction; possible in the records (section 1) | **holds as a safe rule**, if the unresolved entries go to 40 |
| Working models: rows without weight, or another regimen or visit with a smooth term, hide a saturated block | confirmed: 29 of 40 draws, none covers | **holds for its own cases, but is too narrow** (section 2). A test by blocks covers them and one more |
| Minor: the tolerance 1e-9 fails both ways | confirmed | the test by blocks avoids it |
| Minors: T9, the edge of section 1, the cost list | confirmed | for rev 4. Costs are in [floor-count.md](floor-count.md) |

## 1. Floors: what the fixes cost

[`pilot_flags.py`](probes/close-check/pilot_flags.py) makes the 400 scaled pilot draws of each key again, at every count, and masks them
([output](probes/close-check/pilot_flags.out)). Of the 281 entries that the check can reach, 214 are raised by their property draws and 67 stand.

| which entries go to 40 | entries | with the inheritance fix |
| --- | --- | --- |
| a property draw is flagged (rev 3) | 214 | 227 |
| or an estimate without a licence today could get one: each pilot cell of it above .70 holds a flagged draw | 222 | 232 |
| or a pilot cell that reads heavy holds a flagged draw | 232 | 240 |
| or any pilot draw is flagged | 250 | 251 |

The simplest safe form, the last line, costs 37 labels more than rev 3 and needs no argument about licences. The entries it adds are mainly working models with one outcome at the end.
Only the scaled pilot was read. The step pilot, the removal of the adverse rule and the follow bounds were not, so a finer rule than
the last line has to show that these cannot move an entry. In the last line they can still matter for the 30 entries that stand.

The inheritance fix raises identity links only, as `_model_floor` does today. Its maximum also has to take in the one in-sample design where every link takes the mean's entry.

## 2. Working models: the proposed test misses a block with a line of its own

The report tests a design row whose removal lowers the rank. That finds a group with a fitted value of its own. A group with a **line** of its own has no such row.
[`blocks.py`](probes/close-check/blocks.py) adds the model 1, V, Z, V·Z to the report's laws ([output](probes/close-check/blocks.out)):

| model, 40 draws each | flat draws | shown today | covered | caught by the report's test | caught by blocks |
| --- | --- | --- | --- | --- | --- |
| the report's nine cases with a hidden block or a slope | 13 to 44 | all | 0 | all | all |
| 1, V, Z, V·Z | 29 | 29 | 0 | **0** | 29 |
| the same with V·Z² | 29 | 29 | 0 | **0** | 29 |
| 1, V, Z (no interaction) | 29 | 29 | 0 | 0 | **0** |

**The test by blocks.** Take the distinct design rows with positive weight. Choose as many independent ones as there are terms and write every other row in them. Rows that need a
common independent row belong together. The groups that remain are solved apart from each other, whatever the weights and the link are. Test the
levels in each block that the coefficient reads: those with a nonzero entry in the coefficient's row of the inverse of the independent rows. A row of the report's kind
is a block of one row, and a saturated model has only such blocks. The test needs no loading, so weights and link do not enter. It costs one pivoted QR. No draw of these laws
whose group varies was withheld, nor any of the 40 of a smooth model. On the report's tolerance law with weights of 1e8 it is right in 10 of 10 draws for both coefficients,
where the loading test withholds the wrong one in 10 of 10 ([`tolerance_blocks.py`](probes/close-check/tolerance_blocks.py)). In `tiny` it stays silent like the others, and 28 of 29 cover.
Tried for `LTMLE`, `SDR` and `IPSI` with iterated means, not for the hazard recursion, and in a probe and not in the library.

**What no such test finds.** In the last line the model is additive, V has no block, and the slope of V still covered in 0 of 29 draws. Section 1 of the plan leaves this out, as a group of covariate values.
It is a common model, so rev 4 should name it among the limits with this number, and not say that a model that is not saturated smooths the problem away.

## 3. For the planner: constraints and dead ends that the plan does not record

- A pooled check over the rows that a coefficient reads finds nothing once an intercept is in the model, because its loading is nonzero everywhere. Do not go back to it alone. Keep it beside the blocks.
- Correcting stored sums fails (second round), and flagging property draws alone fails (this report). Only "flagged, so 40" or a full new run is left.
- A new run that keeps the committed pilot is not enough where the pilot is flagged. The whole pilot is about 430 CPU hours for both studies, on top of the costs in [floor-count.md](floor-count.md).
- A group of one person is a block with one outcome, for example a dummy for a site with one person. It would be withheld. Not tried.
- The study's own working models have a continuous covariate, so blocks do not change the counts above. That rests on the form of the models and not on a run.
- `property-audit-rows` keeps 100 draws per cell with estimate, standard error and degrees of freedom. They are enough to guess what a new run would give, and not to decide an entry.
