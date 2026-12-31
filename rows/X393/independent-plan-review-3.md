# X393 independent plan review, rev 3

**Verdict: implement.** 0 blockers, 0 majors, 4 minors. The minors are for the builder; the plan needs no new revision and no second reading.

Read: [plan.md](plan.md) rev 3 at 840cbbb8, against cleverly-tmle main `65054849` and the X369 branch (PR 1385) at `d27db484`. My scripts and outputs are in [independent-review-3](independent-review-3/). They call the plan's own rule (`witness` in [final3.py](probes/final3.py)), since no library code exists yet.

## Is the warning worth adding to the documented limit?

Yes. The documentation tells a user what to look for. The warning tells them that it happened in their fit, and in the cases I tried it does so with few false alarms and few misses.

**Derivation, made before reading the plan's.** At a bounded node the targeted mean over followers equals the weighted mean of the outcome whenever the score equation is solved. So a refit that converges keeps the spread it would have without the bound, at that node. The equation has no root when the weighted mean lies outside the bound. The refit then keeps a prediction near the bound, and refits of this kind differ too little. "Not converged at a bounded node" is therefore the right signal. It has two leaks: a solve stopped by the step cap alerts without harm, and a bound that clips predictions of a converged fit can move the estimate a little without an alert.

**Test on my own inputs.** `own.py` fits 510 samples on eleven settings that the plan does not use, each with the bound and without it. It compares the alert with the ratio of the two standard errors. The settings are 10 clusters of 24 or 6 of 16, a cluster of weight zero with gamma weights, both arms near the bound (so a contrast of two affected means), an outcome in units of 0 to 1000 with an upper bound, a bound at node 1 or node 2 of two, iterated-mean and hazard survival over three visits, and bounds that never bind.

| fits | count | an interval with a ratio below .95 | below .9 | any other warning |
| --- | ---: | ---: | ---: | ---: |
| alert, full fit converged | 79 | 76 | 68 | 0 |
| alert, full fit open | 71 | not counted per fit | | all |
| no alert | 360 | 11 at most | 3 | 1 |

- All 79 fits of the first row are silent on main. In 68 of them some standard error is more than a tenth too short, down to a third of the free one.
- Bounds that never bind (`loose`, `hazloose`, 70 fits) gave no alert.
- Of the three misses below .9, two are at .88 (a bound at the second of two nodes, all refits converged: the second leak). The third is not a jackknife fault: a visit without events under a lower bound of .001 takes no boundary supplement, which `longitudinal-tmle.md` documents, and the full fit already warns.
- Step caps: with `max_iter` 2, 3 and 5 beside a bound that never binds, hazard fits alerted in 12, 8 and 1 of 12. In all but one fit per cap (none at 2) the full fit was open too and warned. The ratio there was 1.0. The plan states this leak.

These are frequencies on my settings, not coverage. The plan makes no coverage claim, and none follows from this.

## Checked claims

| claim | verdict |
| --- | --- |
| Both silent examples (seeds 90000 and 412) and the message prototype | reproduced on main, equal to the last digit or two |
| Not tried on X369's code | now tried. `replay3`, `final3` and `attack3` (pooled horizons, replicate columns) give the same output on X369's branch |
| Fitted policies, refits held at the full fit's policies | the plan's policy fixture gives the same alerts and standard errors on both trees for 12 seeds (39310 to 39321). Its policy is a constant one, so T4 still has to use one that depends on the fold |
| Supplied splits | X369 refuses several splits, and a cross-fitted split with the refitted replicates, before any fit. It does not touch the two workers' returns. `_jackknife` gains the argument `plans`: a textual conflict only |
| Only two callers | confirmed: `_replicate_refit` and `_jackknife` are each called once, in the fit |
| Nothing numeric changes | holds by construction: both variance routines get the same triples in the same order |
| Zero-scale column gives no alert | reproduced (seed 408) |
| The points that stopped rev 2 | 1, 2, 4 and 6 of the [scope](scope.md) are met: the scan reads every horizon's own record, hazards are read by their record, zero-scale columns are skipped, and no interval is taken. 3 is met by reading `converged`, which joins the folds, and leaving the joined reason alone. 5 falls away with the study |
| No study reruns | confirmed by a search of my own: no file under `tests/studies` names both `node_bounds` and either refit variance |
| Refutations and assessments | they collect the warnings of their refits in `refit_warnings` and show one per category. No code path treats a warned refit as failed |

Section 2a answers its four questions. No simpler form does as well: `bound_excludes_data` alone would miss the hazards (in the matched hazard refits here it was the reason in 10 failed horizon entries, against 266 with `bounds_pinned` or `max_iter_reached`), and a general sentence without a count would not say whether the refits or the full fit are affected.

## Minor findings

1. **The hazard sentence can name the wrong node.** It gives the first declared bound up to the horizon. With bounds at three visits, all 31 alerted refits of `loc.py` name node 1, but in 13 of them the record that failed belongs to horizon 2 or 3. The disclaimer helps, yet the record knows more. Fix: also name the horizons in `h.targets`, and say how many bounds apply up to them, or list them all when they are few. In T2 use bounds at two visits with a failure at the later horizon only.
2. **The message is long**, about 110 words, and a refutation keeps one record per distinct text. Fix: keep the count, the first witness, "standard errors can be too small" and "fit again without `node_bounds` and compare". Move the rest of the last part to the documentation page it points to. The plan calls the text exact; the builder may shorten it, since no test pins prose.
3. **Documentation, sentences to change.** `inference.md` in "Cluster jackknife" says "the fit neither counts it nor warns", "without a warning" in the bold sentence, and "The library does not detect the case"; `longitudinal-tmle.md:489` says "without a warning". Find them by text, since X369 moves the lines. The page should give both leaks above, in particular that silence does not show that the standard error is right.
4. **T4 with X369.** Use a policy that differs between folds, so that the test sees held policies.

## For the build

Start from main after PR 1385 merges, or merge it before the last test run. Priority S3 stands. The plan leaves no question open for Eric: no interval, label or number that a user sees changes.
