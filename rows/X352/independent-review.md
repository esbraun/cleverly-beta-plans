# X352: independent review of the build

2026-12-31, on `codex/x352` at `eee5c462` (base `83bee4ba`), against plan rev 12. The reviewer wrote neither. Scripts are in [evidence-review/build/](evidence-review/build/); run them from the library root with `PYTHONPATH=src:.`.

**Verdict: 0 blockers, 3 majors, 5 minors. One repair run.** The rule of the plan is built as written. The majors are two routes that the plan did not spell out and one gap of the study. The refits of the registered cells may start now, because no finding touches their fits. The new study waits for the repair.

## What was checked

- **The rule.** An implementation written from the plan's text alone, with no library helper, agrees with the build on 38 package fits of random laws to 1e-17, 7 of them with an addition, and so do the limits ([own_formula.py](evidence-review/build/own_formula.py)). The builder's comparison with the plan's reference was rerun: all 311 numbers match.
- **Coverage on the smoke stream**, 120 to 150 fits a cell at 12 cells ([smoke_coverage.py](evidence-review/build/smoke_coverage.py)). The build and today's interval are where the pilots put them, for example .993 and .933 at the indirect difference of `mediation_rare`, 1.000 and .773 at its ratio, 1.000 and .867 at `paf_missing`, 1.000 and .887 at `paf_median`. `tilt_few` withholds 32 of 150 and its shown bounds cover .975.
- **Mutations.** Eight of my own ([mutations.py](evidence-review/build/mutations.py)): five fail, three survive (minor 1).
- **Study.** The truths of all 25 laws were read against the plan's table. The gates, the denominators and the controls match section 5.
- **Shared tests.** The three changes are needed and loosen nothing: the interval rebuild reads the new scales, the tilt test names exactly the two withheld bounds, and the notebook value follows the wider interval.
- No threshold, seed, gate, floor or label moved.

## The three open questions

1. **Repeated splits of a tilted fit: withhold when the median over the splits of `sqrt((V0 + B) / (V0 + A))` is over 1.1.** This is the rule that the flag already uses for the median. See major 1.
2. **The registered tilt study counts a withheld bound as a miss** and reports the withheld share. Its gates and margins stay. See minor 2.
3. **T12 need not reject alike on both scales.** The plan keeps the identity scale for `paf` and the log scale for a ratio, so the two can part near the limit. "On the same side" means the direction. Both pinned examples stay.

## Majors

**1. A repeated fit shows tilted bounds that its splits withhold.** At the law of `tilt_few`, cross-fitted in 5 folds with 3 splits, 300 fits ([repeated_tilt.py](evidence-review/build/repeated_tilt.py)), gamma 2, tilted `par`:

| splits that withhold | fits | coverage of the bound shown |
| --- | ---: | ---: |
| 0 | 202 | .985 |
| 1 | 23 | .826 |
| 2 | 15 | .800 |
| 3 | 60 | .467 |

All 300 are shown, and they cover .860. With the median rule 225 are shown and cover .969. The plan did not say what a repeated fit does. *Fix:* the ruling on question 1, with `few_responders`, for `par` and `paf`, and T15 on three splits: none, one, two and all withholding.

**2. A fold-evaluated fit (`cv_evaluation=True`) adds variance where nothing is hidden.** `_average_over_folds` sums the parts of the folds. Each fold has few treated events, so its own cut is often constant although the pooled one is not. X334 reads the pooled record of the folds for a difference of policies. Mean factor on the standard error, 8 fits a law, 10 folds ([fold_evaluated.py](evidence-review/build/fold_evaluated.py)):

| law: rows, chance of treatment, risk | `par` | `paf` | `ate` of the same fit | `par` cross-fitted |
| --- | ---: | ---: | ---: | ---: |
| 1,000, .3, .1 | 1.07 | 1.16 | 1.00 | 1.00 |
| 2,000, .1, .1 | 1.25 | 1.28 | 1.00 | 1.00 |
| 2,000, .3, .05 | 1.07 | 1.15 | 1.00 | 1.00 |

