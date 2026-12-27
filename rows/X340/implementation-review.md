**Verdict: needs another review.** The code computes the planned ratio correctly. But the rule meets the plan's own stop condition on a registered study that the census never replayed, so the plan reopens before the pilot.

# X340 implementation review

Code read: `77e5cae9`, against merge base `45645f68`. Plan: rev 10. Date: 2026-12-27.

**Counts: 1 blocker, 2 majors, 5 minors.**

## Blocker

### B1. The rule breaks the coverage gate of `few-cluster-longitudinal-designs`, and the census did not see it

- **Where.** `tests/studies/few_cluster_longitudinal_designs.py:1492-1530` and the page `few-cluster-longitudinal-designs.md:181` and `:268-272`. The study counts a withheld interval as a miss, and a cell passes only if the lower limit of that coverage is at least .90. Its readings set `LONGITUDINAL_ESTIMAND_FLOORS`. So this gate reads the status, unlike the gates listed in section 5a.
- **Why it was missed.** The census replayed only the primary phase, whose mechanism is known and clips nothing. Its property phase stopped with `AttributeError: ... has no attribute 'generate_property_rows'` (`/tmp/census/a` and `/tmp/census/b`, file `few-cluster-longitudinal-designs.json`). The file still says `done: true` with no clipped cell. `results.md` does not name the study.
- **What I ran.** The first 1,000 draws of the study's own `property` stream, 30 clusters of 40 rows, estimated mechanism, `g_bounds="auto"`, on two designs. No estimate read a raw 0, and the 5% line withheld none of these intervals. The resolved bound is .01, so the second trigger cannot fire. Coverage uses the t reference with 28 degrees of freedom.

| design and fit | estimate | newly withheld (lower 95% limit) | these cover | coverage, withheld as a miss: 5% line, new rule |
| --- | --- | --- | --- | --- |
| `k2_l3_censored_end`, five folds | always against never | .226 (.200) | .942 | .940, .727 |
| the same | adverse against never | .240 (.214) | .950 | .940, .712 |
| the same | middle against never | .181 (.158) | .961 | .950, .776 |
| `k2_l3_censored_end`, in sample | always against never | .169 (.146) | .941 | .925, .766 |
| `k2_l3_none_end`, five folds | always against never | .157 (.135) | .955 | .941, .791 |
| `k2_l3_none_end`, in sample | always against never | .121 (.101) | .942 | .929, .815 |

- **What follows.** Section 2a ends the row when such draws are more than 5% of all draws by the lower limit and cover at least .925. Every line above meets both conditions. The committed floors of these keys (7 to 19 clusters for this contrast) are no longer what the shipped library gives: at 30 clusters the same cells now fail. The test of the committed record stays green because it recomputes old rows. The page still states the 5% rule in the present tense, with no "Recorded before" note, and the pull request says that no gate moves.
- **Smallest fix.** Stop before the pilot and reopen the plan, as section 2a says. First replay the property phase of this study by its own runner (`key_rows`), over all 30 designs. Then decide between another rule at small effective samples and an accepted cost that is measured and stated. If the rule stays, the floors and the page need new readings, because a note alone would be false. Also go over every census file for a property phase that raised, and list each study whose gate counts a withheld interval as a miss.
- **Siblings checked.** The coefficients of `few-cluster-longitudinal-msm` take no status. `replicate-weight-ltmle` also counts misses, was replayed in both phases and clips nothing. In the first pass, the property phases of `long-horizon-sdr`, `long-horizon-categorical-ltmle`, `longitudinal-calibration`, `longitudinal-incremental-dropout` and `inverse-weight-calibration-families` also ended in an error. Most did so after their fits. I did not check each one.

## Majors

### M1. `incidence_total()` shows a standard error that the ratio withholds

- **Where.** `src/cleverly/longitudinal/estimator.py:3820-3843`. On an unrepeated fit the total over the causes is built by hand and takes only the statuses of its inputs. It never reads its own ratio. The repeated and replicate branch, `:3801`, goes through `_linear` and does.
- **Failing input.** One visit, two causes, 6,000 rows, 15% of them in a stratum treated with probability .15. Event probabilities are .25 for each cause there and .48 elsewhere. Cell means, `g_bounds=(.18, 1)`. The incidences under `always` have ratios .957 and .955 and are shown. `incidence_total()` prints `std_err` .00667 with no status. `result.contrast(lambda x: x[0] + x[1], ...)` of the same two estimates has the ratio .893 and is withheld. Both survival models do this.
- **Why it matters.** This is finding 8 of the plan again. Section 1 says the ratio holds for what is derived from the estimates.
- **Smallest fix.** Take the `_linear` branch whenever a cause has a `bound_ratio`, or always. Add this law as a test.

### M2. Four defects that the tests should catch leave them green

I changed the source and ran the new test files. All of these passed:

| mutation | place | tests that stayed green |
| --- | --- | --- |
| the contrast uses the omitted curve of one level only | both calls of `_omitted_of(scaler, fit, base)` in `estimator.py` | `test_cumulative_bound_omission.py` |
| the ratio adds the two omitted curves in place of subtracting them | `ratio_contrast` in `results.py` | the same |
| the fold factor is replaced by the weights | `_finish_fold_average` in `sequential.py`, `_fold_average_sdr` in `sdr.py` | the same |
| the weights are left out of the hazard curve | `omitted_curves` in `hazard.py` | `test_cumulative_bound_omission_hazard.py` |

