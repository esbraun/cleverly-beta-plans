# X352 build report

## Open questions

**Hold for review.** Three questions remain. Run `python ../plans/rows/X352/evidence/build/questions.py` from the library root. This uses unit fixtures. The output is in `questions.txt` beside the script.

1. How should a repeated tilted fit combine the exact changes? At gamma 1, each of three splits withholds `par`. Each has zero linear addition and a positive exact addition. The median retains its complete variance and has no separate exact change, so it shows the bound. Rev 12 specifies the median for the reported variance and the 1.1 check for a solve. I left the repeated decision unresolved. This can expose a bound that every split withholds.
2. How should the registered tilt study score a withheld row? Its `tilt_rows` raises `AssertionError par[gamma=1] carries no finite targeted standard error` on the single-fit example. I left its scorer untouched. All three available registered readings were shown. The full count and coverage remain unknown.
3. Does T12 require identical rejection decisions at the boundary? The prescribed log ratio has limits [0.725324, 1.003614] and p = 0.05511. The identity-scale fraction has limits [0.008170, 0.285437] and p = 0.03838 on the same data. The acceleration reverses and the variance addition scales by the squared ratio. Both reject in the expected direction on a larger fixture. I kept both specified scales and pinned both examples.

## Scope and departures

Built on `codex/x352` at `83bee4ba4e26bfa47c076001bf083963fe3badc5`. No commit, push, registration or registered X352 draw. The existing studies still need full verdicts.

- The pre-code list had 99 rows. During verification I removed three three-arm band rows whose band contains only means and ATE, added two submodel witnesses, three efficiency rows and the reported-SE slope, and included the three tilted reads in the same file. The final inventory has 105 rows. The complete list came later than requested.
- The red run used the initial 17 cases. I expanded the tests and ran mutations after implementation. I corrected a new leverage expectation that applied its multiplier twice and replaced an assumption of identical borderline decisions with the two T12 examples above.
- The median stores a marker for whether its splits were checked and whether they carried an addition. It stores no separate T. This preserves skew inference when all additions vanish and lets bootstrap summaries explain the variance. A standalone skew flag on a mapped estimate without policy context keeps its old behavior.
- AdaptiveIPTW uses its one fitted natural-course response mechanism per row across levels and the arm-specific mechanisms for the arm solve. Its estimated-mechanism fits keep their existing inference restrictions. The internal `ArmMean` tuple gained a residual field, which changes its positional length.
- I placed the draft study page in the technical reference linked from its index and inference page. The method-evidence directory requires a registered family. Seven proposed docs waivers are in `waivers.txt`.
- A blank argument in the first version of the repair response file caused pytest to expand beyond the selected paths. I interrupted that run at 25%. Its progress log includes errors and failures without a final list. I cannot establish every test collected or exclude collection of `test_method_evidence.py` in that run. I discarded its results, removed the blank argument, checked collection and ran the explicit repair paths. The intended runs excluded that module.

## X334 and implementation

The scoped `git diff 61b1a14a..83bee4ba --` on `inference/{_hidden,influence,results,policy}.py`, `estimators/tmle.py` and `longitudinal/estimator.py` is summarized in `x334.txt`. No change to `hidden_variance`, `_groups`, `PolicyRecord`, its construction for these calculations, the flag calculation, 1.3 limit or 1e-9 tolerance. BASE added a reason for dropped variance on derived inputs, distinguished the bootstrap hidden-variance notice from a boundary node, and changed curve-only fold/node handling and constant detection. The section 2a.1 rerun condition did not fire.

X352 uses signed gradients and shared rows for the variance addition, maps it with the contrast, separates curve variance from the supplement, and combines complete split variances. It builds mediation records and separate residuals for the reference arm and natural course. Each single tilted solve checks the exact change against the linear one and reports `few_responders` above 1.1. The point remains visible. No support category, gate, seed, law, floor or flag limit was revised.

The only edit in `longitudinal/estimator.py` is the `LongitudinalResult.ratio` docstring. No X385 code or longitudinal mean-withholding edits. Shared inference edits include `ParameterEstimate.__post_init__`, `_apply_bound`, interval and test readers, `median_estimates`, `median_covariance`, `ratio_contrast`, `smooth_contrast`, `transform_estimate` and `median_derived`. The complete symbol search is in `symbols.txt`.

## Test witnesses

BASE gave **15 failed, 2 passed** in 3.42s, including red `mediation_rare`, `paf_hidden`, `paf_median` and `paf_missing`. The initial source and log are `red.py` and `red.txt`. The final interval file passed 70 cases. `mutations.py` changed one function in memory at a time and restored it in `finally`. **36 of 36 failed by assertion.** The initial natural-solve kappa mutation survived until I added a distinguishing witness. Rows without a named mutation give the direct check.

