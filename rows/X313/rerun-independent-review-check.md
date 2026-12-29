# X313: check of the independent review of the rerun's registration

Reviewed change: cleverly-tmle `ddf513c6afc` against `15be3f69926`, with [raise-rule.md](rerun-fcpe/coefficients/raise-rule.md) at `f347f129`. Review: [rerun-independent-review.md](rerun-independent-review.md). A session that wrote neither side checked its 12 findings on the row's 532 refit files and on fits of its own.

**No blocker. Two majors and two smaller corrections must close before the merge. No short reading needs more draws for its coverage.** The review is right that `B - U` tests the wrong loss, and 277 cells pass only by it. The corrected test passes the same cells: 1,718 of 1,719, and the last one waits for its 8,000 draws. The floors and the four raised entries stand.

| # | finding | their rating | verdict | severity here | new or older | must close before |
| --- | --- | --- | --- | --- | --- | --- |
| B1 | the coverage test counts withheld intervals only | blocker | confirmed; the corrected test changes no verdict | **major** | new | the merge |
| B2 | the width test can overrule the study at 8,000 draws | blocker | confirmed in the code; it changes no verdict | minor | new | the merge |
| B3 | missing cells, stale files or wrong draws are accepted | blocker | partly: a missing cell is accepted, missing draws already stop it, and the files hold the right draws | minor | new | the merge, with B1 |
| B4 | the text says that every gate passed | blocker | confirmed | **major** | new | the merge |
| M1 | the pooled pairs do not establish one cell's coverage | major | confirmed; cell-by-cell certainty is not what the ledger asks | minor, text | new | the merge, with B4 |
| M2 | the rule changed after readings were seen | major | confirmed; it matters only if the reading is called a pass of the study's gates | minor, text | new | the merge, with B4 |
| M3 | entries apply to `DRTMLE` settings that were not measured | major | confirmed for the lookup; no loss of coverage where I measured it | minor | older | not this merge |
| M4 | tests do not identify every audit row | major | confirmed as a test gap; the rows are right | minor | in part new | recommended |
| m1 | the stacked ATE range leaves out two fits | minor | confirmed: 0.897 to 0.912 | minor | older | the merge |
| m2 | 13 terminal keys | minor | confirmed: 12 | minor | older | the merge |
| m3 | nonconvergence is left out | minor | confirmed: 15 binomial and 6 multinomial | minor | older | the merge |
| m4 | a withheld primary could count as a hit | minor | true only when the estimate equals the truth exactly; no draw does | nit | older | no change needed |

---

## Which standard applies

This decides B1, B4, M1 and M2. The reading supports a row of `recorded-before.md`. It does not register a new result. `method-benchmarking.md` ("When a study reruns", "The probe") says what such a row needs:

- Fit the gated cell at both versions, on the study's own draws, "for a few hundred replicates".
- "Add the paired shift to the committed statistic."
- "Rerun when the projected value fails the study's declared reading. Otherwise the result stands."

So the test is a projection. It is not a new 99% bound for each cell. Other rows of the ledger rest on 100 to 300 paired draws. A bound for each cell would need far more: with no loss in 100 pairs, the 99% upper end of the loss is 5.2%, and the room in a `DRTMLE` cell is 2.7% to 8%.

The reading is therefore a **screen**, and the text must call it that.

## B1. The coverage test

**Confirmed. Major.** `B - U` takes only withheld intervals off the committed bound. A shown interval that stops covering costs nothing.

**The hole is real.** In one 200-draw refit I moved six of the 100 paired intervals off the truth. The shipped script still passes the cell. The patched one fails it.

**No verdict rests on it.** Two readings replace it:

- *projected*: the committed lower bound, less the net share of paired hits lost. A withheld interval is a miss on both sides.
- *own*: the exact lower bound of the new draws alone.

