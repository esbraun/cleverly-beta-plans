**Verdict: merge after fixes.** The rule and its share are right on every route I traced. One new crash of a valid fit blocks the merge. The fixes are local; a re-check of B1, M1 and M4 is enough.

Counts: 1 blocker, 5 majors, 5 minors, 2 nits. Range f22542f3...417045cf. Scripts: e*.py.

## Verified, no finding
- Share formula, fitted-tilt ends, raw weight under a bound and under `ratio_trim`, path mass with held cells: read against plan 2.2. The four related test files pass (322 tests).
- Gradients of contrasts, ratios, transforms and restricted means. Coefficients under identity and log links on `LTMLE` and `SDR`: outcome x100 scales the identity shift by 100 and leaves the log-link one unchanged (e5).
- Repeats: `ratio_trim` with 3 repeats, and `msm=` with 3 repeats and derived contrasts, combine without a status or support mismatch (e1, e8).
- Linearized replicate variance with `restricted_horizons` and `contrast()` (e6). Truncation replay calls the rule before the projection, as the fit does.
- Routes without the rule: `ParametricGFormula` (by design). `SurvivalCTMLE` and `SurvivalDRTMLE` refuse a known policy (e11), and shipped tests hold the refusals of separable effects and learned rules.
- Zero observation weights, and `IPSI`, with `RuntimeWarning` raised as an error: clean (e7).
- Cost: a fit without a drawn plan skips the work. Iterated mean, 100,000 rows: .06 of 2.0 s.
- `ruff check` (src and the new tests), `ruff format --check`, and `mypy` on the two new modules pass.

## Blocker

**B1. `fit()` raises on a jackknife or replicate-refit fit with `restricted_horizons=` once an earlier risk takes the new status.** `inference/cluster_jackknife.py:679` (`reads_refits`), reached from `estimator._with_restricted` and `results.shared_jackknife` / `shared_replicates`.
- Reproduce (e4, e6): late-start law, n=1,000, 60 clusters, `LTMLE({"late", "never"}, horizons=[1,2,3], cluster_variance="jackknife", restricted_horizons=[3])`, both survival models. Risk t=2 is withheld and gets no jackknife record, t=1 has one, and the whole fit stops with `CapabilityError: ... mix a cluster jackknife variance with an influence-curve variance ... Select estimates of one cluster_variance='jackknife' fit`. With the rule switched off the same fits return. `replicate_variance="refit"` does the same with "read the replicate variances of different fits" (iterated mean).
- The message is false: there is one fit. `contrast()`, `ratio()` and `covariance()` fail the same way on a jackknife fit without `restricted_horizons=`, and `contrast()` on a refit fit. The curve-variance fit returns a withheld estimate instead.
- Fix: let `reads_refits` also accept an `UNSEEN_HISTORY_STATUS` estimate whose `design_status` supplies inference. `keep_withheld` already does the rest. Check that `design_status` survives and that `with_unseen` still reads the analytic variance.
- Same pattern, already shipped: every other withheld parameter status is left out of `reads_refits`. Reproduced with `truncated_cumulative_plugin` (`g_bounds=(.35, 1)`, static plans, e9). By reading only: `constant_node_plugin`, `out_of_range_plugin`. A general fix would cover all; otherwise file a row.

## Major

**M1. The band shows an interval for a withheld estimate under `isotonic=True`.** `estimator.py:8986`, `_bands(unprojected, ...)`.
- The report judges the averaged shift and the band judges the unprojected one. Reproduce (e2): `group_law` with `Y2=Y1`, plans `q` and `always`, `simultaneous=True`. `risk_regimen[q @ t=1]` and its contrast are `unseen_history_plugin` in the report, and the band gives (.030, .090) and (-.031, .026) for them. Plan T8b says the band leaves such an estimate out; the T8b tests cover the band and the pooling apart, not together. The limits themselves are those of the unpooled level, so this is a contradiction and not a wrong computation.
- Fix: drop from `unprojected` each name whose reported estimate is not a band member, and test the two together.

**M2. The assessment says something false at a policy node.** `_summary/vocabulary.py:2515` (`STAGE_AT_RISK`), `assessment.py:6601`, and the lead sentence of the fit's warning at `estimator.py:11857`.
- The share now counts draws, and the text still counts units. Late start, horizon 2 (e8): "14% of the units still following the plan have almost no chance of doing what it asks there". Those are 14% of the draws; the units concerned are the untreated ones, and each follows the plan with probability .7.
- Fix: a second text for a drawn node ("14% of the plan's draws go to a treatment that ..."), and a lead sentence that is true for both. The detail line of the fit's warning is already right.

