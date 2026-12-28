# X334 plan review, second pass

Date: 2026-12-28

Reviewed: [plan.md](plan.md) rev 2 at plans commit `fe03c48988ee436eee873d837d8ad3576a38a3be`, against cleverly-tmle `0c2e4d0b`. Only the changes since rev 1, and the sections they touch, were reviewed.

**Verdict: revise the plan before implementation starts.** There is one blocker. The new label does not mark the fits whose interval fails. Nine of the ten earlier findings are closed, and finding 1 is not. There are also three minors and one nit. The rule itself, the live choice, and the other new study cells hold.

The commands use `P=/home/user/cleverly-tmle/.venv/bin/python` and run from `/tmp/x334-review2/`, which holds copies of the plan's evidence scripts and the scripts of this review. "New rule" is the skew-widened t above r of .3. "Unmarked" means that the df of the difference's curve is 20 or more, so the plan's label is off.

## Blocker

### 1. The label is off on the fits that fail

**Severity:** blocker. The claim "the df of the difference's curve marks the failures" is false, and the `sparse_pair` gate can pass without it.

**Cause.** Section 2a.3 names it: the misses come from samples in which one side of S has no event, so the curve hides that side's variance. The df is read from the same curve, so it cannot see the hidden side either. When the other side holds many events, the curve looks smooth and its df is high. The library already says this about a whole arm. Its refusal for `constant_arm_cell_plugin` states that the plug-in standard error leaves the arm's variance out, "and no degrees-of-freedom rule can detect it".

**Why the plan did not see it.** [floor.py](evidence/floor.py) uses treatment chances of .3 to .7 only, so both sides of S are sparse together. It also judges the label by law ("most fits are marked") and not by fit. At a law where one side has 1.5 to 2 expected events, that side has none in 14% to 22% of samples. Those samples hold nearly all the misses and are the unmarked ones, while the median fit is marked.

**Package fits.** `$P pkg.py 1000` compares "treat all" with "treat all except in S", in sample, with an estimated mechanism and a risk of .20 outside S. There are 1,000 fits a law, and every one reads `supported` today.

| rows, share in S, treated | risks in S, treated and untreated | expected events in S | new rule | MOVER (today) | unmarked fits | coverage of the unmarked fits | coverage of the marked fits |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 20,000, .10, .05 | .02 and .02 | 2 and 38 | .886 | .991 | .112 | **.000** | .998 |
| 20,000, .05, .10 | .02 and .05 | 2 and 45 | .897 | .977 | .127 | **.197** | .999 |
| 6,000, .10, .10 | .03 and .05 | 1.8 and 27 | .861 | .989 | .150 | **.073** | 1.000 |

The third law gives the same numbers when the outcome model has no interaction. In all three, every unmarked fit had no event on one side of S. The label therefore warns about the good intervals and stays silent on the bad ones. With 200,000 numpy draws a law (`$P misc.py`), 98% to 99% of the misses at these laws are unmarked.

`$P mine.py` runs 2,510 laws with r above .3, treatment chances of .02 to .3 and 10,000 draws each. The new rule covers under .93 at 591 of them. None has most fits unmarked, so the plan's own criterion reports success. Yet the unmarked fits cover 0% at many of these laws, and at the worst ones they are over 40% of all fits.

**The study would not notice.** At `sparse_pair` both sides of S are sparse, only .9% of fits are unmarked, and 99% of the misses are marked (`$P misc.py`). The gate "over half the fits read `experimental`" passes there with near certainty, and says nothing about the laws above.

**This leaves finding 1 of the first review open.** The change still takes a `supported` interval from safe (.98 to .99 under MOVER) to short (.86 to .90), with no label on the fits that miss.

**A better signal is available.** Read the outcomes in the rows where the two policies differ, on each side of the treatment. `$P sig.py` compares signals over 3,490 laws with r above .3, treatment chances of .02 to .5 and 6,000 draws each. The new rule covers under .93 at 511 of them.

| label is on when | largest share of fits that miss unmarked | laws where that share is over .10 | sound laws (of 2,979) where most fits are marked |
| --- | ---: | ---: | ---: |
| df under 20 (the plan) | .459 | 337 | 568 |
| df under 20, or a side has no event | .058 | 0 | 602 |
| a side has under 3 events | .058 | 0 | 531 |
| a side has under 5 events | .058 | 0 | 935 |

Marking a side with no event costs 34 more sound laws and leaves no law where over .06 of fits miss unmarked. Among unmarked fits alone, the lowest coverage (at laws with over 5% unmarked) rises from .000 to .829, and to .894 with the count under 3, so some selection remains. A count under 3 does as well with no df at all, and marks fewer sound laws than the plan's rule.

**Fix.**

1. Add the outcome condition to the label: on either side, the rows where the two policies differ hold a single outcome value, or fewer than a chosen count of the rarer value. `constant_outcome_cells` (`influence.py`) already computes the first form for a treatment arm over a set of rows. A side with only events is the mirror case and needs the same check.
2. The estimate holds only curves, so say where the counts come from on each route. The fit knows the rows each policy follows. `contrast()`, the two-phase rebuild, the stratum embedding and tilt sensitivity need the count carried on the means, or a stated conservative answer.
3. Decide whether a side with no event at all should be withheld, as the library withholds a whole arm of that kind, and give the reason either way.
4. Widen `floor.py` to small treatment chances and judge the label by fit: the share of fits that miss and carry no label.
5. Add a study cell like the third law above. Gate the share of fits that miss while reading `supported`. Keep `sparse_pair` if wanted, but not as the only evidence for the label.
6. Add to T11 a built pair with no event on one side, many on the other and a df over 20. Correct the sentence "the label says when not to trust it" and the reason in section 3 item 6 to match.

