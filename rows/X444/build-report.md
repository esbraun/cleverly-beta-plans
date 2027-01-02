# X444 · Cluster counts through a longitudinal plan

## Review decisions and limits

No open rule question. Rev 2 keeps the existing guard below three effective clusters and calls for no registered rerun. Both decisions remain open to review. The fresh paired check improved coverage from 875/1,000 to 919/1,000. It still fell short of 95%. The estimate's standard error averaged 0.0528 against a spread of 0.0613. The count does not repair a short standard error.

The lean summaries identify all decided cells by size. They cannot reproduce the 213 earlier audit flags individually or recover exact corrected counts. The raw audit and moments are absent. No flagged cell reaches 40 since the entire decided stochastic set stops at 39.

## Revision and departures

- plan.md:18,35,42,55,70 replaces the exception for fully drawn plans. A zero probability can exclude a site even when every visit draws treatment. A strictly positive probability, however small, keeps that arm. The count can jump at zero.
- Only X440 touched the relevant library area since 283c6af01. Its g-formula tilt case stays at 8 clusters and 6 df. No second change to the X440 rule. See evidence/build/anchors.txt.
- The fixed comparison reads node_codes, the same column as followed_through for an assignment. Joint modifications use presence before any code read. The two SimpleNamespace fixtures in tests/unit/test_effective_clusters.py:762,776 lacked regimen declarations and the second used a vector instead of a resolved two-column policy. Both passed on BASE and failed here. I supplied the missing fields and kept all assertions. The reviewed function lists are unchanged.
- The existing summary already names plans and reads effective counts (_summary/_estimates.py:59,728). X413 meets this change at the per-estimate effective count and reference df for thin_data / few_clusters. No new record, caution, label rule, threshold, floor, seed or study law. No X413 integration run.
- No release tag or pull request was created. The release draft is in evidence/build/release.md. The new test module runs in the default every-interpreter tier. No new library module or budget exception.

## Implementation

- src/cleverly/longitudinal/estimator.py:6359 builds cumulative support through the horizon. Treatments must be present before dropout. The observed code must match the assignment or have positive resolved probability. Held visits, shifts and tilts use presence. No new callback.
- At :6389 contributors feed the existing joint test, including all prefixes of each restricted plan. At :6424 the sampled outcome count keeps the prior policy and ratio predicate. The sandwich, curve cap, guard and MSM coefficient reference retain their formulas.
- docs/user-guide/longitudinal.md:431, longitudinal-plans.md:524 and longitudinal-estimators.md:31 distinguish the clinic count from the standard error and solver count. docs/technical-reference/inference.md:2697 and longitudinal-tmle.md:4170 give the joint rule. method-evidence/few-cluster-longitudinal-designs.md:183 and tests/canonical/recorded-before.md:96 date the results.

## Tests and controls

tests/unit/test_longitudinal_mixed_clusters.py. The first 15 cases failed on BASE at their count or mask assertion. All 23 passed on the build.

| Test line | Witness and result |
| --- | --- |
| 88 | LTMLE, SDR, sequential IPW, g-formula and IPSI with factors 2 and 500 give 8/6. Policy fallback fails. |
| 92 | Gap twice gives 8 then 5 sites. Gap then unrestricted gives 8. Assignment only, skipping drawn plans, dropping the first prefix and forgetting cumulative history fail. |
| 106 | Reverse order gives 10/8. Ignoring the fixed visit fails. |
| 112,233 | 8 vs 16 and unrestricted vs restricted give 8/6. Last contributor and whole-tuple fallback fail. |
| 117 | Zero and double weight give 7 and 81/11. Counting sites without weights fails. |
| 123,251 | Two sites lose inference, three keep df 1. Four unequal sites give 64/28 and a diagnostic SE. Both summaries retain name and count on reload. Raw guard fails at the reference check. |
| 130,222 | Dropout gives 8 then 6. An early event still counts at visit one. Current retention fails. |
| 139,239 | A shift beside a fixed visit gives 8/6. Two shifts give 24/22. Reading ratios as eligibility fails. |
| 150,216 | Five folds, three splits, reload and refit retain df 6. |
| 157 | Fixed and tilt, one-hot collapse, unrestricted draws, zero vs tiny, permutation, outcome rescaling, constant outcome and strata refusal pass. Tolerance, scale dependence and attaching unrestricted arms fail. |
| 177 | Independent site sums reproduce the variance. Suppressing masks leaves point, score and SE unchanged. |
| 204 | MSM coefficient retains 24 sites and df 13.63268688. |

