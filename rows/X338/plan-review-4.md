# X338: check of the remediation (plan rev 4)

**Verdict: implement.** Blockers 0, major 0, minor 2, nit 1. Both minors are one-line edits that can be made with the code.

Read at plans commit `dbc4b5981da06b5dd0ce97e74993761209722a95`, against cleverly-tmle `482e8188` in `/tmp/w319`. Only the change since `43a3f356` and what it touches was read. No library code of the plan exists, so the statements on passing kappa come from reading the code and from calculations on today's fits.

## The findings of the third review

| # | severity | state |
| --- | --- | --- |
| 1 | major | closed. The gate is called an identity check, its red reading is a code defect, and the claim says what a kept interval is. Test 3 now holds real evidence (check A) |
| 2 | major | closed. The inner coefficients take sources 1 and 2 without kappa, and this can be built (check B). Two details are left: findings 1 and 2 |
| 3 | minor | closed. Seeds, `plugin_interval`, the corrected curve, two-sided limits and a paired interval are stated (check C) |
| 4 | minor | closed. `op.py` is there, and `sc2.py` and `ds.py` run to the end |
| 5 | minor | closed. The claim names the raised bounds, and the reason says "on law F" |
| 6 | minor | closed. `first` is listed as reported, not gated, with X340 as owner |
| 7 | minor | closed. X340's criterion is relative to the unclipped fit, with .925 only where that fit reaches it, and the .930 is marked as measured at a0 = .4 |
| 8 | nit | closed in `four.py` and `means.py` |

## Findings

### 1. Minor: the replay of a visit's fit must also pass kappa and the flags

The new row of section 3 names the fit only. `longitudinal_truncation_curve(node_fit(t), ...)` works today. It first replays the fit at its fitted bound and compares every field of each estimate, the status included (`_fitted_replay_matches`, `estimator:15101`). The replay has its own call of `_msm_estimates` (`estimator:14909`). If that call lacks kappa and the flags, an inner coefficient withheld through the squared share or source 2 comes back shown, and the whole curve is refused. With the status changed on the fit and not on the replay, I got:

    CapabilityError: longitudinal truncation replay is unavailable: longitudinal_replay_fitted_bound_mismatch

The failure is loud, so nothing wrong ships. The attributes do survive on the kept estimator, because `_refit_template` is a copy, so the replay can read them there. `_msm_estimates` is a module function and `loadings()` is a method of `MSMRegimenFit`: neither sees the estimator, so both need them as arguments.

**Fix.** In the `_fit_node` row: "the fit and the replay pass them to `_msm_estimates` and `loadings()` as arguments". Say that source 2 stays at the blip's fitted bound in that curve, because kappa is part of the weight there. In test 10 or 13, run the curve of `node_fit(t)` on a frame where only source 2 clips.

Beside this, in text that did not change: section 6 says that the truncation curve has an `inference_status` column and cites `estimator:15427`. That line belongs to the ratio-trim curve. The bound curve of `LTMLE` has no such column. Correct the line, and let test 10 read the status from the replay or from a refit.

### 2. Minor: "withheld wherever the blip is" is not exact near the line

Section 6 says that the inner coefficients "are withheld wherever the blip is, except where source 3 alone withholds it". The blip's loading inverts the pre-visit estimate of the Gram matrix. The inner loading inverts the visit fit's own matrix. They differ by sampling noise, so the squared shares differ too. On the law of `kap.py` (4,000 rows, two folds, 80 draws), both over sources 1 and 2:

| bound, term | share: blip, inner | largest difference | withheld: blip, inner | blip withheld, inner shown |
| --- | --- | --- | --- | --- |
| .05, `1` | .0497, .0504 | .0060 | .475, .475 | .0125 |
| .05, `W` | .1342, .1351 | .0085 | 1.000, 1.000 | 0 |
| .035, `W` | .0763, .0769 | .0052 | .775, .775 | 0 |

So the gap of .55 is closed, and one draw of 80 is left at the line. T2 can differ as well, because it reads another curve, and because a `refit` at an explicit pair gives the inner fit the mode `"fixed"` where the blip keeps `"auto"`.

**Fix.** Write "except where source 3 alone withholds it, or where a share or T2 lies at its line". Keep the frames of test 13 well above 5%. No code change is needed.

### 3. Nit: the numbers for the inner coefficient have no source

Section 2 cites a coverage of .91 and a share of .55 for the inner fit. They stand in the third review only. Add them to section 8 of `results.md`.

## Checks with no finding

- **A. The three-plan score.** Law F at a0 = .4, 6,000 rows, plans `second`, `never`, `always` scored -1, 0, 1, bound .12 against 1e-6, six draws. Only `never` clips (.18 to .20 of a visit). With a wrong outcome model (a constant) the clipping moves every plan mean by 1.5 to 3.1 standard errors of the slope, through the shared fluctuation, while the slope moves by at most .0042 and its standard error by at most .5%. So the test is not empty, and .02 is a fit tolerance. With cell means nothing moves, so the case "also with a wrong outcome model" is the one that carries the evidence and must stay. The control "flags of all plans" covers this frame.
- **B. Passing kappa.** `_node_estimator` gives the inner fit the weight `weight * kappa`, the same for each cell, so dividing `weighted_design` by kappa on each row gives the loading that the plan wants. Kappa is finite, because the retention is bounded. A refit on a changed number of rows is already refused, because the design is fixed to the rows, so a kappa of fixed length adds no new failure. Source 2 needs flags per row and not one per coefficient, since the loading is known only inside `_msm_estimates`.
- **B. The status that reaches the blip.** `reported_status` leaves parameter statuses out unless every inner coefficient has one. If only some are truncated, the fit status is unchanged. If all have a parameter status and one is the truncation status, that one comes before the few-deciding one, so `_node_status` sees it and reads `floor_status`. The statuses that come before the truncation status belong to the whole fit, and still win. So the new statuses of the inner fit do not reach the coefficients of other visits, and source 2 is not counted twice in effect.
- **B. Leaving out source 3.** It is right: the inner coefficient averages over the rows followed to the visit, and reads no lost row.
- **C. The paired interval.** Tango T., "Equivalence test and confidence interval for the difference in proportions for the paired-sample design", Statistics in Medicine 1998;17:891-908, exists. Its abstract says that it applies to tables with off-diagonal zero cells. With no discordant pair the limits are $\pm z^2/(n+z^2)$. Solving the score equation gives the same: .0011 at 6,000 draws and 99%. So the identity gate at .015 passes there, and with 60 discordant draws each way the limit is .0048. A control with 300 net discordant draws of 6,000 has a lower limit of .043, above the .03 that its gate asks for.

## Remediation

All three are fixed in the plan (sections 3 and 6) and in the results, section 8.
