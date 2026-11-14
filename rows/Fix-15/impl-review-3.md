# Fix-15 PR 3, implementation review 3

Commit b1015bc on `fix15-pvalues`, reviewed against `origin/main`. The reviewer edited no files.
Every test ran serially with `OMP_NUM_THREADS=1`.

## Verdict

The change is correct and leaves every registered study unchanged. There is no high finding.
One medium finding: the `future_treatment` half of the change has no witness test. The other
findings are low and cover report wording.

## What was verified

- **Nulls.**
  - `future_treatment` passes `0.0`. Its control estimate is the point-TMLE `ate`, on the
    difference scale with no transform, so 0 maps to 0.
  - The negative-control outcome passes `no_effect_null` on the reported scale. That value is
    1.0 for a ratio, which `_map_null` takes to log 1 = 0 (influence.py:1334-1337). It is 0.0
    for a difference or a `paf`.
  - Passing a log-scale 0 for a ratio would raise `ValueError("a ratio-scale null must be
    positive")`, so the ratio test in test_capability_row_predicates.py already guards that
    mistake.
- **Range-logit path.** Neither caller can reach it. `_range_scale` (influence.py:1185)
  needs `scale == "level"` and bounds (0, 1). `_no_effect_null` (refute.py:1511) returns
  `None`, and so refuses, for every level-scale target. `paf` has `scale="fraction"`. The commit
  message and code comments mention range-logit, but that case cannot occur here. No harm
  follows.
- **Statistic on the ratio and t cases.** `wald_statistic` returns `(value - null) / se` as the
  statistic in every case (delta.py:407). For a ratio that is `(log_psi - 0) / se`, which is the
  old log-scale z. For a few-cluster t it is the same z with a t tail. `passed` reads only the
  p-value and whether `z` is finite (refute.py:5563). That matches the interval.
- **Structural and longitudinal refits.** Both build `ParameterEstimate` through `make_estimate`
  (longitudinal/structural.py:1834, longitudinal/estimator.py), so `_plugin_wald_test` exists.
  No production refit returns a duck-typed object. The only `SimpleNamespace` refits in the
  tests feed `placebo`, `random_common_cause` and `subset`, and those paths were not changed.
- **Registered studies.** I probed each negative-control cell with a wrapper around
  `_plugin_wald_test`: point cells T1, T2 and D1, and longitudinal cells S1, I1, B1, B2, B3 and
  SN1. Each ran 2 trials, with the NC and the NCU control.
  - Every control estimate had `reference_df=None`, `rule_widened=False`, `policy=None`, no
    test scale, no transform and status `influence_curve`.
  - The new statistic and p-value equal the old `psi/SE` normal values exactly
    (|dp| = 0.0 in every row).
  - No study uses `future_treatment`.
  - So `refuter_calibration_point` and `refuter_calibration_longitudinal` cannot change result,
    and neither needs a regeneration.
- **Witness.** I reverted the NCO p-value to the normal tail in a scratch copy of `src`.
  `test_a_few_cluster_control_reads_the_t_reference` then fails, and the 40-cluster test still
  passes. The witness is meaningful.
- **Tests run** (all pass; 205 + 425 + 25):
  - test_refutation_reference.py
  - TestReportedScaleNoEffectNull
  - test_longitudinal_negative_controls.py
  - test_structural_refutation.py
  - test_refutation_gate.py
  - test_adaptive_iptw_refute.py
  - test_post_fit_assessment_battery.py
  - test_check_summaries.py
  - test_longitudinal_mixed_node.py
  - test_generated_outcome_refutation.py
  - both refuter-calibration registry tests and the longitudinal design test
  - test_documentation_prose.py

## Findings

### Medium

**M1. The `future_treatment` change has no witness.** The code is at
src/cleverly/validation/refute.py:4563-4565. `_future_treatment_test` passes the cluster column
on to its control fit (`id=cluster`, refute.py:4531-4538). A clustered longitudinal fit with
fewer than 40 clusters therefore now reads a J-2 t.

I reverted only this p-value to `2 * norm.sf(|z|)` in a scratch copy. Every future-treatment
and refutation test still passes: test_longitudinal_negative_controls.py, the post-fit battery,
mixed-node, check-summaries and test_refutation_reference.py, 233 tests in all.

- **Failure scenario.** A later refactor puts the normal tail back for `future_treatment`. A
  12-cluster panel then prints a p-value that is too small, and no test fails.
- **Fix.** Add a clustered longitudinal case to test_refutation_reference.py that asserts
  `statistic_pvalue == 2 * t.sf(|z|, J - 2)` for `future_treatment`. The doc sentence at
  validation-methods.md:3267 currently cites no test for this.

### Low

**L1. A negative-control verdict can be withheld without a reason.** The code is at
refute.py:5543-5563. When the control refit carries a status in
`UNREPORTED_INTERVAL_STATUSES` (`constant_arm_cell_plugin` or `out_of_range_plugin`),
`_plugin_wald_test` returns `statistic = nan`. Then `z = nan`, `pvalue = nan` and
`passed = None`.

Before this change, `z = psi / plugin_se` was finite, and the test passed or failed on a
p-value the package itself declines to report. So `None` is the better outcome. However:

- `withheld` stays `""`.
- On an L2/L3 rung, the summary prints only "is studied, but gives no pass or fail on this
  report" (`_refute_summary._evidence`).
- The detail prints "z = +nan".

**Failure scenario.** A binary negative control has a single observed value in one arm of a
stratum. The user sees a studied test with no verdict and no explanation. **Fix.** Set
`withheld` to a clause such as "the control fit reports no interval
(constant_arm_cell_plugin)". The same applies to `future_treatment`, although its `passed` is
always `None` at L0.

**L2. The printed z can disagree with the verdict under a stopping-rule margin.** The code is at
refute.py:5571-5574 and 4573-4576. On a `rule_widened` longitudinal control
(longitudinal/estimator.py:4393 and 4527), the p-value subtracts `margin / se` but the statistic
stays the raw z. A detail such as "z = +2.3 standard errors" can sit beside `passed=True`. This
is correct, because the test inverts the widened interval, but the report does not say so.

Under the policy-weighted rule, the statistic may also be in policy-SE units while the "z"
label stays the same. A clause such as "(the interval adds the stopping-rule margin)" when
`refitted[estimand].rule_widened` is true would explain it. This is cosmetic.

**L3. The ratio mutation targets the estimate, not `refute`.** The test is at
tests/unit/test_capability_row_predicates.py:845-853. It patches
`ParameterEstimate._null_inference_value`. That shows the reading goes through the estimate's
null map, but it mutates influence.py arithmetic, not anything in refute.py. The likely
regression in refute.py is passing a log-scale null or computing its own deviation. Passing 0
is already caught by the `ValueError`, and the main `statistic == log 2 / 0.1` assertion catches
the rest. The mutation is acceptable but redundant. A patch of the null refute passes, for
example `no_effect_null -> 0.5`, would be a mutation of the changed code.

**L4. The `control_se > 0` and `std_error > 0` guards are now redundant.** They are at
refute.py:4564 and 5544. `wald_statistic` already returns NaN for a non-positive or NaN SE
(delta.py:405). Keeping them is harmless.

**L5. The comments name an unreachable case.** The commit message and the comment at
refute.py:4561-4562 name the range-logit scale. As shown above, neither caller can reach it.
The docs table row is accurate.