## Comparison and second paths

The two compare.py outputs match byte for byte. Each row hashes the point and plug-in SE as hexadecimal floats, curve bytes and sampled count. Thirteen unchanged records also hash effective count, df, interval, status, support label and warnings. They cover fixed levels and contrast, unrestricted binary and three-arm draws, unclustered data, g-formula tilt, two tilts, shifts, MSM, weights and repeats. Six affected records compare the invariant fields only.

second.py exercised nine configurations including two gaps, shift, tilt, both orders, SDR, IPW and g-formula. There were 56 saved results and refits, nine bootstraps and 51 successful two-bound replays. Shown and withheld forest plots rendered. Strata stayed unsupported. G-formula has no truncation curve. IPW and g-formula refuse repeats. One gap sample lacked an arm in a training fold. With support in each fold, extra.py showed 8/6 across all three splits, reload, refit and replay. Known mechanisms and a deterministic rule also passed. These checks cover representative combinations, not a Cartesian product or an independent reconstruction of every bootstrap draw.

## Registered cells

No registered draw, runner brief or replacement verdict. census.py reads the published summaries. cells.csv.gz lists both decisions, J and the applicable bounds for every decided stochastic stem. D means design, F fixed prefixes, S zero-probability policy prefixes. Apply the joint gate before taking minima.

| Potential change | Decided stems |
| --- | ---: |
| D to min(D,F) | 9,884 |
| D to min(D,S,F) | 5,800 |
| D to min(D,S) | 3,105 |
| D unchanged | 4,969 |

All 23,758 have 4–39 clusters. None of 7,608 deferred entries reaches 40. No affected decision establishes a claim at its shipped floor. Withholding counts as a coverage miss and removes a row from shown ratios. Earlier fixed-only protection counts cannot certify combined masks. No historical red is reclassified.

## Commands and boundaries

- Both filtered clones and lean checkouts succeeded. The import locations matched each source tree. The locked development sync ended with wcwidth 0.9.4.
- Run the scripts in evidence/build from the parent of the two checkouts unless indicated. anchors.sh records X440. census.py ends with 7,608 deferred and zero at or above 40. challenge.py 74386922 1000 ran against each tree with about 106 total CPU seconds. No registered keys were drawn by these scripts.
- pytest -q tests/unit/test_longitudinal_mixed_clusters.py gave 15 failed before and 23 passed after adding the controls. mutate.py temporarily swapped one function body per check and restored it in finally. Fourteen assertion failures and one reference refusal. diff of the compare.py outputs was empty. The last second.py check rendered a withheld row at K=2. extra.py ended at rule 8.0.
- tests.prose ran for all six pages. The offline Sphinx build stopped at missing myst_nb. The permitted sync excludes the docs extra. I did not run the installing docs session or the unrestricted worktree diff in docs_impact. I read the area map directly.
- checks.sh lists the scoped Ruff, mypy, static and behavior commands. Ruff passed and 2,376 files were already formatted. Paths exclude the canonical tree. Five static modules that scan broadly are listed in excluded.txt. The search found 465 behavior candidates. selected.txt names 41 and omitted.txt names 424. The four-worker continuous memory cases exceed the process limit.
- mypy reported success on 418 files. Static yielded 9,893 passes and two missing-file failures in test_red_cell_ledger.py (continuous_time_longitudinal/longitudinal-rows.csv.gz). No study files fetched.
- The first batch passed 513 cases before I interrupted the continuous-time memory peak check. The five interrupted and pending memory cases passed on a separate run. Two four-worker cases were excluded. The joint guard skipped without Torch. A jackknife test spawned two joblib workers and helper processes. I briefly ran collection while those processes were resident, exceeding the process limit. The rest ran in two batches.
- BASE passed the two failed fixture tests, 133 deselected. After repair both complete modules passed together, 158 passed with four warnings. No shared assertion or tolerance changed.
- The second batch ended at 908 passed, two fixture failures and one skipped module. The third ended at 560 passed in 1,252.52 seconds (about 21 CPU-minutes for the batch). With repairs, all 1,988 collected and selected behavior cases passed across runs.