These laws expect 20 to 30 treated events. Coverage does not suffer, but the interval is wide for no reason, and two contrasts of one fit follow two rules. *Fix:* form the part once from the two pooled records (`fold_record` of the arm and of the natural course), with each row's slopes taken from its own fold. Baseline strata keep the plan's sum with squared weights. *Test:* a fold-evaluated fit whose pooled groups show both values has a part of 0, and one with an empty side has the hand sum.

**3. No mediation cell of the study reads `supported`.** The plan calls `mediation_rare` and `incremental_rare` the supported routes. On today's main all 150 and 120 smoke fits read `experimental`: their 5 folds are under the 10 that the mediation studies measured, and the note on the outcome floor applies to most fits at a risk of .005. So the study would measure the rule and not the supported route. With 10 folds, 80 fits a law ([mediation_labels.py](evidence-review/build/mediation_labels.py)):

| law: rows, risk by mediator | supported fits | ratio, supported fits: build, today |
| --- | ---: | --- |
| 2,000, .005 and .02 (`mediation_rare`) | 15 of 80 | 1.000, .800 |
| 2,000, .01 and .03 | 67 of 80 | .985, .925 |
| 4,000, .004 and .016 | 56 of 60 | .964, .857 |
| 2,000, .02 and .06, mediator .1 and .2 | 80 of 80 | .950, .925 |

*Fix, before any registered draw:* both cells take 10 folds. Two new cells, last in the list so that no stream moves, take the third law (4,000 rows, treatment .5, mediator .3 and .5, risks .004 and .016) with 10 folds: `mediation_plain` (ratio and difference) and `incremental_plain` (three effects). Coverage and tail gates of every cell, no control. Every mediation cell reports the count of each label and the coverage by label, with no gate on it.

## Minors

1. **Three mutations survive the row's test file.** Leaving out the order by the chance before the bound in `observed_variance`; the squared weights of `_PolicyInterval.mixture` made plain; and the mediation record given the residual of the initial fit in place of the targeted one. Each needs a test that fails with it.
2. **`tilt_rows` stops on a withheld bound.** It should write missing limits, `covered` 0 and the withheld mark, with no change to a row that has limits.
3. **`refits.py` prints rows and reaches no verdict.** [registered.py](evidence-review/build/registered.py) replaces it: whole rows, spliced into the committed table and judged by each study's own summary.
4. **The scope of X399 is not in this build**, as the row's log says: the exact interval in place of a withheld bound. It goes back to a row of its own when this row closes.
5. **Main conflicts in `tests/canonical/recorded-before.md`.** Take main in with the repair, in the same push.

## Refits done by the review

On `eee5c462`, scored by each study's own summary ([refits/](evidence-review/refits/)):

- **`tmle3_stratified`**: 2,400 keys. No verdict changes. The three `par` cells cover .9521, .9525 and .9521 (before: .9492, .9521 and .9508), the band .9388.
- **`missingness_tilt_inference`**, tilted `par`, 8,400 fits: .9564, .9562 and .9543 at gamma -1, 1 and 2 (before: .9499, .9492 and .9476). One bound of 25,200 is withheld. All three cells pass.
- **`tmle_mar_attributable`**: 13,600 keys. No verdict changes. `par` covers .9502 and `paf` .9530 (before: .9475 and .9485).
- `ext`, `static` and `incremental` follow. The brief is [refits-brief.md](refits-brief.md).

## The repair, read on `72af7f51`

All three majors are closed, and no new finding is open.