**M3. Stale sentence in the reference.** `docs/technical-reference/longitudinal-tmle.md:223`: the share "is `nan` at a policy, tilt or shift node". It is now filled at a categorical policy or modified-policy node, as line 185 of the same page says. Fix: "at a tilt node and at a continuous or mixed node".

**M4. The analytic variance under a refit or replicate design has no test.** Two mutations in a copy survive:
- `_judge_unseen` (`estimator.py`): skip the `linearized_variance` branch. `test_unseen_history_status.py` and `test_unseen_history_share.py` pass (114).
- `_analytic_variance` (`results.py:722`): return `estimate.variance`. `test_unseen_history_status.py` passes (42).
- Fix: on a jackknife fit and on a replicate fit, assert the status of a mean and of a `contrast()` in a case where the analytic and the refitted standard error fall on different sides of the cutoff.

**M5. Plan T8c is half built.** It asks for the jackknife and for `replicate_variance="refit"`. `test_unseen_history_status.py` has no replicate design at all, which is how the second half of B1 passed. Fix: add the refit case, and one with `restricted_horizons=`.

## Minor

- **m1.** The path share costs 2.4 of 21.4 s on a hazard fit with 100,000 rows and 3 visits (e10), with a traced peak of 267 MB (e7), because `path_slots` is built a second time. Pass in the slots of the fit, or state it.
- **m2.** `inference/unseen_history.py`, `with_unseen`: `design_status=estimate.inference` loses an earlier `design_status` when the estimate was `few_deciding_units_plugin`. Use `status_before`. By reading; I found no wrong output from it.
- **m3.** With `isotonic=True` a horizon that is withheld only through pooling gets the advice "Report an earlier horizon" and no sentence of its own in the warning, since its own share is 0 (e1).
- **m4.** A tilt whose learner stops at its tolerance leaves a shift of about 1e-8 standard errors (e7, `IPSI` on `group_law`), above the 1e-12 cut. It withholds nothing there, but such a regimen can be listed in another regimen's warning with a share near 0%. List only shares that matter.
- **m5.** Plan T9 asks for a refusal test of a known policy on `SurvivalCTMLE` and `SurvivalDRTMLE`. The diff has none, and I found none in a search of the shipped tests. Both refuse today (e11).

## Nit

- **n1.** `estimator.py:11849`: "in 14% of its draws" can be read as the draws of a repeated fit, which the same message also names.
- **n2.** `sequential.py`, `_skips_positivity`: "A tilt gives no weight to a level that has no probability" holds for the true probability, not for a level that is empty in the sample.

## Docs impact
Run with `--base f22542f3`. Need a change: `longitudinal-tmle.md` (M3; the tool counts it as done). Worth one sentence: `msm-projections.md`, since a coefficient can now be withheld by its own shift. Waivers look right for `technical-reference/index.md`, `replicate-weights.md`, `user-guide/longitudinal-estimators.md`, `user-guide/longitudinal.md`, `user-guide/results-assessment.md`, and the name `unseen_history` (a field; the documented surface is the column `unseen_history_share`).

## Not checked
The registered-study replay, the full suite, the `static` tier, the docs build, Python 3.11 and 3.12 at run time, and fitted policies (X362).

## Remediation

Done by the implementing session on 2026-12-28. The findings refer to `417045cf`, the fixes are in `6a882dd8`.

| finding | answer |
| --- | --- |
| B1 | fixed. `reads_refits` reads an `unseen_history_plugin` estimate by the status it had before, so it keeps the record of its refits. Tests on both routes with `restricted_horizons=`, `contrast()` and `ratio()`. The same crash under the shipped statuses is [X365](../X365/scope.md) |
| M1 | fixed. The band leaves out each estimate that the report withholds. A test pools a horizon with a share of zero and one without |
| M2 | fixed. The support check, the summary and the lead of the fit's warning have their own sentence where a plan draws. The shipped sentences stay for label and rule nodes |
| M3 | fixed |
| M4 | fixed. A test sets the cutoff between the two standard errors, for a mean and for a contrast, on the jackknife, the refitted and the linearized replicate variance. Both mutations now fail it |
| M5 | fixed by the tests of B1 and M4 |
| m1 | accepted. The slots are built twice on the hazard path, about 11% of a fit with 100,000 rows. Passing them through would tie the fit to the rule |
| m2 | not changed. `design_status` must keep `few_deciding_units_plugin`: the refits and the contrasts of such a coefficient read it. `reads_refits` now follows both steps |
| m3 | accepted. The warning lists the horizons with a share of their own, and the reference states that pooled horizons share the shift |
| m4 | fixed. The warning lists shares above 1e-7 |
| m5 | fixed. Both refusals have a test |
| n1, n2 | fixed |
| docs impact | `msm-projections.md` has its sentence |

