# X334 CI repair 2

## Open question for the plan author

**How should the reach order and follower test handle a signed direct Riesz representer?** Section 2 requires the weight in the curve and its version before bounding, on every row at the specified level. Direct arm fits expose the fitted coefficient at the observed state and at the intervention state. They have no fitted treatment or response probability and no pre-bound probability column. The coefficient can be negative. Interpreting its reciprocal as a probability, taking its magnitude, clipping it or declaring a negative-weight follower absent would each impose a rule the plan doesn't give.

```python
from tests.unit.test_riesz_direct import _arm_law, _fit

fit = _fit(_arm_law(400, 1, 4)[0])
for member in fit.nuisance.riesz.members:
    print(member.level, member.alpha_star.min())
# 0.0 -0.11666790777360939
# 1.0 -0.014913610725395543
```

The affected registered point rows are **RZ01** (ordinary direct arm differences) and **RZ02** (direct arm differences with missing outcomes). I kept main's support decision when both arm records are absent on these rows. No probability was fitted or imputed, and no hidden variance was manufactured. The existing arm-leverage condition still applies. With the CI fixture without_arm_leverage, both rows are supported, while a fixed penalty stays experimental. With the ordinary leverage check, the three probes on main and the repair all read experimental for the same missing effective-count reason.

RZ03 covers a dose policy, which goes through the continuous ratio branch before the discrete propensity check. RZ04 is analytic. The RZ05 two-node direct comparison already has both records and reads MOVER in the direct longitudinal fixture. I did not change those paths.

## Reproduction on ff1ea347d

The six groups ran before any edits. The result was 17 failed and 29 passed in 121.39 seconds. The seven fast tutorial cases already passed. The other five reports all reproduced, including a fast bootstrap spread of 0.038142227243529586 versus 0.05324709438377334 and a saved-size ratio of 1.3311830354799146.

## Causes and repairs

1. The frequency-weighted bootstrap computes the spread of the influence curve. The materialized longitudinal replicate excluded a node supplement but otherwise read plugin_std_error, which now includes hidden variance. The point bootstrap refit had the same extra term. Both materialized paths now read the curve-only spread for studentization. The reported fit keeps its full standard error and interval. No change to the frequency calculations, resampling indices or gates.
2. A direct arm fit reaches the missing-record branch because it fits no propensity. That branch marked a registered fit experimental during estimate construction. The narrow exception above preserves main's decision pending the answer.
3. Advanced indexing with the full row sequence copied the propensity columns. The record also stored a new matrix of the fitted arm predictions. Full fits now retain direct references to the mechanisms, use the scaled outcome when fully observed and stack the initial arm columns only when read. After sharing the mechanism the ratio was 1.2946363884995897. After sharing the prediction columns it was **1.2567327639093955**, below the unchanged 1.3 bound. The round-trip test checks object identity and interval equality. The original deliberate whole-frame duplication still fails the size bound as intended.
4. For a missing treatment the recorded level is -1. Both observed lookups returned zero. The shared path evaluated 0/0 even at the last node. The ratio now divides only for recorded treatments and returns zero for a nonfollower. The row retains its mass in the current group. No warning filter or denominator floor was added.
5. Section 3 item 6 requires a diagnostic note. The existing diagnostic flag is what selects a bootstrap SD and range instead of an inferential SE and interval. It must be true with an added part. The fit summary and plot now explain that resampling observed rows cannot recover the added variance. The estimate's dictionary uses bootstrap_sd and the diagnostic range columns. The original boundary-node explanation remains for boundary nodes. On the ordinary 400-row IPSI panel the contrast adds 8.159957231827673e-6. On the same law with 800 rows it adds zero. On the repeated fit only the second IPSI contrast adds variance (2.6237039951494762e-5). The two existing tests still require a false flag without the part and experimental bootstrap support. These are the only existing tests edited.
6. In treatment-rules, gains prints the **lower and upper two-sided 95% confidence limits** for random offer minus no offers. The estimate remains +0.0262. Shared rows and correlation 0.869315 select skew_t, moving the limits from (+0.0113, +0.0422) to (+0.0108, +0.0417). The per-100 display still rounds to +1.1 and +4.2. The previous repair already refreshed this cell.
7. The plural subject was supplied in _summary/_estimates.py. Both vocabulary templates use the singular verb “makes”. The shared cause now reads “overlap or strong correlation between the two means”. The other causes are unchanged. I executed weekly-outcomes, sequential-offers and sequential-pricing with the repository executor. I compared every code and prose cell, output list, stream and image to HEAD. Only the ltmle stream in each notebook differs, and replacing the phrase and normalizing wrapping makes it identical. The executor also refreshed timings and provenance.

## Other paths checked