- **Major 1.** On the 300 fits the rule withholds exactly the 75 whose median ratio is over 1.1. The other 225 cover .969.
- **Major 2.** The fold-evaluated factors are 1.00 at the three laws for `par`, `paf` and `ate`. The pooled part takes each row's own fold slopes. Only fits that are averaged over folds take this path.
- **Major 3.** 27 laws. On the smoke stream, 280 fits of `mediation_plain` and 200 of `incremental_plain`: 91% and 90% read `supported`, the ratio covers .982 (today .936), the difference .982, and the three incremental effects .990, .960 and .955.
- **Minors 1 and 2.** The mutations fail now. A withheld row of the tilt study counts as a miss and leaves the standard-error ratio. The refit above agrees: its margins are wide of any effect of one withheld row in 25,200.
- **The red static test.** `ratio_contrast` wrote its reason with `replace`, which left the row's own record without it. The reviewer's commit `9b71f4c2` uses `experimental_for`, the step that writes both. The label and the text stay as they were. Its reading found no changed number, interval, width or shown label, and one major: the record saved beneath the shown label (`row_record`) now goes from supported to experimental as well.
- **Ruling on that major: the new behaviour is right, and the old line was the gap.** The record beneath holds the label before the target check only. Its docstring says that each later condition applies to it too, and every other such step writes both. Missing policy records are a condition of the fit, not of the target. With the old line, a quantity combined from this ratio would have read supported. Commit `70762fcd` adds a test that states this; it fails on the old line. The commit changes no library code, so the study on `9b71f4c2` stays valid. The static tier passes on it (12,433 tests). The finding is closed.
- The change edits shared evidence code, so its pull request takes the label `full-ci`.

**Design review of the study: cleared to run** on `9b71f4c2`, by [runner-brief.md](runner-brief.md). The truths of the two new laws are .010 and .0076 for the two means, and 0, .0004 and .0004 for the direct, indirect and total effect.

## Refits of the static, incremental and extension studies (2026-12-31)

Run on `eee5c462`, 120 of 120 shards, no row missing or extra ([static](evidence-review/refits/out-static.txt), [incremental](evidence-review/refits/out-incremental.txt), [ext](evidence-review/refits/out-ext.txt)). Later commits do not touch these fits: the repair changed repeated tilts, fold-evaluated `par` and `paf`, and labels.

- **One verdict turns red: `mediation_incremental`, power, `S_ie_x2__alternative`.** Rejection falls from .880 to .795, 99% interval .760 to .827, against a floor of .80 for the lower end. Every other verdict of the three studies stands.
- **Diagnosis: no defect.** The wider standard error alone gives .864. The rest is the skewness term. In the 8,000 calibration fits of the same effect, the old interval missed 3.64% on the side away from zero and 2.24% on the other. The new one misses 2.42% and 1.69%, and coverage goes from .941 to .959. So part of the old power came from a tail that missed too often. The other effects show the same: the direct effect at odds 2 missed 3.57% on its heavy side and now 2.49%.
- **Route.** The study declared before its run that a red power row withdraws the power statement. The plan (2a.4) sends a red registered cell at a `supported` row to the owner, and no merge goes ahead before the answer. The question was put to the owner on 2026-12-31.
- **Rows that differ in cells outside the list.** Static: only `calibration_reading` of the indirect effect at 8,000 rows, which takes the same new interval and was missing from the list. Ext: standard errors of the arm means and contrasts, by mean factors of .998 to 1.002. That is the change of X151 (F5 and F18), which `recorded-before.md` already records for this study with factors .993 to 1.008. The estimates that move are the simulated critical values of the bands. No verdict changes.
- **Rerun.** The probe projects a failed verdict, so the committed result is false for the new code and the study reruns whole ([brief](rerun-brief.md)), declared in `5047b1ab`. A splice would leave its primary rows on the old interval. The study stays gated, and the red row needs the owner's named exception, or the study goes to reporting. The other two studies keep their results with a **Recorded before** note.

## Study policy-ratio-interval, read 2026-12-31

Run on `9b71f4c2`, 108 of 108 shards, scored once, exit 0 ([verdicts](evidence-review/study/verdicts.csv)). **All 44 gated readings pass**, so section 2a.4 of the plan asks for nothing.

