# X334 repair against ffab8a242, plan revision 11

## Open questions

- How should the added variance decompose for two separable assignments that use the same levels in opposite roles? Both means carry their ordered factor assignments and the contributing rows. The identity check distinguishes the swap. The level-membership gaps alone give zero added variance for this specific comparison. Revision 11 supplies no separate formula for factor-specific gaps. The following diagnostic returns True and False for sharing and identity.
- The two-node stochastic hazard check below verifies the initial conditional risks by arm. I have no independent numerical reference for every longer prefix or separable hazard path.

~~~python
from tests.unit.test_measured_targets import _fit
fit = _fit("G49.in_sample")
a, b = [fit[f"cif_regimen[{arm}, relapse @ t=2]"]._record
        for arm in ("sep10", "sep01")]
from cleverly.inference._hidden import hidden_variance
print(a.shared(b), a.identical(b), hidden_variance(a, b, .05))
~~~

Revision 11 resolves the retention and repeated-split questions. The 218 low-correlation candidates remain open until the refit run, including four with blank correlation. There is no study verdict from those rows in this repair.

## Failure causes and fixes

| Original count | Cause | Repair |
|---:|---|---|
| 163 | An identity node after a held treatment has zero probability columns. Indexing it as a new decision failed. | Use the identity factor one. Keep censoring and residuals on that visit. |
| 101 | The point builder requested bounded probabilities even on an unfitted propensity sentinel. | Check the estimator's existing fits_treatment flag. A policy with a fitted ratio can use its own design. No extra mechanism is fitted. |
| 8 | The composite treatment view masks unobserved arms with NaN. | Look up valid codes only, mark nonfollowers separately and keep them in the group's population mass. Preserve the raw composite factors before targeting bounds them. |
| 39 | Most supported hazard contrasts inherited a missing-record reason because those fits use hazard scores and have no sequential steps. Other assertions exposed the observation order, an overwritten support explanation, a bootstrap mutation anchor and diagnostic wording, and a fold SE shortcut. | Carry the hazard score brackets and initial predictions from the fitting code. Separate the ordering factors from observed-path factors. Preserve the existing explanation, diagnostic and source mutation check. Count hidden variance on both sides of the fold comparison. |

The first rerun had 41 failures. It exposed two golden SE comparisons after the indexing failures cleared. Using retention at the assigned level fixed both. The second rerun had 11 failures involving time-varying backward hazards, drift correction and separable hazards. The third passed all 311. No broad exception handler was added.

## Route checks

These are observations on individual fixtures. Support depends on the data, the exact reported target and the existing floors. The tests exercise the shipped estimators. They do not change the support registry.

| Fit or operation | Record observed | Label or interval observed |
|---|---|---|
| In-sample and stacked cross-fitted point fit with missing outcomes | Both means, raw response probabilities by treatment | Experimental, MOVER on the sample |
| Fold-evaluated point fit | Fold means concatenate their validation records. The aggregate ATE had no components on the base. | Identity for the aggregate without components |
| Weighted point and bound replay | Both means, unequal weights, probabilities re-read at .2 and .8 | Experimental, MOVER |
| Static and rule LTMLE with censoring | Per-plan retention at both nodes, shared population | Supported, skew-t on treat_if_l2 versus never |
| Stochastic last decision | Level order excludes observed retention. Follower order includes it. | Experimental, skew-t |
| Modified point treatment | Component-specific response columns | Recorded means and eligible contrast |
| Held modified and multinode hazard fits | Ratios or induced probabilities, backward panel predictions and residuals | Held example experimental under its width check. Multinode includes supported targets. The measured-target tests also check the registered labels with their own fixtures. |
| Survival and competing risks | Cause and horizon, hazard predictions, stopped rows and residuals | Supported on measured targets, experimental on other targets |
| Weighted hazard and guarded survival | Hazard records and observed risk sets | Supported at measured visits in the supplied regression tests |
| Separable hazards | Contributing levels, composed incidence and factor scores | Registered labels retained, subject to the question above |
| Strata and result.contrast | Row identifiers survive embedding. The 5% stratum intersects the whole population. | Experimental skew-t across populations, MOVER between disjoint strata |
| Two phase | Both component records cover all 1,200 rows. Exactly 648 have positive weight. | Experimental, MOVER |
| Tilt sensitivity | Zero-tilt reconstruction retains both component records where present | Same interval at zero |
| Learned rule averaged over three splits | Both means retain three ordered records. The three variances were 0.00019558333157315876, 0 and 0.000040547595895116905. | Experimental skew-t, added variance 0.00004602632163528234 |
| Omitted-variable limits | Cross-fitted tied_parts with positive added variance | Zero strength agrees with the fitted CI |
| Ratio-trimmed hazard | Both means on each of three horizons | Withheld by the existing status, curve-only diagnostic covariance |
| Median over splits | No component reconstruction | Existing interval retained |