| Test | Passing check and mutation result |
| --- | --- |
| T1 | Risk, odds and survival formulas, numerical gradients and transformed limits. Positive second slope failed. |
| T2 | Disjoint arms, reciprocals and regimens held their intervals. Dropped and reversed overlap tests failed. |
| T3 | Point rules, stochastic, modified, tilted, fold, longitudinal, held, separable, mediation and attributable routes passed. Blip and structural coefficients, the aTMLE trial contrast and continuous survival functionals kept their existing behavior. |
| T4 | Leverage, margin, both policy-union limits, cluster and reference-quantile formulas passed. |
| T5 | Larger supplement, leverage and complete split variances passed. Separate medians, first split alone and transforming last failed. |
| T6 | Interval reference, E-value limit and refuter agreed. |
| T7 | Null inversion, signed statistics, negative transform, nesting and reciprocal limits passed. |
| T8 | Ratio, log transform and direct maps agreed on one and three splits at relative 1e-12. |
| T9 | Bounded-only, raw-only, mass ordering, omitted prediction cuts, signed grouping, omitted shared/level/follow-up views, adding views, one side, swapped slopes, reversed acceleration, swapped early slopes, dropped early events, removed credit factor, summed node variances and dropped label all failed. |
| T10 | Containment passed for 2,000 variance settings and 2,000 more spanning the flag. |
| T11 | Missing and incompatible records and derived inputs on one and three splits passed. |
| T12 | Hand sums, separate solves, numerical tilt derivative and mapped limits passed, subject to question 3. Bounded natural weight, single residual, joint chance, separate squares, omitted or wrong-solve kappa, response credit, copied T and unchanged acceleration sign all failed. |
| T13 | Curve-only band critical value, complete widths and covariance diagonals passed. Curve-only median covariance failed. |
| T14 | 1.299 and 1.301, median flags and single-decision additions passed. |
| T15 | Both ends, empty and mixed cuts, threshold equality, visible points and withheld limits passed for individual solves. Missing mirror, slope alone and joint gamma decision failed. |

`reference.py` generated record witnesses. `sums.py` matched 311 calculations against the plan reference. The point checks included first fits, fast bootstrap, serialization and retargeting with plain, stratified, weighted and clustered inputs, with and without missing outcomes. `adaptive.py` also checked both forms and declared and estimated mechanisms. AdaptiveIPTW refuses bootstrap by design. Coverage is limited to those fixtures and combinations.

## Bit-for-bit comparison

`python compare.py` in each tree produced identical `base.json` and `tmle.json`, SHA-256 `b78b643c0c972f6df78216665209163dd33b7f79b3f2e5ebb58e9b7221cec36c`. The 30 estimates comprise two static targets, four static ratios including reciprocals, one clustered ratio, four replicate-weight ratios, four case-control targets, four continuous-time arm ratios, four always/never ratios, six tilted arm targets and one difference. Compared hexadecimal numeric values, curve bytes by digest, labels, reasons, inference status, interval scale, summaries, dictionaries and ordered warnings.

## Registered cells and refits

`audit.py` and `gates.py` read declarations and committed tables. `gates.csv` lists each row with its family. Braces below expand independently. C means `{correctly_specified,noise_control,shrunken_se_control}` and B means `{simultaneous_band,pointwise_joint_control}`. The declared static ratios and regimens separating immediately stay outside the rule. Floor-only readings on unchanged sets of fits rely on containment.

| Study | Rows | Cells |
| --- | ---: | --- |
| canonical-stratified-tmle | 11 | `v{0,1,2}_par__C`, `strata__B` |
| ctmle-oat-per-arm-parametric-extensions | 12 | `{binary_population,weighted}__{par,paf}__corrected`, `three_arm__{par_1,paf_1}__corrected`, `binary_population__par__{noise_control,shrunken_se_control,shipped_curve__shrunken_se_control}`, `binary_population__B`, `binary_population__shipped_curve_band_control` |
| mar-attributable-tmle | 14 | `{par,paf}__{correctly_specified,inflated_se_control}`, `par__{noise_control,shrunken_se_control}`, `attributable_{binary,binary_cvtmle,three_arm,weighted}__B` |
| mediation-static | 21 | `{S0_nie,S_iie,S_iie_rr,Sv_iie}__C`, `{S0_nie,S_iie}__alternative`, `null_iie_iie__sharp_null`, `S_iie__{pooled,shipped,n_500,n_2000,n_8000,reported_se}` |
| mediation-incremental | 44 | `{S,S0}_{de,ie,te}_x{0.5,2}__C`, `{S,S0}_{de_x0.5,ie_x2}__alternative`, `{null_ide_de,null_iie_ie}_x{0.5,2}__sharp_null` |
| missingness-tilt-inference | 3 | `natural_course/par[gamma={-1,1,2}]` |

