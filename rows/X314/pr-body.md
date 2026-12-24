## What changes

Read `src/cleverly/estimators/drtmle.py` first. Guarded DR-TMLE arm estimates can have an apparently adequate inverse-propensity count while a few observations carry most of the corrected outcome weight. For independent, equally weighted complete observations with an ordinary estimated mechanism, the new check considers both the final residual coefficients and a separate calibrated frequency diagnostic. The existing sparse warning follows affected arms, contrasts and bands. An experimental interval stays visible. No standard error, point estimate, leverage adjustment or endpoint changes.

## Why this approach

Calibrating the main denominator alone can repair the propensity twice. On the wrong-propensity exact law this changes the treated, control and ATE standard deviation ratios to 1.010, 0.884 and 0.956. Recomputing the correction too passes the two saturated laws but understates variance in the tied-outcome H1 example. The shipped curve retains unit ratios on both exact laws. See `tests/unit/test_influence_gateaux_drtmle.py`.

The warning measures concentration. Clearing it cannot prove coverage or the required nuisance conditions. The historical sparse-arm diagnostic used a different stream from this study.

## Existing evidence

Eleven studies stand. The ledger and each study page give the scope of the earlier measurement.

- `canonical-drtmle`, `canonical-multi-arm-drtmle`, `canonical-stratified-drtmle`, `drtmle-one-wrong`, `drtmle-foldwise`, `drtmle-foldwise-n1500`, `multi-arm-drtmle-foldwise` and `stratified-drtmle-foldwise` retain every numerical estimate, comparison and interval in the same declared populations. Their studies did not measure which fits now carry this warning.
- `small-sample-wald` retains its withholding conditions. `default-simultaneous-bands` includes the same members and numerical bounds.
- `refuter-calibration-point` read the raw placebo statistic and p-value. A sparse original fit loses verdict eligibility. A sparse refit alone leaves that verdict unchanged. The historical configuration stays identified.

Declared treatment, missing-data, clustered, replicate, projection and survival routes are unaffected. Both t-reference studies exclude these DR adapters. The historical calibrated DR cell in `sparse-arm-support` remains an account of a different variance. No existing verdict needs a rerun.

## Shared changes

The Gateaux tests pin live corrections, main-only mutations and the H1 example. The AdaptiveIPTW refusal and DR warning use public treatment labels and have regressions for numeric and text levels. The phase cache reads floats at round-trip precision so interrupted evidence generation can preserve exact numerical records. Study-only test modules join the once tier. No exemption or threshold is relaxed.

## Documentation review

Docs-waiver: docs/development/pull-requests.md: The new study tests use the existing once tier without changing CI jobs, commands or pull request requirements.
Docs-waiver: docs/development/testing-strategy.md: Reading cached Python rows at round-trip precision changes neither the resume key nor which checkpoints a run reuses. The new test modules follow the existing tier rules.
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: Extracting the fitted arm score checks into _ordinary_propensity preserves ordinary TMLE calibration eligibility, arm counts and variance. The additional warning applies only to guarded DR-TMLE.