A direct Riesz fit without a fitted propensity, a manual estimate without records, an incomplete split record, or a fit without usable mechanism or outcome information cannot supply the two records. Where a bounded difference needs the check, it gets the experimental reason. A continuous node needs its density ratio. No additional nuisance model is trained. The existing learned-rule fold covariance and policy variance tests remain unchanged in this repair.

## Departures and limitations

I ran the 230 files once, followed by targeted tests for two issues found during verification. The static tier preceded those fixes. The final tree passed the targeted rerun, Ruff, formatting, mypy, the docs impact check, the mutation harness and the bit comparison. The new tests are additions to the X334 test module. No prior assertion was relaxed. The combined 311 run uses the supplied node list plus the X334 module. The wide command uses 10 workers to honor the requested cap. The technical reference now describes the two orders and the split average. The recorded-before ledger is back to its base content. Unverified change notices were removed from the evidence pages. Historical interval descriptions remain in the method comparisons. Possible moves are tracked in evidence/se-length-refits.csv and evidence/low-r-overlap.csv. No study, external refit, commit or push was performed.

## Mutation and numerical checks

The mutation harness in evidence/check_repair_mutations.py runs the original 32 and five new cases. Removing the inference check added 0.00022086872352507748 to the first diagnostic variance. The ordering test failed on replacing plan retention with observed retention, moving the golden rule-versus-never variance supplement from zero to 0.0046490014371183466. The point witness failed using the observed arm for the order. The stochastic last-node witness failed without the extra follower scan. Keeping the first split alone produced 0.00019558333157315876 rather than 0.00004602632163528234. All mutations were removed.

The section 4 checks retain the high-correlation identity and rare and small tilt widths (T1 and T2), row-index and policy route checks (T3), option arithmetic (T4), sensitivity endpoints (T5), inversion, sign, branch, no-gap and replacement checks (T6 through T10), group and cancellation arithmetic (T11), band and covariance checks (T12), and the maximum of the two supplements (T13). T11 retains the reference reach 0.01424736 and cancellation variance about 8.179e-5. The T5 zero-strength check now uses the positive-supplement tied_parts fit. A first learned-rule fixture correctly withheld its endpoints under the existing fold-size floor.

I did not run a study or any refits. The earlier committed-column check had missing fields in all 34 groups. There is no confirmed move to publish. The SE and length list retains conservative candidates, including 131 still requiring study-specific assessment.

The baseline check read 402 source blobs at ad1a0f395 with local git ls-tree and git cat-file --batch. Running evidence/check_bits.py against the two source trees returned 72 [] for 12 fits, with all 288 hexadecimal values equal across the estimate, SE and both endpoints. This checks the specific unaffected fits in the original report.

## Checks

Commands are given relative to the library worktree. P and R denote the supplied environment's Python and Ruff. Pytest ran with -p no:cacheprovider, separate scratch basetemps, one BLAS thread and at most 10 workers.