Run `python ../plans/rows/X352/evidence/build/refits.py --full SLUG` once per slug below on a full checkout. This emits diagnostic rows. The original study summaries must still derive controls, rates and verdicts. `--budget` counts keys without sampling. The reported-SE slope uses the three size groups and has no independent key.

| SLUG | Available readings replayed | Full keys | Estimated CPU-hours |
| --- | ---: | ---: | ---: |
| canonical-stratified-tmle | 4 | 2,400 | 0.30 |
| mar-attributable-tmle | 6 | 13,600 | 2.66 |
| ctmle-oat-per-arm-parametric-extensions | 7 | 58,000 | 11.08 |
| missingness-tilt-inference | 3 | 8,400 | 1.28 |
| mediation-static | 0 | 34,000 | 3.04 |
| mediation-incremental | 0 | 20,000 | 1.20 |

All available extracts matched a replay key. At replicate 0, each of the three tilt intervals covered and none was withheld. Timings extrapolate the whole available replay per key, conservatively counting grouped fits multiple times for MAR and extensions. Mediation uses smoke timings from different laws as rough proxies. Missing `property-replicates.parquet`, tilt `replicates.parquet`, `settle.csv` and the stratified `interval-audit.parquet` prevented the full comparisons. **No registered verdict is established.**

## New study

`python -m tests.studies.policy_ratio_interval OUTPUT.csv --smoke 5` used only stream 935202, indices 0–4. The two-key pilot was a subset. The final smoke returned 225 readings from 125 data sets, zero lost and two withheld. Design and synthetic scoring tests exercised the gates. No coverage conclusion follows.

`plans/rows/X352/runner-brief.md` assigns 25 laws of 4,000 keys to four lanes on four cores and 14 GB total. At 100,000 data sets and 45 readings per index, the two projections are 4.57 and 3.46 CPU-hours. Reserve 10 CPU-hours. The longest projected lane is 1.55 hours with an eight-hour shard limit. Stream 935201 remains unused pending design review.

## Files changed

Paths below are relative to `tmle` unless prefixed with `plans`. Grouped names share the indicated extension.

- `src/cleverly` Python files — `_summary/_estimates`, `estimators/{_mediation_targeting,_strata,base,iptw,mediation,tmle,two_phase}`, `inference/{_hidden,_summaries,influence,policy,results}`, `longitudinal/estimator`, `sensitivity/{_objects,_summaries,_tilt_targeting,missingness}`, `survival/result`, `targets/builtin`.
- Added `tests/studies/policy_ratio_interval.py` and `tests/unit/test_policy_ratio_interval{,_design}.py`. Updated `tests/tiers.py`, `tests/docs_map.py` and `tests/canonical/recorded-before.md`.
- Shared checks in `tests/unit` — `_inference_status_support.py` rebuilds the new scales. `test_missingness_tilt_targeted.py` requires exactly the two attributable bounds withheld on its gamma 1 fixture, all points present and all other limits present. `tutorial_semantics/population_impact.py` pins the re-executed interval crossing at 3.94 instead of 3.98 and retains the numerical zero check.
- `docs/examples/population-impact.ipynb`, `docs/api/sensitivity-validation.md`, `docs/development/releases.md`, `docs/user-guide/{assessment,inference,mediation,reading-output,results-assessment,sensitivity,survival}.md`.
- `docs/technical-reference/{adaptive-iptw,index,inference,longitudinal-tmle,mediation,point-treatment-tmle,policy-ratio-interval,validation-methods}.md`.
- `docs/technical-reference/method-evidence` Markdown pages — `adaptive-iptw{,-pairing}`, `canonical-point-treatment-tmle`, `five-fold-cvtmle`, `incremental-mediation-effects{,-slow-g}`, `mediation-effects`, `missing-outcome-attributable-effects-tmle`, `missingness-tilt`, `outcome-adaptive-per-arm-c-tmle{,-parametric-extensions,-strata-missing}`, `repeated-cross-fitting`, `stacked-point-treatment-cv-tmle`, `stratified-point-treatment-tmle`.
- `plans/rows/X352/{build-report.md,runner-brief.md,evidence/build/}` contains the report, runner instructions, scripts, selections and small outputs.

## Commands and remaining checks

Used Python 3.13 with the selected tree’s source and root first on PYTHONPATH. Checked the imported package location. Pytest used `-q -p no:cacheprovider --tb=short --disable-warnings` and a fresh temporary directory per run. The broad runs used two workers. `selection.py` searched changed definitions, fields, routes, memory guards and reviewed functions. It found 1,337 candidates. I limited the main selection to 124 nearby files including 28 guard or review matches, plus the repaired evidence-page check. BASE ran the failing subset under the size exception. `checks.txt` records individual failures and run endings.