| cells below 8,000 draws | cells | pairs | hits lost | hits gained | lowest projected bound | projected below 0.90 | own below 0.90 | both below |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DRTMLE` | 633 | 83,300 | 111 | 132 | 0.905 | 0 | 276 | **0** |
| `TMLE` coefficients | 964 | 96,400 | 74 | 612 | 0.886 | 1 | 1 | **0** |
| learned rules | 32 | 3,200 | 0 | 98 | 0.915 | 0 | 1 | **0** |

A newly withheld interval counts as a lost hit here, so the counts differ from the page's.

- The one `TMLE` cell with a projection below 0.90 is `tmle_stacked_estimated-msm_logit-msm[W1]__unequal_informative__j15`: 7 of 100 pairs lose a hit and one gains one. Its own 1,000 draws have a lower bound of 0.926, so it passes on the better evidence.
- **How far X337 moves an interval.** I refitted 8 `DRTMLE` fits (75 cells) that include the ones with the most losses. All 75 cells give the recorded counts exactly. The shift of the error, in half-widths of the interval, has a median near 0 and a 95th percentile of 0.04 on average. Multiplied by the density of the error at the interval's end (0.22), the mean shift costs at most 0.3 points of coverage in any cell, and its 99% upper end is 0.7 points. The smallest room is 2.7 points. This assumes that the shift does not depend on where the error lies, so it supports the projection and does not replace it.

**Smallest fix**: [fix.patch](evidence-review-3/fix.patch). It replaces `B - U` with the projected bound.

## B2. The width test

**Confirmed in the code. Minor.** At 8,000 draws the script still takes the smaller of the refit's own upper end and a rescaled one.

- All 90 cells with 8,000 draws pass on their own upper end. The largest is **1.193**, against 1.20.
- Below 8,000 draws the rescaled end is needed: 204 `DRTMLE` cells and one `TMLE` cell have an own end above 1.20, because 200 draws are few.
- The rescaling leaves out the change in the spread of the estimates between the versions. That change is 0.961 to 1.038 over the short `DRTMLE` cells. With it, every short cell but the open one stays at or below 1.190.

**Fix**, in the patch: at 8,000 draws read the own end alone. Below that, divide by the change of spread on the pairs. Save both ends in the table.

## B3. Missing cells, stale files, wrong draws

**Partly confirmed. Minor.**

| broken file | shipped script | patched |
| --- | --- | --- |
| a judged cell is missing | **passes the other 7 cells** | stops |
| 5 draws are missing | stops | stops |
| one draw is replaced by another replicate | stops | stops |
| 6 of 100 shown intervals stop covering | **passes** | fails |

The short-block problem in `key_rows` needs a run whose length is not a multiple of 200. No reading had one, and the summary would then stop on the missing draws.

**The files themselves are sound.** All 487 fits hold every judged cell and exactly the draws 0 to n - 1. In each fit the estimates of the first judged cell have a rank correlation of at least 0.984 with the recorded draws, so the pairs are the same draws. My 8 refits on the shipped code give the recorded counts for all 75 cells.

## B4, M1 and M2. The text

**B4 confirmed. Major, as an unsupported claim.** The page's own section says that three cells were open, but its opening note says "Every floor stands", and the ledger says "none falls below the study's gates". Neither was established at `ddf513c6afc`.

**M1 confirmed.** The pooled pairs cannot clear one cell. The fix is the projection for each cell, which B1 gives.

**M2 confirmed.** "So it is stricter" is wrong for a test that passes on either of two readings and may look again at more draws. As a screen the reading claims no error rate, so this needs words and not a new procedure.

**What to write**, on the page, in the ledger row, in the docstring of `run.py` and in raise-rule.md:

- It is a screen under the probe rule, and not a pass of the study's gates. Only the cells with 8,000 draws were read by the study's own rule.
- A short cell stands when its projected bound, or its own bound, is at least 0.90.
- The pooled counts are descriptive.
- No sentence says that every floor stands until the last fit (`plain` on `unequal_arms` at 9 clusters) has passed.

## M3. Settings that the study did not run

**Confirmed for the lookup. Minor, and older than this change.** The package picks the `DRTMLE` family from the splitting, the declared mechanism and the foldwise reduced regressions. It reads neither the guard, the fold count, the bounds nor the reduced learners. This change does not touch that code, and it only raises `DRTMLE` entries.

One draw at 10 clusters of `equal10_arms` keeps the ordinary status with each of the settings below. I then measured the ATE over 600 draws at 10 clusters of `unequal_share`, one count above its entry of 9:

| setting | coverage | Monte Carlo SE | SD of the estimates | mean SE |
| --- | ---: | ---: | ---: | ---: |
| as studied | 0.933 | 0.010 | 0.286 | 0.282 |
| `guard=("Q",)` | 0.948 | 0.009 | 0.290 | 0.287 |
| `guard=()` | 0.940 | 0.010 | 0.289 | 0.282 |
| `n_folds=3` | 0.943 | 0.009 | 0.288 | 0.395 |
| `g_bounds=(0.05, 0.95)` | 0.942 of the 417 draws it fits | 0.011 | 0.285 | 0.281 |

- With the narrower bounds the package refuses the other 183 draws, because a declared propensity lies outside them.
- Other reduced learners were not tried. Neither were other outcomes, weights or the counts between the ladder's.

I recommend one sentence on the page that names the settings studied, and a roadmap item if the owner wants the label narrowed. Neither holds this merge.

## M4. Audit rows

**A test gap. Minor.** I compared every audit row's cell and replicate with the declared draws less the recorded losses: 22,680 cells, no mismatch. The replay test that this change removes covered the row count for the old record. A test that makes this comparison is short, and I recommend it.

`reading.csv` needs no full recomputation in the tests, because its inputs are not committed. A test that its cells equal `_judged()` is enough.

## What the review missed

- **The shift of `TMLE` by "about 0.0001 standard errors" is an average, not a limit.** I fitted 7 `TMLE` fits again on the shipped code, 200 draws each. The mean shift is below 0.0001. But the log-ratio projection at 9 and 10 clusters moves by up to 0.006 standard errors, its standard error by up to 1.6%, and one interval of 800 starts or stops covering. No verdict is near that. The page and the ledger should say "on average".

## Recommendation

1. Take the patch, or the same rule in other code, and write `reading.csv` again from the files at hand. No new fits are needed, apart from the one that is running.
2. Correct the text of B4, M1, M2, the three small counts and the `TMLE` shift.
3. Merge when the last fit passes the study's own rule at 8,000 draws.

**No repeat of the review is due**, because no estimate, standard error, interval, label or entry changes. If the last fit fails, an entry rises, and then a repeat that reads only that change is due.

**No hold is set**, because no blocker is confirmed. The two majors must still close before the merge.

Scripts: [cells.py](evidence-review-3/cells.py) (every cell from the refit files), [mutations.py](evidence-review-3/mutations.py) (the broken files), [settings.py](evidence-review-3/settings.py) (M3).
