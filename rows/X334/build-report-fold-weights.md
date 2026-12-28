# X334 fold weights, revision 13

## Open questions and limits

The fold-average rule is settled. I found a separate discrepancy on a static, non-fold-average fit with an estimated and calibrated propensity. The variance curve uses the calibrated submodel while the policy record retains the targeting mechanism. The CV record's row weights are correct in both configurations. I left the mechanism and all numbers of that route alone as requested.

On the unequal weighted CV fixture with intercept-only regressions within folds, the largest absolute difference between the signed record sum and the reported curve was about 0.00016518 with calibration on. In the first fold the record has g = (0.5, 0.5), while the two nonzero covariates in the variance submodel are about 2.00011283 and 1.99988676. The same identity holds to 1e-14 when both read the targeting mechanism. The discrepancy is upstream of fold_record. To reproduce with the new test fixture, use the following in a test accepting the folds fixture.

```python
frame = _frame(True)
result = TMLE(
    estimands=["ey1", "ey0", "ate"],
    outcome_learner=DummyClassifier(),
    treatment_learner=DummyClassifier(),
    n_folds=3, random_state=1, simultaneous=False,
    cv_evaluation=True, calibrate_propensity=True,
).fit(frame, treatment="A", outcome="Y", covariates=["W"], weights="w").single()
a, b = (result[key]._record for key in ("ey1", "ey0"))
print(np.max(abs(_signed(a, b) - result["ate"].influence_curve[a.population.rows])))
```

## Support

**No currently supported fold-average policy reads this supplement.** The fitted point policy row T-point-mtp-tuning.fitted and the tuned and fitted longitudinal G41 rows cover Gaussian or bounded outcomes. The point builder runs for binomial outcomes and the longitudinal builder for mean bounds (0, 1), which parameter_bounds supplies only for binomial outcomes. The binary reference fits all retain experimental support. Ordinary supported binary fits still use their existing records. No support labels, thresholds, floors, laws or existing tests changed.

## Changes

The point record uses the held-out mask of the current estimate and its own weights. Component c contributes its mixing weight times W / W_c only on its rows. This applies to categorical induced probabilities and to the dose design. Both the prediction and the observation mechanism at an assigned level read the active component. Strata compute the total and component masses within stratum.

The longitudinal record scales the first chance once by W / (V W_k), using the fitted plan's fold assignment. Further nodes inherit the factor through the shared prefix and the follower weight. Neither builder scales the mechanism, its bounds, observation weights or residuals. The record removes the factor for sharing and policy identity. In the longitudinal memory guard the scale costs eight bytes per person per fold-average plan across all horizons. The first scaled matrix uses eight bytes per person per level where the original was a view. An already counted categorical MTP matrix is counted once.

The existing fold_record stacks normalized fold weights times n / (V n_k). The test checks that against w_i / mean(w) times W / (V W_k) on rows indexed by the stored population. No change was needed in that combiner.

## T11 and signed parts

The independent reference and the fitted records agree.

| Fixture | Added variance | Curve variance |
|---|---:|---:|
| Levels | 3.861758e-6 | 2.9365323e-5 |
| Dose with shifts 0.5, 0.2 and 0.8 | 1.948012e-5 | 2.6319020e-5 |
| Longitudinal node | 3.526520e-6 | 2.9080839e-5 |

In the first fold, 150 followers carry mass 200 among 1,200 people. The squared reach divided by z squared is 4.267261074937384e-6. Subtracting the level-one residual credit gives the tested 3.861758e-6. The reference script was written against the old tree. Its final longitudinal comparison multiplies the already corrected first chance by r a second time, yielding 6.585419e-6 and an error of 0.42. Its unmodified record now has error zero.

I checked the signed group sums against independently weighted residual covariates on unequal folds of sizes 300, 400 and 500, with uniform and nonuniform observation weights. For longitudinal fits the two plans have different targeted regressions. I used one common residual at a time and compared its coefficient against the difference of the fitted clever covariates at that visit. This checks one and two nodes, including a policy fitted only at the second decision. Other checks cover ordinary modified policies, identical maps, static stacked and CV arms, ordinary longitudinal maps and an incremental intervention. The separable module retains its signed G49 curve check.

For point means I also removed the residual from the fitted calculation by setting the outcome to its targeted prediction. Subtracting those plug-in curves from the original curves gives the signed residual part directly. This check covers the dose, fixed and fitted level maps, a randomized map with a different branch count across folds, a policy copying its comparator and two strata with different fold masses. Separate component predictions and response chances check that an inactive map cannot overwrite the active one. The last two randomized cases and the direct curve subtraction were added after the 115-file run and passed in the final X334 run. Library code was unchanged between those runs.

## Mutation controls

Each change was applied in memory, caused an assertion failure and was restored before the next one.

