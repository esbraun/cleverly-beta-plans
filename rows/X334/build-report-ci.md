# X334 CI repair

## Mechanism question

I found no residual coefficient that blends the fitted and calibrated propensities. The reported curve does use both mechanisms in distinct places. Its residual slope uses the calibrated level probability. TargetContext.aligned adds a weighted shift within each alignment group to retain the targeting curve's mean. I preserved that shift. I did not treat the shifted total as the residual or choose between two competing residual weights.

In the weighted three-fold test_static_parts example with fold evaluation and calibration, the first targeting probabilities are (0.5, 0.5) and the variance probabilities are (0.49997179, 0.50002831). The maximum distance from the full ATE curve is 0.00016517589918 for the old signed residual and 0.00000655310687 for the new one. The latter difference includes the centring shift. The tests remove the plug-in contribution before checking the unshifted residual, then reconstruct and check the aligned curve separately.

## Public API and copies

ParameterEstimate keeps _record as a private keyword-only dataclass field. The public class signature omits it. The generated initializer still accepts the field so dataclasses.replace can forward it. I added no public parameter description and changed no validation setting. I checked signature inspection, replacement, a pickle round trip including row indices and chances on an embedded stratum, and the rebuilt two-phase arms with their phase masks.

## Which records change

- On a binomial point fit with an estimated discrete propensity, the mean block of TMLE can target with the fitted mechanism and report with the calibrated one. This covers in-sample, stacked cross-fitting, fold evaluation, pooled and within-stratum rows, two or more treatment levels, weighting and missing outcomes. The same distinction applies on retargeting with new bounds. The missingness tilt uses the fit's variance propensity and carries the reported arms' records. Its zero-tilt residual identity is tested directly.
- The record now reads the calibrated columns before and after their final truncation. Unchanged columns need no second matrix when the entire matrix is unchanged. The observation chance still multiplies the corresponding level's column. The diagnostic comparison with the fitted mechanism still uses its original record.
- ATT and ATC read calibrated pair odds, not the ordinary level-mean contrasts to which this record attaches. The odds calculation still truncates the same rescaled values. There is no substitution on a noncalibrating engine, a two-phase first stage, or for known, tilted or unfitted propensities, policies, regimes, learned rules, incremental interventions, doses, intermediate treatments, treatment observation, Riesz, MSM or effect modification. No longitudinal mechanism, omitted curve, bound ratio or reach changed.
- Tests cover the eight mean configurations in test_calibrated_residuals, the weighted fold fixture, the tilt, and the replay under numeric bounds. The existing response-order and bound-replay assertions run with calibration off as well as with the calibrated expectation. No threshold changed.

## Comparison to 786365fe4

I extracted the checked-out source trees with git ls-tree and git cat-file --batch (407 blobs for the merge and 406 for main). An archive attempt had reported missing object 300e65118a763f5727b379ffefd0fcdccc5c2f15. Lazy fetching was disabled. I compared the correlated-contrast route tests and the longitudinal drift fit, using float hex for estimates, added variance, SE and limits and hashes of record array bytes including shape and dtype. All 1,761 merge snapshots matched in order after the signature repair. The three extra captures are replacement checks. Across all 1,764 snapshots before and after calibration, every numerical output above matched bit for bit. Only the mechanism nodes and order inputs changed on 184 records. This comparison covers the fixtures, not all possible data.

## Tutorial comparison to 0bee25ffd

I ran every cell on main first, then on the repair using the same local environment, one native thread and the documentation test's network guard. I compared stored text to main separately from main to the repair. The only printed numerical differences between the stored notebooks and local main are in pricing diagnostics. This environment has scikit-learn 1.10.0, whereas CI locks 1.9.1. I observed the following differences already on main, so they cannot be attributed to X334. The comparison does not isolate the library from other machine differences.

- Support effective counts for up_6, price_up and up_25 went from 5325.470, 2922.186 and 1973.710 to 5325.456, 2922.185 and 1973.711.
- Assessment effective counts for the rise went from 6534.696, 4425.797 and 2922.186 to 6534.700, 4425.811 and 2922.185. For the cut they went from 5089.058, 2659.309 and 1451.848 to 5089.062, 2659.315 and 1451.852. The last maximum weight in assessment and balance went from 32.389 to 32.388. The historical sweep keeps its old pin.

I recorded the sets of float-hex point estimates by name during execution. In the two sensitivity examples, trial bound centres also construct ParameterEstimate objects. I repeated both comparisons excluding the bound_limits and _signed_limit_gap call stacks. All fitted point values matched, including the refits. There are additional copies of some arm values when attaching records. I compared the values, not object counts.