~~~text
P -m pytest -q -n 10 --dist loadgroup @x334-failing.txt
41 failed, 270 passed, 46 warnings in 115.90s
11 failed, 300 passed, 47 warnings in 121.05s
311 passed, 47 warnings in 132.84s
P -m pytest -q -n 10 --dist loadgroup @x334-failing.txt tests/unit/test_correlated_contrast_interval.py --tb=short
375 passed, 65 warnings in 150.42s
377 passed, 66 warnings in 147.00s
377 passed, 66 warnings in 152.64s (0:02:32)
P evidence/check_repair_mutations.py
first split test_learned_average_uses_all_splits FAIL
36 expected assertion failures before the wide run. The follow-up run also caught the diagnostic mutation, giving 37. The harness restored each function in finally.
P evidence/check_repair_mutations.py
trimmed diagnostic test_trimmed_hazard_keeps_records_and_curve_only_diagnostics FAIL
P evidence/check_bits.py src
72 []
CLEVERLY_TEST_TIER=static P -m pytest -q -n 10 --dist loadgroup tests/unit
15 failed, 11816 passed, 1 skipped in 143.57s (0:02:23)
15 failed, 11816 passed, 1 skipped in 145.96s (0:02:25)
R check .
All checks passed!
R format --check .
3958 files already formatted
P -m mypy
Success: no issues found in 407 source files
P -m tests.docs_impact --worktree --base ad1a0f395 --body-file evidence/docs-review.md
PASS
git diff --check
No whitespace errors.
P -m pytest -q -n 10 --dist loadgroup @x334-wide.txt
2888 failed, 24062 passed, 2586 skipped, 1 xfailed, 44464 warnings, 2416 errors in 2451.66s (0:40:51)
P classify.py wide.log
5304 2488
Last line: E           ValueError: No objects to concatenate
P -m pytest -q -n 10 --dist loadgroup @x334-failing.txt tests/unit/test_correlated_contrast_interval.py tests/unit/test_longitudinal_ratio_trim_hazard.py --tb=short
436 passed, 134 warnings in 133.70s (0:02:13)
P -m pytest -q -n 1 tests/unit/test_correlated_contrast_interval.py::test_stochastic_hazard_prediction_conditions_on_the_level --tb=short
1 failed, 1 warning in 5.97s
P -m pytest -q -n 10 --dist loadgroup @x334-failing.txt tests/unit/test_{correlated_contrast_interval,longitudinal_ratio_trim_hazard,hazard_multinode,hazard_time_varying_multinode,hazard_survival_mutations}.py --tb=short
583 passed, 181 warnings in 142.87s (0:02:22)
~~~

Earlier checks caught an unused test variable, a cause-index name conflict in separable.py and public-looking hazard record fields in the docs check. I removed the unused variable, distinguished the index from the label, made those fields private and supplied the page-specific explanations in evidence/docs-review.md.

The static failures were 13 CI scope tests where bash returned Wsl/Service/E_ACCESSDENIED and two red-cell ledger tests missing continuous_time_longitudinal/longitudinal-rows.csv.gz. Git also warned that it could not access the user-level Git ignore file, Permission denied. No permissions or checkout settings were changed. Scratch files were retained.

## Wide run and follow-up

None of the 311 IDs appeared among the 5,304 failing or erroring IDs. I sorted the tracebacks after running the supplied classifier. The counts below are disjoint.

| Count | Explanation |
|---:|---|
| 2,487 | Missing files or explicit lean checkout errors, excluding the known SNMM repeated-arm case from the classifier's 2,488 matches |
| 1,958 | Missing replicates key |
| 824 | Missing property_replicates key |
| 17 | Manifest comparisons with missing Parquet files |
| 13 | Incomplete sets of property failure files |
| 1 | Missing adaptive_iptw_repeats sizing replicates |
| 3 | Supplied base failures below |
| 1 | Trimmed hazard covariance, fixed after the wide run |

The one additional regression was test_longitudinal_ratio_trim_hazard.py::TestTheOperations::test_the_covariance_is_the_plug_in_covariance_of_the_curves. The held always and half policies shared rows, but ratio trimming withholds inference. Their three diagnostic contrasts had gained hidden variance. The first diagonal moved from 0.00011387236355920803 to 0.00033474108708428553. Section 3 ties the supplement to inference under the new interval. The fix uses the existing supplies_inference property to keep diagnostics on the curve alone. The records remain. The new full-fit regression checks all three contrasts. I reran the affected module, X334 and the 311 after the fix. The 230-file run was performed once as requested. Its totals describe the tree before the follow-up fixes.