## Minors

### 2. A bound end with its own means can raise

Section 3 item 4 lifts the check "the end must read `mover`" only for an estimate that itself reads the new rule. An estimate with r just below .3 can have an end whose own means have r above it. I put the plan's items 1 to 3 in as a patch (`$P ref.py`). With r of .28 for the estimate and .32 for the end, `interval_reference(..., components=...)` raises "components must be two bounded means whose difference is the end point; the end point reads the 'skew_t' interval with them". The means are valid, so the message is wrong. No caller in the library passes `components`, so this reaches only direct users of the public function. **Fix:** check `_difference_arms` of the end instead of its scale, say which rule such an end reads, and add the case to T5.

### 3. Spread at the level of rounding reads the new rule

Item 2 keeps MOVER only when the difference has no variance at all. A difference that is rounding noise has a tiny positive variance. `$P zero2.py` fits a tilt with odds x(1 + 1e-12) against the natural course. The variance is 5e-29, r is 1 and the df is over 2,000. The new rule gives limits near 1e-14 and p-values from .18 to .89 over four samples, with no label. MOVER gives a p-value of 1. Two known policies that agree on every row gave a variance of exactly 0 on all 12 fits tried, so the common case is covered. **Fix:** compare the difference's variance with a small multiple of the arms' variances instead of with 0, and add the case to T9.

### 4. The tail of the label's claim is not limited to what was searched

Section 2a.3 says that 20 "marks every failing law". That holds for treatment chances of .3 to .7 and a share in S of at most .2, which the plan does not say. **Fix:** state the range of each search beside its table. Finding 1 changes the numbers.

## Nit

### 5. Two sentences rest on the review instead of the plan

Section 2a.3 says "the plan review found it" and "15 of the review's 24 failing laws". The first is history, and the second cites a set of laws that the plan does not define. **Fix:** drop the first, and give the second its own count from the plan's 63 laws.

## Checks

1. **Earlier findings.** Findings 2, 3, 4, 6, 7, 8, 9 and 10 are closed in the text. Finding 5 is closed for a variance of exactly 0 (minor 3 is what is left). Finding 1 is open (blocker 1).
2. **The plan's label tables.** `floor.py` reproduces both tables: 3,117 laws, 63 failing, and 20, 6, 0, 0 and 0 of them mostly unmarked at the five floors. The numbers are right and the conclusion is not. The scratch copy uses the "spawn" context.
3. **Other sparse contrasts.** Over 1,152 laws of a tilt (`$P tilt.py`: treatment chances .05 to .5, risks from .0005 to .995, 8,000 draws each) no law covers under .93, and unmarked fits cover .899 or more. A tilt with no treated event has its interval withheld already (`$P zero2.py`). No finding for tilts. Two regimens were not simulated.
4. **Label against the code.** `experimental_for` makes a record experimental, keeps its standing conditions and carries the label into the record from before the target check. A combined record is experimental when any input is, so a band and a function of a labelled contrast follow it. The printed tables read the label. The point fit labels sparse arms after the support verdict and before the band, so the new step has a place there. No finding.
5. **A label without a status.** No test found forbids it. `tmle.py:5825` already does it for a quadrature check that depends on the data. No finding.
6. **The live choice.** The correlation reads only stored variances, so nothing recurses. A nonfinite variance keeps today's path. A prototype of items 1 to 3 agreed with its own test on all 7,800 combinations of level and null (`$P last.py`). No finding beyond minor 3.
7. **`interval_reference` below the limit.** A moved MOVER end at r of .28 keeps the estimate's half-widths to rounding (`$P last.py`). An estimate above the limit with an end below it needs item 4 as written. No finding beyond minor 2.
8. **New cells, laws and truths.** The truths of `thin_tilt`, `subset_pair` and `sparse_pair`, and the stated event counts (14, 5, and 1.5 and 1.75), are right. A rerun of `pilot_added_cells.py` with 1,000 fits a cell gives .971, .960 and .801, near the plan's .964, .957 and .80. No finding.
9. **Paired gates.** They are powered and can fail for the right reason. Over 400,000 draws (`$P paired.py`) the new rule passes both with a computed chance of 1.0000. A plain t with no skew part passes neither (.0000 each), and half the skew part passes them with chances of .864 and .283. No finding.
10. **All gates together.** `thin_tilt` is the weakest cell. At .9674 coverage its own gates pass with a chance of .991, and every other gate is over .999 by the plan's table, so a joint chance above .95 follows. The label gate counts here only as arithmetic, because of blocker 1. No finding.
11. **Red-cell reading.** The diagnosis comes first and each cell has an outcome. It needs a line for the cell that blocker 1 adds. No finding.
12. **Tests T8 to T11.** T8 and T10 can fail for the reason they name. T9 and T11 can too, and lack the cases of minor 3 and blocker 1.
13. **Wording.** Apart from the nit, the plan holds current facts and stands alone. No finding.

## Remediation, plan rev 3

| finding | answer | where in the plan |
| --- | --- | --- |
| 1 | adopted, by withholding and not by a label. The df rule is dropped. A contrast takes `constant_arm_cell_plugin` when a side of the rows that decide it shows one outcome value. Over 4,074 laws, treatment chances of .02 to .5, the samples that keep an interval cover .937 or more at every law. A count under 2, 3 or 5 selects on the outcome and does worse. `hidden_side` replaces `sparse_pair`, and its gate is by fit | 1, 2a.3, 3 item 6, T11, 5 |
| 2 | adopted | 3 item 4, T5 |
| 3 | adopted, at 1e-12 of the larger arm variance | 3 item 2, T9 |
| 4 | adopted. The range of the search stands beside its table | 2a.3 |
| 5 | adopted | 2a.3 |