- The lowest 99% lower end of coverage is .940 (`large`), against .92. The largest lower end of a tail is .026 (`part_first`, above), against .04.
- Every floor control fails as declared: today's interval has lower ends of .695 to .894, the mutations .761 to .891. Every paired control exceeds its margin. The closest is `paf_rare`, .030 against .02.
- `hidden_side` has a length ratio of 1.434, inside 1.34 to 1.51. `large` costs 1.003 and `two_ways` 1.024.
- 153 of 108,000 samples were lost, 97 in `natural`, and count as misses. `tilt_few` withheld 20.8%, as forecast (21.2%).
- By label, among fits that read `supported`: `mediation_rare` .974 and .987, `incremental_rare` .983 to 1.000, `mediation_plain` .965 and .981, `incremental_plain` .959 to .984. The 387 experimental fits of `incremental_plain` cover the total effect .791. That effect has no added variance and those fits are not shown as supported. It is descriptive.
- Four shards of `separable_ratio` were cut off by a restart of the machine and ran again with the same keys and seeds.

Registered in `3d3b8861` (rows, verdicts, a test that recomputes them, the page and the notes of five refitted studies). The static tier (12,434 tests) and the documentation build pass on it. It waits for its own reading.

**Reading of the registration** ([report](registration-reading.md)): every number holds, 2 majors, 4 minors. The first major is closed by data: the tilt refit was scored again by the study's full rule, on the same 8,400 draws, and no verdict changes ([output](evidence-review/refits/out-tilt-verdicts.txt)). The earlier score read the coverage floor and a point ratio only. The second, a test that accepts a changed file, and the minors go back to the builder with [rulings](registration-repair-brief.md).

**Reading of the registration repair** `f5f31e6d`: clear, 0 findings. All six points are done as ruled. The changed test compares the whole verdict file and the digest of the rows. It passes here with the ledger tests, and so does the static tier. The branch to merge stands at `f5f31e6d`; only the rerun of `mediation_incremental` and the owner's answer are open.

## Rerun of mediation_incremental, read and registered 2026-12-31

Run whole on `5047b1ab`, registered in `ad1c307b`.

- **One verdict changes, the projected one:** power, `S_ie_x2__alternative`, .795 (99% interval .760 to .827). The owner accepted it on 2026-12-31 ("Accept it and drop the power claim"). The row is printed as failed, by a named exception pinned to the run's rows, with the owner `X352-incremental-power` on the roadmap.
- The standard errors and coverage of the interval, power and type-I cells equal the refit exactly. The direct and indirect effects on law S now read standard-error ratios of 1.004 to 1.022 and coverage of .957 to .963 (before: ratios of .964 to .986).
- 73 property fits are lost, the same number in every cell as before. The log has three new divide warnings. They match the three refusals "a fitted probability reached 0 or 1", all in robustness cells with a wrong nuisance.
- 476 of 1.6 million estimates moved by more than 1e-5, all in robustness cells, by at most .0015.
- The branch took in main at `d8769362` (`aa07f609`). Two files conflicted, and both sides are kept.
- Checks on `ad1c307b`: static tier (12,475 tests), documentation build, linter and type check pass.

**Readings of the last commits.** The [merge with main](merge-reading.md) is clear. The [registration of the rerun](rerun-reading.md) holds in every number and verdict, with 2 majors and 2 minors in the prose, all accepted and corrected in `f4b8a40a` as the reading proposes:

- The grid and the page name both intervals: Wald for the blocks, a skew-widened t for the effects.
- The page names the five robustness readings whose bias interval lies outside the margin, and no longer says that the study cannot see those failures. It exempts the arms made wrong on purpose from "correctly specified".
- "Unbiased" is now "within their margins". The loss of power and the change in tail misses stand side by side, with no claim that one explains the other.
- `b8d78244` corrects the guide on which contrasts get the shared-row check.

Not taken here: the named exception is pinned to the primary rows, not to `property-replicates.parquet`, which holds the power draws. The manifest check catches a changed property file. The extra pin is a change to shared test code and belongs in a later change to the ledger.