| Tutorial | What changed and why |
| --- | --- |
| conditional-effects | The cutoff and no-coupon plans share untreated customers above age 60. The correlation is 0.441325. Either condition selects skew_t. The purchase rise is 0.12092304521746894 with variance 0.0001853851287075682 on both versions. Its upper limit prints as 0.148 instead of 0.147. The score subtracts coupon cost 0.05304 from the unrounded limits, giving 0.041 to 0.095 instead of 0.041 to 0.094. This excludes break-even and covers 0.050151. |
| schedules-and-intensity | The three dose comparisons share rows with current practice and have correlations 0.8936, 0.9010 and 0.8248. Their skew_t limits are (0.0193, 0.0374), (0.0202, 0.0375) and (0.0622, 0.0869). All cover their truths. Raising both still gives the largest gain. |
| weekly-outcomes | Win-back shares rows with never at all three horizons. The week-three LTMLE lower limit prints as 0.011 and its p-value is 0.0103. SDR's lower limit prints as 0.010. Both still miss 0.091. The odds comparison shares rows with the natural course (week-three r = 0.8694), and its upper limit of 0.0167 still covers 0.0129. Always versus never retains MOVER. |
| separable-effects | The supplemented plan and no pill share a cause's hazard. The readmission correlations are only 0.0420 and 0.0186 in the two orders, but sharing selects skew_t. The fluid lower limits per 100 go from -16.8 and -19.6 to -16.9 and -19.7. The death upper limit goes from 1.4 to 1.3. The truths remain inside. |
| treatment-rules | Random offer puts positive mass on no offer for every patient. It shares rows with offering to none and r = 0.869315. The gain 0.02621773823353113 and variance 0.00006178879481657352 are unchanged. The two-sided interval goes from (0.0113, 0.0422) to (0.0108, 0.0417) and still covers 0.033. The benchmark one-sided limits (0.0124, 0.0400) remain inside and above zero. |
| sequential-offers | Win-back shares rows with none despite r = 0.1883. Its p-value goes from 0.0002 to 0.0003 and the four-decimal limits from (0.0353, 0.1153) to (0.0350, 0.1155). All four intervals still cover their truths. The other three use MOVER. |
| sequential-pricing | Both price policies share rows with natural prices and have correlations 0.5796 and 0.3723. The skew_t intervals (-0.1214, -0.0917) and (0.0934, 0.1240) still contain -0.1003 and 0.1149 and exclude zero. The adjusted regressions at -0.0796 and 0.0938 remain outside and inside respectively. |

The treatment-rules sensitivity cell reads two different results. The equal strength needed to erase the estimate uses the distance from zero and the bias scale. It stays at 0.07596071887178689 (0.076). The strength needed to erase the lower one-sided 95% limit solves for a zero of the moving bound's limit. The solver passes the trial centre, standard error and curve to bound_limits, which uses the contrast's new interval reference. The root changes from 0.04027321178244941 to 0.03918739494658081 (0.039). The benchmark's largest shift stays 0.0008. Neither this change nor the coupon limit comes from added variance. The affected comparisons I inspected all had zero added variance.

The pricing ladder's widths at 6%, 12% and 25% are now 0.0175, 0.0297 and 0.0374. They still more than double. The pricing summary also prints the t degrees of freedom. The note changes and renumbering in other summaries reflect the same interval selection. There were no changes in point estimates or support labels. The only additional difference in the kernel's comparable outputs was the source line number on the existing conditional-effects warning.

## Historical checks and execution details

The old renewal probe in sequential_pricing.py compares the first sweep row with a live fit at absolute tolerance 5e-4. Its price-down upper limit is about 0.1234 while the current one rounds to 0.1240. I kept both endpoint checks at the same tolerance and replayed the historical MOVER calculation on the live fitted arms. The separate current checks require skew_t and pin both current intervals at four decimals. The revenue comparison remains direct. In sequential_offers.py the sweep pins stay at 0.0353 and 0.1153 and the live checks require 0.0350 and 0.1155. I identified the earlier method in the simulation discussions rather than presenting old coverage as a new simulation. I did not change any probe, threshold, support label, law or seed.

I executed the seven files with scripts/execute_notebook.py. I reran conditional-effects with the default kernel plotting backend after a noninteractive backend omitted its figures. In treatment-rules and sequential-pricing I reran with the process-only setting PYTHONWARNINGS=ignore::FutureWarning:sklearn.linear_model._logistic, to avoid embedding local paths and thousands of 1.10 deprecation messages. No warning filter was added to the repository or to pytest. The seven files keep all 16 figures and their original code cells. The only text edits outside the notebooks are semantic callbacks.