I also checked the actual values supplied to the prediction order. A new full-fit test on the two paths (1, 0) and (1, 1) exposed an average over both levels at node two. All 252 predictions differed from the initial hazards. The fix uses the existing paths to condition on the observed prefix and the specified level. The risk is conditional on survival to the node. The new test passed after the fix. It checks the first decision against the initial mixture with weights .3 and .7, and the second against both initial hazards separately. A held decision uses the observed arm on later visits. No mechanism is fitted to build this record.

## Failures also present on the base

The supplied base run identifies three cases. I did not rerun the wide suite on the base.

- `test_each_recomputed_screen_row_matches_the_committed_rows[canonical-ltmle]`
- `test_snmm_few_folds_design.py::test_a_committed_repeated_arm_reads_again`
- `test_snmm_few_folds_design.py::test_the_committed_decision_reads_again`

Missing artifact errors, including missing replicates and property_replicates keys, are counted separately.

## Section 4 mutation results

| Test | Witness and result | Mutations detected |
|---|---|---|
| T1 | Known .5 tilt, scaled ATE endpoints within 1e-12 and MOVER over 5% longer | High-r guard also checked by T8 |
| T2 | Rare x2 half-widths and small x1.05 length passed | Direct width checks |
| T3 | Actual 5% stratum, disjoint strata, contrast, shared first regimen node, tilt and folded predictions passed | Row positions in place of indices |
| T4 | Leverage, df and cluster exclusions, margin and policy union passed | Direct formula checks |
| T5 | Endpoint SE and shift, .28 to .32 switch, gamma zero passed | Dropping endpoint supplement. Positive-supplement OVB fit also passed |
| T6 | Null and level grid, inversion and nesting passed | Direct grid checks |
| T7 | Mirror and skew direction passed | Flip skew sign |
| T8 | .29, .3, next float, .31 and one shared row at .1 passed | Remove sharing, remove correlation, reverse comparison, repeat one arm |
| T9 | Identical records, clusters, tiny tilt, one or 40 distinguishing rows, exact and near-zero risks passed | Variance branch and missing label |
| T10 | Removed and substituted components recompute scale and supplement | Direct copy checks |
| T11 | Weighted constant and empty cuts, fractional outcomes, alpha .10, three levels and missing outcomes, tiny weights, pre-bound order, cancellation, node residual, stopped follow-up, folded predictions passed | Credit through MOVER in the log plus both response orders, omitted retention and first split |
| T12 | Four-member band critical value, unchanged fourth band, widths and covariance diagonal passed | Standardize by summed SE, omit diagonal part |
| T13 | The larger supplement wins in both directions | Sum both |

Here FAIL means that the mutated function triggered the expected assertion. The point response lambda invokes test_response_order_and_tilt. The prediction lambdas invoke test_prediction_direction, and the gap lambda invokes test_constant.

~~~text
position test_indexed_rows FAIL
skew test_sign FAIL
share test_indexed_rows FAIL
r test_choice FAIL
reverse test_choice FAIL
same arm test_choice FAIL
variance test_no_gap FAIL
label test_no_gap FAIL
credit test_cancellation FAIL
outcome only test_first_regression_residual FAIL
node sum test_cancellation FAIL
bounded test_both_orders FAIL
unbounded test_before_bound FAIL
cell means <lambda> FAIL
sign test_cancellation FAIL
all rows test_three_levels_missing FAIL
observed test_three_levels_missing FAIL
whole test_cuts FAIL
gap <lambda> FAIL
V test_first_regression_residual FAIL
prediction <lambda> FAIL
up <lambda> FAIL
down <lambda> FAIL
last test_last_prediction_and_stopped FAIL
share prefix test_cancellation FAIL
full test_last_prediction_and_stopped FAIL
stopped test_last_prediction_and_stopped FAIL
MOVER test_choice FAIL
band test_bands FAIL
covariance test_bands FAIL
both test_supplements FAIL
end test_endpoints FAIL
observed retention test_retention_by_assigned_level FAIL
point observed response <lambda> FAIL
omitted retention set 2 test_stochastic_last_node_uses_follower_weights FAIL
first split test_learned_average_uses_all_splits FAIL
trimmed diagnostic test_trimmed_hazard_keeps_records_and_curve_only_diagnostics FAIL
~~~