- The fast and materialized longitudinal tests compare individual draws and spread, including constant-node and frequency cases. The new point and longitudinal identity-resample tests compare the spread to the square root of the full refit's curve variance on positive-supplement examples.
- The two cluster jackknives delete clusters and consume point values. The existing independent point and longitudinal fits and frozen-split tests in test_cluster_jackknife passed. They do not studentize with a replicate SE.
- Point retargeting on cached nuisances and longitudinal bound replay must retain the added part. New checks compare those paths to full fits. The adaptive truncation tests also compare replay rows against fresh fits.
- The tilt tests now include a direct comparison with and without TiltInputs at zero and nonzero tilt, checking arm record identity, curve, estimate, added part, SE and limits. The sweep reuse and targeted missingness tests also ran. Continuous survival uses a separate bootstrap engine. The bootstrap, Riesz, jackknife, serialization and sensitivity files ran together.
- The three X334 modules are test_correlated_contrast_interval, test_separable_contrast_variance and test_fold_average_record. The new tests are in test_hidden_variance_refits.

## Comparison with e33d5e535

I materialized the 406 source blobs with git ls-tree and git cat-file --batch in scratch. I ran the same route fixtures and longitudinal drift fit against those sources and the repaired checkout. The stratum fixture came from e33d5e535 on both sides because the new signature assertion has no counterpart on that commit. For the response-order and bound replay pairs I used the uncalibrated parameterization. I compared estimates, added variance, standard errors and limits as hexadecimal floats, plus shapes, dtypes and hashes of the record arrays. **All 1,690 numeric snapshots matched bit for bit.** Sixty record snapshots changed only in the mechanism and order arrays, consistent with the prior calibration repair. This comparison covers the fixtures, not every possible fit.

## Files changed

- src/cleverly/inference/influence.py and _hidden.py
- src/cleverly/estimators/tmle.py and src/cleverly/longitudinal/estimator.py
- src/cleverly/_summary/_estimates.py and vocabulary.py
- tests/unit/test_ipsi_e2e.py, test_repeated_outcome_container.py and new test_hidden_variance_refits.py
- docs/examples/weekly-outcomes.ipynb, sequential-offers.ipynb and sequential-pricing.ipynb
- This report in the plans repository

## Commands and results

P and R denote the supplied Python and Ruff. Pytest used -p no:cacheprovider and a separate scratch --basetemp per run. Parallel runs used --dist loadgroup. BLAS was limited to one thread. The file list in scratch (ccfiles.txt) contains the 45 test filenames matching bootstrap, jackknife, riesz, sensitivity, serializ or study_source, plus ipsi_e2e, repeated_outcome_container, composite_missing_data, correlated_contrast_interval, separable_contrast_variance, fold_average_record, hidden_variance_refits, tilt_sweep_reuse, missingness_tilt_targeted, boundary_node_variance, truncation_label, point_contrast_support and adaptive_iptw_truncation.

```text
P -m pytest -q -n 8 <six reported groups on ff1ea347d>
17 failed, 29 passed, 5224 warnings in 121.39s
P -m pytest -q -n 6 <first five groups after repair>
40 passed, 36 warnings in 29.32s
P cccompare.py ccbase <e33d5e535 source>
snapshots 1690
P cccompare.py cchead src
snapshots 1690
P scripts/execute_notebook.py docs/examples/<stem>.ipynb --timeout 3600
sequential-pricing 0
weekly-outcomes 0
sequential-offers 0
P -m pytest -q -n 5 <58 files from ccfiles.txt>
2983 passed, 1 xfailed, 4763 warnings in 373.15s (0:06:13)
P -m pytest -q tests/unit/test_hidden_variance_refits.py
5 passed, 1 warning in 12.56s
P -m pytest -q -n 7 tests/unit/test_documentation_runtime.py -m 'not slow' -k 'conditional-effects or schedules-and-intensity or weekly-outcomes or separable-effects or treatment-rules or sequential-offers or sequential-pricing'
64 passed, 5191 warnings in 100.51s (0:01:40)
CLEVERLY_TEST_TIER=static P -m pytest -q -n 8 tests/unit
15 failed, 11935 passed, 1 skipped in 121.12s (0:02:01)
R check .
All checks passed!
R format --check .
4002 files already formatted
P -m mypy --cache-dir <scratch-cache>
Success: no issues found in 411 source files
git diff --check
No output
```

## Limitations and intervening checks

- The 58-file run collected the first three tests of the new file. I ran the entire five-test file separately after adding the saved-object and signed-weight checks. The existing expected failure in test_sensitivity_limit_coverage_design concerns committed interval values that predate the leverage correction and calibrated variance propensity.
- An interim new test looked for the short diagnostic line in the individual estimate's table. The line is returned by bootstrap_line. The fit summary prints the longer explanation. I checked both presentations and the dictionary. Initial Ruff findings were two line lengths and one dict literal. I fixed them.
- I used the previous notebook run's process-only scikit-learn logistic deprecation filter for the executor. No pytest or library warning filter changed. IPython reported “Could not set permissions” for profile_default/security and profile_default/pid. Git reported “Permission denied” for the user git/ignore file. I left those files alone.
- The static failures are 13 cases in test_ci_scope_sites (Bash E_ACCESSDENIED) and two cases in test_red_cell_ledger (FileNotFoundError for tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz). I did not retry the denied actions. The lean checkout omits study data. No wide suite or study refits were run. Scratch remains. No commit or push.