## Changed files

- src/cleverly/inference/influence.py
- src/cleverly/estimators/_propensity_calibration.py and tmle.py
- tests/unit/test_correlated_contrast_interval.py and test_fold_average_record.py
- docs/examples/ for the seven notebook stems in the table
- tests/unit/tutorial_semantics/ for schedules_and_intensity.py, weekly_outcomes.py, sequential_offers.py, sequential_pricing.py and treatment_rules.py
- This report in the plans repository

## Commands and results

P denotes the supplied Python 3.13 and R the supplied Ruff. Every pytest invocation used -p no:cacheprovider, a separate scratch --basetemp and one BLAS thread. Parallel runs used --dist loadgroup. The scratch scripts and logs remain in place.

```text
P - (numpydoc.validate.validate on cleverly.ParameterEstimate, checks from docs/conf.py)
['GL06', 'GL07', 'PR01', 'PR02', 'PR04', 'PR10', 'RT01'] []

P foldcompare.py cibase <merge-source>
snapshots 1761
P foldcompare.py cia src
snapshots 1764
P cicompare.py cib src
snapshots 1764

P cibatch.py conditional-effects schedules-and-intensity weekly-outcomes separable-effects treatment-rules sequential-offers sequential-pricing
sequential-pricing cihead 0
P ciorder.py <conditional-effects or treatment-rules> <main or repair>
treatment-rules 19 21 0
P cirv.py <source>
0.07596071887178689 0.03918739494658081
P cipart.py src 5 6 1 2 3
last comparison, readmission first, death, skew_t, r = 0.9561, added variance 0

P scripts/execute_notebook.py docs/examples/<stem>.ipynb
All seven exited 0. Pricing used --timeout 3600.
P -m pytest -q -n 7 tests/unit/test_documentation_runtime.py -m slow -k 'conditional-effects or schedules-and-intensity or weekly-outcomes or separable-effects or treatment-rules or sequential-offers or sequential-pricing'
7 passed, 7802 warnings in 529.48s (0:08:49)
P -m pytest -q -n 8 tests/unit/test_correlated_contrast_interval.py tests/unit/test_separable_contrast_variance.py tests/unit/test_fold_average_record.py tests/unit/test_propensity_calibration.py tests/unit/test_missingness_tilt_targeted.py tests/unit/test_point_contrast_support.py tests/unit/test_point_contrast_arithmetic.py tests/unit/test_two_phase.py tests/unit/test_stratified_influence_exact.py tests/unit/test_stratified_targets.py tests/unit/test_serialization.py tests/unit/test_arm_leverage.py tests/unit/test_arm_leverage_compositions.py tests/unit/test_cluster_jackknife.py tests/unit/test_cluster_ratio_variance.py tests/unit/test_known_treatment_mechanism.py tests/unit/test_replicate_weights.py tests/unit/test_documentation_api.py
1324 passed, 1807 warnings in 132.79s (0:02:12)
P -m pytest -q -n 7 tests/unit/test_documentation_runtime.py -m 'not slow' -k 'conditional-effects or schedules-and-intensity or weekly-outcomes or separable-effects or treatment-rules or sequential-offers or sequential-pricing'
64 passed, 5191 warnings in 108.04s (0:01:48)
CLEVERLY_TEST_TIER=static P -m pytest -q -n 8 tests/unit
15 failed, 11933 passed, 1 skipped in 124.58s (0:02:04)
R check .
All checks passed!
R format --check .
4001 files already formatted
P -m mypy --cache-dir <scratch-cache>
Success: no issues found in 411 source files
git diff --check
No output
```

## Limits and failed checks

- The static tier has 13 failures in test_ci_scope_sites.py. Its Bash subprocess returned E_ACCESSDENIED. The two test_red_cell_ledger.py cases for continuous-time-longitudinal report FileNotFoundError for tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz. I did not attempt to bypass either condition. These failures also appear in the earlier fold-weights report. I did not rerun the static tier on the merge.
- Git warned that it could not access the user-level git/ignore file, “Permission denied”. IPython warned “Could not set permissions” for profile_default/security and profile_default/pid. I did not change these permissions. Notebook execution completed.
- I used the class validation option, not a full site build. I did not run the wide suite, refit any registered studies, change the known scikit-learn declaration test, or run under CI's locked scikit-learn. The interim pricing test failure was the historical interval comparison described above. The corrected seven-case run passed. No commit or push.