## Files changed

- `docs/technical-reference/inference.md`
- `docs/technical-reference/method-evidence/cross-fitted-categorical-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/cross-fitted-competing-risk-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/cross-fitted-end-of-study-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/cross-fitted-survival-curve-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/cross-fitted-weighted-end-of-study-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/deterministic-point-treatment-regimes.md`
- `docs/technical-reference/method-evidence/eliminated-competing-events.md`
- `docs/technical-reference/method-evidence/hazard-mtp.md`
- `docs/technical-reference/method-evidence/hazard-multinode.md`
- `docs/technical-reference/method-evidence/hazard-time-varying-multinode.md`
- `docs/technical-reference/method-evidence/hazard-time-varying.md`
- `docs/technical-reference/method-evidence/incremental-propensity-interventions.md`
- `docs/technical-reference/method-evidence/known-mechanism-sample-weights.md`
- `docs/technical-reference/method-evidence/learned-rule-contrast.md`
- `docs/technical-reference/method-evidence/long-horizon-categorical-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/long-horizon-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/long-horizon-sequentially-doubly-robust-estimation.md`
- `docs/technical-reference/method-evidence/longitudinal-incremental-interventions-dropout.md`
- `docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md`
- `docs/technical-reference/method-evidence/mtp-boundaries.md`
- `docs/technical-reference/method-evidence/mtp-density-tails.md`
- `docs/technical-reference/method-evidence/mtp-policy-variance.md`
- `docs/technical-reference/method-evidence/mtp-pricing.md`
- `docs/technical-reference/method-evidence/ordinary-categorical-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/ordinary-competing-risk-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/ordinary-end-of-study-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/ordinary-survival-curve-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/ordinary-weighted-end-of-study-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/ovb-limit-coverage.md`
- `docs/technical-reference/method-evidence/point-modified-treatment-policies.md`
- `docs/technical-reference/method-evidence/point-survival-curve.md`
- `docs/technical-reference/method-evidence/point-treatment-survival-policies.md`
- `docs/technical-reference/method-evidence/repeated-cross-fitted-longitudinal.md`
- `docs/technical-reference/method-evidence/repeated-outcome-ipsi.md`
- `docs/technical-reference/method-evidence/repeated-outcome-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/repeated-outcome-sdr.md`
- `docs/technical-reference/method-evidence/separable-effects.md`
- `docs/technical-reference/method-evidence/sequentially-doubly-robust-estimation.md`
- `docs/technical-reference/method-evidence/stochastic-categorical-longitudinal-tmle.md`
- `docs/technical-reference/method-evidence/stochastic-point-treatment-regimes.md`
- `docs/technical-reference/method-evidence/stratified-incremental-msm.md`
- `docs/technical-reference/method-evidence/survival-dr-tmle.md`
- `docs/technical-reference/method-evidence/vector-modified-treatment-policies.md`
- `src/cleverly/estimators/_nuisance.py`
- `src/cleverly/estimators/tmle.py`
- `src/cleverly/inference/_hidden.py`
- `src/cleverly/inference/influence.py`
- `src/cleverly/inference/results.py`
- `src/cleverly/interventions/learned.py`
- `src/cleverly/longitudinal/drift.py`
- `src/cleverly/longitudinal/estimator.py`
- `src/cleverly/longitudinal/hazard.py`
- `src/cleverly/longitudinal/hazard_backward.py`
- `src/cleverly/longitudinal/separable.py`
- `src/cleverly/longitudinal/sequential.py`
- `tests/canonical/recorded-before.md`
- `tests/unit/test_correlated_contrast_interval.py`

Plan files changed in this repair

- build-report-repair.md
- evidence/low-r-overlap.csv
- evidence/check_repair_mutations.py
- evidence/docs-review.md
