# X385: which registered studies a constant level touches

**Made for the rule of X345 rev 6, which the challenge rejected.** The draws with a constant level stand. What is withheld, labelled or widened must be counted again under the new rule, with what contrasts inherit. "The plan" here is X345 rev 6.

Rev 6, 2026-12-29, at cleverly-tmle `3447345d` with its 248 registered studies. The probes and their numbers are in [probes/results.md](probes/results.md). No study was run and no artifact changed. The build confirms the rows marked "refit" with its own code.

**Current use (2026-12-30).** Use section 2 as leads only. [Plan section 5](plan.md#5-studies) supersedes the verdicts and reader assumptions below. Before results, include every gate with a possible direct, indirect or uncertain dependency. Pair flagged fits with and without the rule on one main and rebuild each such gate from all its draws on that main. Compare retained limits to the off fits. Keep fresh floor pilots and looks separate.

**Historical projection for the rejected rule.** No gated verdict changes and no study reruns. One reporting study may raise some of its few-cluster floors (section 3). Two study readers need a small change (section 4).

## 1. What a status changes in a study

- Every row reads its standard error and interval through `reported_inference` (`tests/studies/evidence/schema.py:54`), which gives the plug-in numbers under any status. This alone cannot establish row equality across versions or readers.
- Two things move a row or stop a run: the supplement for a constant level, which widens an interval of an in-reach `LTMLE`, and a reader that asks for `.std_error`, `.ci` or `.pvalue` directly, which raises when the interval is withheld.
- `few-cluster-longitudinal-designs` counts a withheld interval as a miss. There a status matters.

## 2. Studies with a constant level in some registered draw

"Refit" means that the flagged registered draws were made again and fitted with the prototype.

| study | policy | registered draws with a constant level | withheld | what moves |
| --- | --- | --- | --- | --- |
| `longitudinal-repeated-sdr` | gated | 29, 25, 26, 26, 23 and 25 of 1,000 in its robustness (three), correction, rule and history streams, 56 of 2,000 in `small_sample_calibration` (refit) | 1, 6, 3, 3, 12, 14 and 27 draws, a mean at visit 3 each time (in the last stream also a contrast at the largest share, .119) | labels, and one reader (section 4). No number |
| `longitudinal-repeated-outcome` | gated | primary 2 of 2,400; properties 28 to 59 of 1,200 to 2,000 (refit) | none | the rule mean and its contrast are wider on those draws, by 15% at most. The mean standard error of a cell moves by .2% at most. The robustness and necessity cells gate on bias. `small_sample_calibration` is reported, not gated. The gated calibration streams have none in 16,000 draws |
| `canonical-ltmle-survival-crossfit` | gated | primary 2 of 1,600; rate stream at n = 1,000: 3 of 800 (refit) | none; largest $s_2$ .065 | 8% wider at most on 5 draws. The primary `se_ratio` moves in the fifth decimal ([rev 5 count](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/evidence/wide.py)) |
| `canonical-ltmle-competing-crossfit` | gated | primary 2 of 1,600; robustness 3 of 2,400; null 9 of 1,600 (refit) | none | 6% wider at most. A rejection in the null cell can only be lost |
| `canonical-ltmle-survival` | reporting | primary 4 of 1,600; rate stream at n = 1,000: 3 of 800 (refit) | none | 13% wider at most |
| `longitudinal-sdr` | reporting | survival primary 2 of 1,000; competing-risk calibration 91 of 4,000 (refit) | 2 and 25 draws, mean and contrast | labels, and one reader (section 4). The calibration rows read the plug-in |
| `canonical-ltmle-competing` | gated | less than 1 expected of 1,600 | none | as its cross-fitted twin |
| `learned-regimen-ltmle-three-node` | gated | 2 expected of 7,200 | the build refits | the rows read the plug-in. For the direct reader see section 4 |
| `few-cluster-longitudinal-designs` | reporting | section 3 | section 3 | floors |
| `few-cluster-floor-cross-fitted-ltmle`, `few-cluster-arm-means-cross-fitted-ltmle`, `few-cluster-cross-fitted-ltmle`, `clustered-cross-fitted-ltmle` | reporting | up to 5 expected of 1,000 for the rule mean of the primary cell | the build refits | the property cells read only "always" and "never", which are static |

The other longitudinal registrations have less than .5 expected draws in every fit set (section 5).

Draws counted by the first build, for one visit or before the shares, differ from these: rev 5 withheld every constant level.

## 3. The few-cluster floors

The study counts a withheld interval as a miss, and its floors ship in `LONGITUDINAL_ESTIMAND_FLOORS`. [floors_replay.py](probes/floors_replay.py) drew its property draws again on the 24 designs with two or three visits, for both fit families: 25 draws for each size law and mechanism, at the shipped floors of the rule and stochastic kinds and at 10, 15, 20 and 30 clusters, under a time limit. The table gives the largest share, over the cells of a kind, of draws whose interval the rule newly withholds. Shares up to .05 are left out. With 25 draws a share of .08 is two draws, so the table finds the entries to look at and does not set them.

| design | family | kind, shipped floor | newly withheld |
| --- | --- | --- | --- |
| `k2_l2_none_survival` | cross-fitted | rule mean and contrast, 7 | .16 at 7, 0 at 10 |
| | in sample | rule mean and contrast, 7 | .12 at 7, 0 at 10 |
| `k2_l2_censored_survival` | cross-fitted | rule mean 7, contrast 8 | .16 at 7, .17 at 8, 0 at 10 |
| | in sample | rule mean and contrast, 7 | .11 at 7, 0 at 10 |
| `k2_l3_none_survival` | cross-fitted | rule contrast, 17 | .09 at 17 |
| | in sample | rule contrast 17, mean 20 | .09 at 17, .08 at 20, 0 at 30 |
| `k2_l2_none_competing` | cross-fitted | rule contrast, 11 | .05 at 11, 0 at 12 |
| `k3_l2_censored_end` | cross-fitted | rule contrast, 9 | .16 at 9, 0 at 10 |
| `k3_l2_none_survival` | cross-fitted | rule mean and contrast, 10 | .33 at 10, .14 at 15 |
| | in sample | rule contrast, 9 | .29 at 9, .10 at 10, .05 at 15, 0 at 20 |
| `k3_l2_censored_survival` | in sample | rule contrast, 18 | .10 at 18, .04 at 20, 0 at 30 |
| `k3_l2_censored_competing` | in sample | rule contrast, 14 | .43 at 15, 0 at 20 |
| `k3_l3_none_survival` | cross-fitted, in sample | rule mean, 30 | .59 and .21 at 30 |
| `k3_l3_censored_end` | cross-fitted | rule mean, 30 | .16 at 30 |
| `k3_l3_none_end` | cross-fitted, in sample | rule mean, 20 and 39 | .16 at 20, .08 at 30; .08 at 39 |

So about 20 of the 448 entries may rise, all for a dynamic rule. The stochastic kinds lose at most .02 at any count read. The run stopped before the rule floors of six cross-fitted designs (`k2_l3_censored_survival`, `k2_l3_censored_competing`, `k3_l2_censored_survival`, `k3_l2_none_competing`, `k3_l2_censored_competing`, and the contrast of `k2_l3_none_competing`) and of `k3_l2_none_competing` in sample. The build reads those, and it sets the raises by the procedure of plan section 5.

**Is the rule right to withhold there?** [floors_cover.py](probes/floors_cover.py) reads today's interval on those draws, cross-fitted with the known mechanism. "Unflagged" draws have no constant level.

| design, clusters | estimate at the last visit | withheld | labelled | unflagged |
| --- | --- | --- | --- | --- |
| `k2_l2_none_survival`, 8 | mean | .868 (38) | .949 (99) | .937 (762) |
| | contrast | .950 (40) | .967 (91) | .947 (749) |
| `k3_l2_none_survival`, 15 | mean | .909 (22) | .936 (109) | .932 (457) |
| | contrast | .955 (22) | .945 (109) | .950 (457) |
| `k3_l3_none_survival`, 30 | mean | .846 (91) | .839 (56) | .955 (245) |
| | contrast | .902 (92) | .891 (55) | .914 (245) |

The means that the rule withholds cover less than the others in all three designs. For the contrasts the difference is within noise, so there the rule costs intervals that cover.

## 4. Readers that ask for the interval directly

| reader | draws it meets | change |
| --- | --- | --- |
| `sdr_repeated_properties.py:731`, the control `uncorrected` of `correction_necessity` | 3 of 1,000 | read `reported_inference(result[estimand])[0]` |
| `canonical_longitudinal_sdr.py:630`, `:642` | draws 436 and 574 of the survival primary, by the share | read `reported_inference` for the three numbers |
| `ltmle_repeated_properties.py:986`, `ltmle_survival_properties.py:356`, `ltmle_survival_crossfit_properties.py:449`, `ltmle_competing_properties.py:372` | none withheld in any registered draw | none |
| `_learned_regimen_k3_law.py:876`, `:929` | less than 2 expected of 7,200, with levels of about 8 units, which the supplement serves | the build refits those draws. If one is withheld, the same change |

Both changed reads return the direct number on the same fit bit for bit when the interval is shown, and the retained plug-in when it is not. No gate, threshold, seed or count changes.

## 5. Every registration

The register is in [X345](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/studies.md).