- **Cause.** In every contrast test only one level clips, so the second curve is `None`. `_shared()` says that `Z` moves both levels, but `never` clips nothing there, and the branch `if other.omitted_curve is not None` never runs. The fold-average route has equal folds and no weights, so its factor is 1. No route reaches `_fold_average_sdr`. The hazard witnesses have no varying weights.
- **The shipped code is right.** My hand curves agree to rounding for contrasts and ratios with both levels clipped, weighted, for `LTMLE` and `SDR`, in sample and with four folds. They also agree for a weighted hazard fit. I checked the two fold-average factors by reading only.
- **Why major.** Section 4 lists the fold factor and the weights as controls, and the sign decides every contrast. The pull request claims a mutation control for each piece.
- **Smallest fix.** One frame in which both levels clip, read by `ate_regimen`, `contrast()` and `ratio()` against a hand sum. Weights and unequal folds on the fold-average routes, `SDR` included. Varying weights on one held hazard route.

## Minors

1. **The centring of `93253c53` does not reach derived estimates of withheld inputs.** `results.py:1099`, `:2103`. An estimate that is withheld keeps `centring=None`, because `restamp_cluster_reference` stamps the mass only on shown ones. So a weighted clustered `result.contrast()` with a withheld input has another ratio than `ate_regimen`: .47895 against .47901, and .937576 against .937553. No status can change, because the derived estimate already takes the withheld status, and all shown inputs share one mass. Removing the centring from `_derived_omission` leaves the tests green. The ratio of a withheld level also does not use the mass of its own `plugin_std_error`. Fix: carry the sampling mass on withheld estimates too, or say this in the docstring, and add a test with both inputs shown.
2. **A derived estimate of two levels that read the same raw 0 holds `nan` and warns.** `results.py`, `_derived_omission`: `np.sum` over infinite curves of opposite sign. Plans (1, 1) and (1, 0) on the frame of `_zero_frame()` give 14 `nan` entries and `RuntimeWarning: invalid value encountered in reduce`. The ratio is 0, as it should be. `_omitted_of` already handles this case. Fix: share its rule.
3. **Two promised tests are missing.** Section 6 asks for a test of the operations on a fit withheld at 2% clipped, and there is none. `test_a_replay_keeps_the_status_and_a_lower_bound_gives_the_interval_back` asserts no status on the replay, only that the estimates agree.
4. **The T2 branch of `clips_materially` has no test.** `estimator.py:6051`. Returning `False` there leaves `test_structural_model_check.py` green. The paragraph in `structural-dynamic-effects.md` does not name this refusal either.
5. **`plugin_family` drops the t reference of a clustered fit.** `tests/studies/evidence/simultaneous.py`. A withheld estimate holds `reference_df=None`, and the copy sets only its status, so its rebuilt band member reads a normal reference. I found no registered clustered band cell that clips. Fix: refuse a clustered result, or restore the reference.

## Verified, no finding

- **Plan.** Apart from the items above, sections 3 and 7 are built, and I found no change outside them.
- **Formula.** Signs, masks, weights, folds, clusters, repeats (smallest ratio), raw zeros, transforms and restricted means follow section 2. The per-horizon walk, the backward pass, separable, trimmed and working-model cells pass witnesses that do not use the share. A mutant of the backward weights and one of the separable curve are caught. Learned rules and `RieszLTMLE` go through `_finish_regimen_fit`. `SurvivalDRTMLE(guard=())` passes its own tests.
- **Centring of the fit's own estimates.** It is the mass that `ClusterReference.centring` gives a shown estimate. `variance="policy_weighted"` refuses clusters and weights, so nothing differs there.
- **Merges.** `check_model` holds both conditions: the status of the structural fit on each split, then the bound of the `LTMLE` fit. Working-model coefficients read the 5% line and T2 as on main, and a mutant of that is caught.
- **Edited older tests.** They keep their accuracy limits and cluster variance, and pin which estimates are withheld. `plugin_std_error` equals `std_error` on a shown estimate, so the two study modules reproduce their old numbers.
- **Assessment and plots.** On an end-of-study and a hazard fit withheld at under 1% clipped, `summary()`, `to_frame()`, `assess()`, the diagnostics, the truncation curve, the default plot, `ratio()` and the restricted means run and show no interval for a withheld estimate. I did not run `refute()`.
- **Recorded-before notes.** The ten notes agree with their ledger rows, section 5a and the census table. The problem is the study that is missing (B1).
- **Docs impact.** `docs_impact` passes. The waivers are true. The one for `longitudinal.md` is no longer needed, because that page changed.
- **Study.** Cells, lines, roles, pilot draws and pilot rules agree with section 5. On an unclustered fit `plugin_family` returns the shipped band when nothing is withheld, and one over the declared family otherwise.
- **Checks run.** The new and edited unit tests pass, about 610 in all, with one failure: `test_the_committed_rows_label_their_inference` reads committed rows, which a lean checkout does not hold. Ruff is clean.

## Not checked

The other designs, size laws and cluster counts of B1. The census cells that still run. Mypy and the documentation build.