## Short repeat of the fixes, commit `6a882dd8`

By a session that did not write them. No blocker.

| finding | severity | what became of it |
| --- | --- | --- |
| with `replicate_variance="refit"` and restricted means, a fit still stops when the withheld estimate had a cluster-count status before the rule (unequal sampling units, or two of them) | major | fixed in `1ba609f0`: `with_linearized` reads that earlier status on the replicate design. New test with one unit that holds nine of ten rows |
| a modified treatment policy is described as giving treatment by chance | minor | reworded |
| the summary chose its wording from any policy node and not from the nodes above 5% | nit | fixed |
| a docstring on contrasts | nit | fixed |
| an isotonic average can show an interval that the band leaves out | nit | no change: the band is then the stricter of the two |

Right: the band over the estimates that are left, the printed shares, and each new test fails when its fix is taken out.

## Review of plan rev 10 in the code, commit `452e02c1`

By a session that did not write it.

| finding | severity | what became of it |
| --- | --- | --- |
| a sequential IPW contrast is netted, though a weighted mean predicts its own value in an empty history: coverage .41 where the sum withholds | blocker | fixed: a fit without outcome regressions keeps the sum. Test on the reviewer's law |
| `SequentialGComputation` with its default models reports a share of 0 where the diagnostic treatment model is singular, so nothing is withheld. Older than rev 10 | major | fixed: a weight that is not finite makes the share unknown, which withholds, and the warning says so. A policy that gives nobody the empty level keeps a share of 0 |
| an infinite shift of one mean could be read as 0 when two others share a saving | minor | fixed, with a test |
| terms by unit and level are held at visits that no reported horizon ends at | minor | fixed: only at reported horizons |
| the docs leave out some fits that keep the sum | minor | fixed: a list |
| the two coverage numbers in the docs cite no test or artifact | minor | no change: the docs give the law, the sample size and the number of samples, and `plan.md` section 17 and `plan-review-7.md` have the rest |
| the unit terms are stored on fits with no contrast to read them | nit | fixed |

Right: the shift of reported and formed contrasts on `LTMLE`, `SDR`, ratio trims, bounds, clusters, jackknife, two causes, fitted and modified policies; the net mass against a moved outcome model; repeats, bootstrap, truncation replay and saved results.

## Answer to the independent review, commit `53582ce2`

By a session that did not write it. No blocker, no major. The blockers, the zero probability, the warning and the weak tests of the [independent review](https://github.com/esbraun/cleverly-beta-plans/blob/cd2dfa0b76c84359510a61d04f6528ad9b6da45c/rows/X355/independent-review.md) read as closed.

| finding | severity | what became of it |
| --- | --- | --- |
| a coefficient that reads only the plan without an empty history is withheld, because a solve leaves rounding in its loading | minor | fixed in `6ff98ba7`: a loading below 1e-12 of the row's largest is 0. Test on the four-term model |
| one fitted probability of zero withholds, however small the possible move (.007 SE in one case) | minor | no change: the raw weight is not known there, and the bounded one is no upper limit. The docs say so |
| no test holds the guard for a level that a tilt never gives | minor | test added |
| `result.bootstrap.interval(name)` reads no status, for any withheld status | minor | older than this row; left to the check of the independent review |

## Review of the study drivers, commits `7fa142a1` and `acdc47f2`

By a session that did not write them. The first commit records a withheld interval as a miss instead of stopping. One finding changed the code: draws of a joint band with a withheld member could count as covered. They now count as missed, and limits that are not numbers are accepted only for the subject's rows (`acdc47f2`). Not changed: derived calibration controls compute their own coverage, without effect on a verdict.

## Review of the fold weights, commit `cb0c6f37`

By a session that did not write them. No blocker, no major. On 170 fits without a fold-average target nothing changes, and the share equals the move of the refitted `SDR` in all cases tried. Minor: no test combined observation weights with the fold-average target; added in `f8848395`. Minor: the branch for hazard paths cannot be reached today, because hazard fits refuse fitted policies. The independent repeat and its [check](independent-review-repeat-check.md) came after it.