| Change | Test witness |
|---|---|
| Use the maps of all folds | Point levels |
| Count rows instead of summing weights | Weighted levels |
| Remove r from the level chances | Weighted levels |
| Leave the dose divided by V | Weighted dose |
| Let other folds write predictions and observation chances | Distinct component columns |
| Omit longitudinal r | One node |
| Apply r at every node | Two nodes |
| Compare the scaled chances for identity | Fitted keep versus fixed keep |

## Exact comparison

I archived src at e33d5e535016f3ce030b611e0317ec2b17e28938. A standalone driver invoked all parametrizations of the existing X334 contrast module and the same drift fit using the archived source, then the working source. The archived run produced 1,755 snapshots before drift and 1,761 in total. The working run produced the same counts. All 1,761 matched on names, hexadecimal estimates, added variances, standard errors, intervals and the previous record data. This includes array shape, dtype and byte hashes through repeated splits. The new fold scale has no counterpart in the archive. The comparison is a sample of unaffected fits.

## Files

- docs/technical-reference/inference.md
- src/cleverly/estimators/tmle.py
- src/cleverly/inference/_hidden.py
- src/cleverly/longitudinal/estimator.py
- src/cleverly/longitudinal/_memory_guard.py
- tests/unit/test_fold_average_record.py
- rows/X334/evidence/check_fold_weight_mutations.py
- rows/X334/build-report-fold-weights.md

## Commands and last lines

P and R denote the supplied Python and Ruff. All pytest runs used -p no:cacheprovider, their own scratch --basetemp and one BLAS thread. The X334 set consists of test_correlated_contrast_interval.py, test_separable_contrast_variance.py and test_fold_average_record.py. The 115-file list includes test filenames containing fitted_policy, fold_average, learned_rule, tuned_cap, longitudinal_memory_guard or longitudinal_record_memory, plus files containing fold_average or FittedPolicy.

```text
git archive -o foldbase.tar e33d5e535 src
tar -xf foldbase.tar -C foldbase
No output from extraction
P foldcompare.py basefold foldbase/src
snapshots 1761
P foldcompare.py afterfold src
snapshots 1761
Comparison by field
1761 1761 [0, 0, 0, 0, 0, 0] True
P evidence/fold_weights.py
signed parts less the residual part of the curve: 4.2e-01 with r, 0.0e+00 without
P evidence/check_fold_weight_mutations.py
compare scaled policies copy FAIL as expected
P -m pytest -q -n 8 --dist loadgroup <X334 set> --tb=short
96 passed, 40 warnings in 37.35s
P -m pytest -q -n 8 --dist loadgroup @foldall.txt --tb=short
3 failed, 8419 passed, 2 skipped, 107372 warnings in 1586.62s (0:26:26)
P -m pytest -q tests/unit/test_fold_average_record.py --tb=short
25 passed, 19 warnings in 4.97s
P -m pytest -q -n 8 --dist loadgroup <final X334 set> --tb=short
98 passed, 40 warnings in 30.90s
P -m tests.prose --path docs/technical-reference/inference.md
Split one only where it carries more than one idea.
CLEVERLY_TEST_TIER=static P -m pytest -q -n 8 --dist loadgroup tests/unit --tb=short
15 failed, 11895 passed, 1 skipped in 193.01s (0:03:13)
R check .
All checks passed!
R format --check .
3988 files already formatted
P -m mypy --cache-dir <scratch>
Success: no issues found in 410 source files
git diff --check
No output, exit 0
```

## Failed checks

- test_learned_rule_arms_design.py, test_the_fit_is_the_declared_one expects infinity in LogisticRegression.C. The installed scikit-learn 1.10.0 returns "deprecated" for this estimator with alpha=0. I invoked this test directly with the archived e33d5e535 source and reproduced the assertion on line 288. I left the assertion unchanged.
- The two TestTheRunForm failures in test_learned_rule_study_harness.py report that the lean checkout omits three committed files for learned_rule_cvtmle, including harness.csv.gz. Neither operation was retried.
- Static had 13 failures in test_ci_scope_sites.py with Bash reporting E_ACCESSDENIED. The two test_red_cell_ledger.py failures lack continuous_time_longitudinal/longitudinal-rows.csv.gz. I did not bypass the refusal. The prose report had no finding in the added paragraph.

During fixture development the default nonlinear RR and OR targets were refused under cv_evaluation=True. I left those targets alone. The CV test requests only linear means and the ATE. The weighted randomized longitudinal fixture requires the declaration mechanism_law="target" and the stratum fixture requires S among the adjustment columns. Both declarations are explicit. Git warned that the user-level git/ignore file was inaccessible, “Permission denied”. I left it alone.

No 230-file run, study run, refit job, commit or push. Scratch files and logs remain.