| Command or selection | Last result |
| --- | --- |
| `python -m pytest` with `CLEVERLY_TEST_TIER=static`, `-n 2 --dist loadgroup --ignore=tests/unit/test_method_evidence.py` | 16 failed, 12,316 passed, 1 skipped |
| BASE static failure files | 15 failed, 118 passed |
| `python -m pytest` on `nearest.txt` plus evidence pages | 29 failed, 8,427 passed, 4 skipped |
| BASE `failures.txt` | 15 failed, 14 passed |
| Repair selections including `repair.txt` | 439 passed, then 763 passed |
| Population-impact runtime including slow checks | 10 passed, 337 deselected |
| Subsequent focused checks | 276 passed, then 231 passed after resolving the new T12 expectation |
| Two-phase files, ledger and evidence pages, final interval file | 136 passed, 654 passed, 70 passed respectively |
| `python -m ruff check .`, `python -m ruff format --check .` | All checks passed! 4,116 files already formatted |
| `python -m mypy` | Success, no issues found in 415 source files |
| Scoped `git diff --check` | No output |
| `python impact.py` wrapping `tests.docs_impact` with scoped paths and proposed waivers | PASS |
| `python docs.py` offline Sphinx | ExtensionError, missing `myst_nb` |

The build-only failures were repaired in page placement and routing, interval flags and variance documentation, tilt payloads and calibration, the rule-limit mutation witness and the notebook. No known regression remains in the completed comparison. I reran affected files after repairs. The rest of the suite remains for CI.

**Environment failures on BASE.** Thirteen `test_ci_scope_sites.py` checks require Bash, which could not start.

**Missing-data failures on BASE.** Two static ledger checks need `continuous_time_longitudinal/longitudinal-rows.csv.gz`. Fifteen nearby failures need the mediation static and incremental property tables, static replicate table, slow-g property table, `mtp_pricing/replicates.parquet`, `option_ratio_trim/property-replicates.parquet` and the replicate-weight TMLE and LTMLE pilot rows. These prevented committed-row and pilot verification. The full docs build, full registered verdicts and the three opening questions remain outstanding.

## Repair

**All 30 unaffected estimates in the [comparison](evidence/repair/compare.txt) were bit-identical to `eee5c462`.** Neither the main merge nor the repair moved a compared result. The two files matched on hexadecimal values, curve digests, labels, reasons, summaries, tables and warnings. The merge retained both sets of notes in `tests/canonical/recorded-before.md`.

- [Repeated tilt](evidence/repair/repeated_tilt.txt) now uses the median of the splits’ own standard-error ratios for `par` and `paf`, averaging the two central ratios for an even count. Above 1.1 the bound reads `few_responders`. With zero, one, two or three splits withholding, the review script counted 202, 23, 15 and 60 fits respectively. The repair withheld **75 of 300** and showed **225 with coverage 0.969**.
- [Fold evaluation](evidence/repair/fold_evaluated.txt) pools the two records once with each row’s fold slopes. All three review laws gave mean standard-error factors of **1.00** for `par`, `paf` and `ate`. Tests check zero for pooled groups with both values, the hand sum for an empty side and squared weights for baseline strata.
- The registered tilt study marks withheld rows, retains the point and writes missing limits and standard error. Both coverage calculations count a miss. The summary reports the withheld share when withholding occurs. The standard-error ratio and its bootstrap use only shown rows. Rows with limits keep their format and values. T12 retains both examples and checks direction on the two scales.
- All four mediation cells use ten folds. The two plain laws come last, bringing the design to 27 laws. Each new read has coverage and tail gates only. Label counts and coverage by label are descriptive. The [smoke](evidence/repair/smoke.txt) on stream 935202, keys 0–4, returned **50 of 50 readings**. The [runner brief](runner-brief.md) gives timings and projects 8.19 CPU-hours. Stream 935201 was untouched. No existing gate, margin, threshold, seed, label or registered artifact changed.

**[Checks](evidence/repair/checks.txt)**  246 targeted tests passed. All [three surviving mutations](evidence/repair/mutations.txt) now fail their tests. Ruff lint and formatting passed, and mypy passed on 415 files.

**Static tier**  12,324 passed, 1 skipped and 16 failed. Bash could not start for 13 CI scope tests. Two ledger checks lacked `continuous_time_longitudinal/longitudinal-rows.csv.gz`. The longitudinal width check flagged `ratio_contrast` identically on `eee5c462`. That route and its check remain unchanged. The lean checkout skipped the size check and lacked `missingness_tilt_inference/replicates.parquet`, so the tilt scoring check used synthetic rows. No registered verdict is claimed.
