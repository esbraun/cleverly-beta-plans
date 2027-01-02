# X413 · Notebook switch

## Open questions and dependencies

No unresolved count or theory decision. **The notebook set is not ready to publish.** The printed examples and execution stamps must wait for the joined library. No stored output was edited. The output guide needs the planned heading `### Cautions` in `docs/user-guide/reading-output.md:259` in place of the old label section. The notebook patch leaves that page to its owner.

All 28 notebooks store output. The times below are seconds from the first busy to the last idle timestamp in each committed notebook, including refits. They are historical elapsed times. The second column gives the first change in `docs/examples/`. The last column gives **every stored output block** by starting line in the new file.
Use `python scripts/execute_notebook.py docs/examples/<stem>.ipynb` for each row after the join. Append `--timeout 7200` for TWINS, which downloads data. The plots notebook runs a coverage study, so its full execution belongs on Google. See [the exact commands](evidence/switch-c/rerun.txt).

| Notebook | First edit | Seconds | Stored output lines |
|---|---:|---:|---|
| collaborative-tmle.ipynb | 22 | 25.7 | 89,154,252,313,397,516,639,715,818,892,986,1256,1337,1405,1475,1554,1647 |
| conditional-effects.ipynb | 532 | 83.5 | 64,106,183,256,329,466,589,718,782,918,992,1098,1231,1306,1470,1552,1613 |
| cross-fitting.ipynb | 545 | 88.9 | 92,134,195,253,324,453,584,704,857,989,1103,1225,1320,1394,1464,1550 |
| discharge-to-readmission.ipynb | 575 | 28.3 | 78,130,228,299,375,462,613,718,808,877,943,1013,1132,1217,1314,1374,1477,1621,1746,1813,1897,2026 |
| dose-response.ipynb | 824 | 18.2 | 86,125,220,293,341,492,593,658,733,798,955 |
| exact-event-times.ipynb | 456 | 503.0 | 82,115,212,285,336,482,579,638,742,859,970,1077 |
| interventions.ipynb | 583 | 242.0 | 100,157,224,294,382,476,657,817,903,981,1076,1223,1308,1379,1474,1691,1801,1859 |
| learner-choice.ipynb | unchanged | 61.1 | 66,111,174,227,266,387,520,612,705,780,902,994,1076,1140,1243 |
| longitudinal-survival.ipynb | 760 | 53.3 | 81,131,252,354,456,614,802,953,1035,1133,1326,1419,1510,1582,1686,1730,1836,1938 |
| model-based-over-time.ipynb | 595 | 21.2 | 103,148,233,313,382,525,613,720,789,920,1064,1140,1294,1364,1494,1592 |
| msm-projections.ipynb | 665 | 19.5 | 80,131,222,278,377,501,573,699,841,990,1141,1281,1357,1449,1552,1669,1742,1823,1966 |
| plots.ipynb | 17 | 24.9 | 40,82,157,236,324,406,500,568,648,688,762,831,932,1009,1112,1189,1252,1313,1396,1474,1555,1631,1710,1793,1855,1989 |
| point-treatment-tmle.ipynb | 319 | 204.2 | 81,134,208,271,345,481,612,747,870,945,1156,1242,1339,1401,1482,1577,1667 |
| population-impact.ipynb | 603 | 31.9 | 92,145,224,293,378,523,619,717,809,886,1019,1120,1330,1396,1469,1532,1604,1679,1750,1835 |
| randomized-pilot.ipynb | 554 | 4.0 | 90,131,202,278,364,478,604,729,849,936,1035,1145,1242,1351 |
| ranking-exposures.ipynb | 522 | 30.0 | 86,127,205,276,329,409,559,675,764,879,942 |
| sampling-weights.ipynb | 605 | 19.1 | 83,133,232,301,389,525,656,768,884,963,1153,1213,1314 |
| schedules-and-intensity.ipynb | 577 | 37.7 | 86,131,219,300,399,478,635,724,797,874,957,1054,1136,1201,1323,1409,1471,1557,1666,1755 |
| separable-effects.ipynb | 679 | 163.9 | 91,134,224,296,349,509,717,829,937,1008,1137,1222,1304,1450 |
| sequential-offers.ipynb | 819 | 175.1 | 124,178,268,408,485,658,884,971,1079,1169,1309,1408,1508,1621,1739 |
| sequential-pricing.ipynb | 686 | 665.4 | 100,144,225,304,380,553,766,861,997,1102,1221,1407,1473,1569 |
| subgroup-effects.ipynb | 486 | 48.9 | 65,107,186,258,323,446,570,703,779,870,957,1073,1137 |
| survey-nonresponse.ipynb | 593 | 82.6 | 90,141,219,275,361,514,636,765,877,995,1220,1299,1398 |
| treatment-rules.ipynb | 424 | 85.6 | 75,126,201,268,350,462,559,672,749,847,902,969,1062,1139,1284,1384,1458,1522,1606 |
| trial-with-external-data.ipynb | 565 | 14.1 | 76,128,224,290,375,476,615,705,832,896,1018,1089 |
| twins-causal-inference.ipynb | 851 | 7676.2 | 93,170,321,396,490,585,701,896,1018,1097,1190,1275,1547,1667,1723,1817,1902,2008,2103,2189,2313,2408 |
| two-decision-rules.ipynb | 521 | 6.8 | 85,135,220,289,351,439,540,611,722,846,910,995 |
| weekly-outcomes.ipynb | 751 | 73.2 | 103,147,243,332,396,553,806,894,970,1055,1202,1325,1423,1508,1584,1687 |
## Revision 2 follow-up

The second review started at 02:29:38 UTC on 2 January 2027. The authorized fetch returned `814cc63517c8be4e660f3e944680db408e4e9262`, identical to the earlier copy. I checked all notebook sources, the examples pages and the contributor guide. Seven notebooks, two callbacks and the guide needed changes in this pass.

- `docs/development/example-notebooks.md:452` separates estimate records from exported codes, exact counts and assumption sentences. It covers both export formats, prefixes and band membership.
- `docs/examples/dose-response.ipynb:824,861` reads the window sizes directly and explains the three export fields in a dropdown. The callback at `tests/unit/tutorial_semantics/dose_response.py:206` separates the windows by their actual effective counts. It still checks the exact records and the band.
- `docs/examples/collaborative-tmle.ipynb:1505` and `population-impact.ipynb:668` name the estimate, round the actual count with its unit and give the consequence and next comparison. `conditional-effects.ipynb:1440` and `subgroup-effects.ipynb:1015,1045` clarify what studies checked.
- `docs/examples/treatment-rules.ipynb:1478,1645` and `two-decision-rules.ipynb:563` no longer print raw records or joined codes. The learned-value explanation stays in plain language. `tests/unit/tutorial_semantics/treatment_rules.py:298` checks the theory gap on each fitted value and both displayed endpoints.
- [Seven fresh callbacks](evidence/switch-c/revision-live.txt) passed with `testfit.py` on the affected stems. The source audit, seven mutations, byte comparison, Ruff checks and formatting passed again. The prose review led to a shorter main path. No output was generated for publication.
- [Focused rerun](evidence/switch-c/revision-checks.txt) of the notebook, freshness, runtime and navigation tests with the earlier selection gave 285 passed, 24 failed, 93 deselected. The same 24 stored-artifact failures remain. The link test with `-k 'examples or example-notebooks'` gave 71 passed and 29 failures, all for the pending heading. The offline Sphinx retry still lacks `myst_nb`. No new failure remains. Full static and mypy results below are from the first pass.
- The new library export is unavailable on BASE. Its field formats were checked against the pinned specification. A live check with the joined library is still needed.

## Scope and departures

- BASE `c3d7e472c513834c5aa78efbe65f2458d642a0d8`, plan `0bd720ef5ab984e9c9c61bcae03dab5e30c2288b`. Final text fetch `814cc63517c8be4e660f3e944680db408e4e9262`, revision 2. The earlier copy matched.
- Since plan anchor `83bee4ba`, X352 changed the population-impact example and callback (`eee5c462f`). X396 and X384 changed and reran that notebook (`b8f9e3b59`, `36fb68935`). The X413 join changed the dose example and callback (`544e9b823`). The source count remains 26 notebooks naming the old labels. No unexplained number moved.
- Also corrected the estimated-mechanism claim and numbered notes in the point-treatment tutorial, and the introduction at `docs/examples/index.md:12`. The contributor guide at `docs/development/example-notebooks.md:161,304,409–448` now asks authors to read the interval for the actual difference. [All edited hunks](evidence/switch-c/locations.txt) name the file and first line.
- Only the notebook scope of steps 4 and 5 applies. No library code, evidence records, shared runtime tests, releases, tiers, docs map or budget changed. No new module needs assignment. The existing callback and refit lists still agree. No study, registered draw, rerun of a study or new runner brief. **Registered cells moved: none.**
- The numerical replay, estimator mutations, reruns across all input options, saved results, retargeting and warning comparisons need the library switch. This patch adds no estimator route. The [option scan](evidence/switch-c/options.txt) maps candidate cells, including weight diagnostics. Live examples exercised clusters, repeats, strata, missing outcomes and weights. Bootstrap code was compiled, not rerun throughout.
- [Source audit](evidence/switch-c/hits.txt) gives one reason per remaining hit. Of 472 lines, 334 are frozen output. No notebook source prints the old label or a caution code. Other matches include an overlap count, tests of a theory gap, historical study records and internal classifiers required by sections 3.5 and 4.10. No old export selector remains in notebook code.

## Tests and controls

`python check.py base` found 91 reads. `python check.py tmle` found zero. [Seven mutations](evidence/switch-c/mutations.txt) each failed the check in an isolated notebook and passed after removal. They inserted `estimate.support.label`, `frame["support"]`, `row["bootstrap_support"]`, `row["support_reason"]`, `row["support_evidence"]`, `row["support_limits"]` and `curve.status`. The check targets tutorial source, not the full public API.

[Raw comparison](evidence/switch-c/comparison.txt) restored only the changed source arrays in memory. All 28 files then equalled BASE byte for byte. The 72 changed code cells retain the model calls and inputs checked by `compare.py`. The library source matches BASE. This proves stored labels, statuses, warnings, outputs and untouched cells are identical. It does not prove that future regenerated numbers match.

[Live readings](evidence/switch-c/live.txt) hold 22 passing offline callbacks at documented size, without refit cells or the freshness comparison. The first BASE inspection finished the offline cells but stopped collecting annotations early on 16 multi-estimate objects. The [log](evidence/switch-c/witness.txt) preserves those errors. The live checks read individual estimates instead. Two initial expectations were corrected after inspecting BASE. Five teams equal the floor, and weighting alone carries `same_rows`.

The following files are under `tests/unit/tutorial_semantics/`. Classifier checks remain internal. Checks on printed labels now read actual intervals, cautions, study scope or the measured quantity. No tolerance changed.

| Callback and first edit | Check | Result |
|---|---|---|
| `collaborative_tmle.py:163` | 46 and 36 effective rows, poor overlap, clean comparison | fast callback passed |
| `conditional_effects.py:151` | Fitted limits, held-out estimates and learned contrast | fast callback passed |
| `cross_fitting.py:448` | Cross-fitted bootstrap caution belongs on its own interval | fast callback passed |
| `discharge_to_readmission.py:126` | Five-team boundary, three-team caution, both refusal cases | fast callback passed |
| `dose_response.py:203` | Two windows at 30%, 34.2 and 27.8 rows, ten controls and band union | fast callback passed |
| `exact_event_times.py:107` | Usual limits agree with the fit, bootstrap has its own caution | fast callback passed |
| `interventions.py:422` | Each policy interval matches its fit, density classifier preserved | fast callback passed |
| `longitudinal_survival.py:147` | Internal direct and derived records retained | fast callback passed |
| `model_based_over_time.py:155` | Study conditions and internal classifier retained | fast callback passed |
| `msm_projections.py:171` | 38 effective rows for trend, high and medium arm flags | fast callback passed |
| `plots.py:55` | Weighting reuses training rows, six time-loss intervals | fast callback passed |
| `population_impact.py:199` | About 12 effective rows with every visit held at yes | fast callback passed |
| `ranking_exposures.py:96` | Five-fold adjustment and study records retained | comments only |
| `sampling_weights.py:190` | Weighted and unweighted coverage and ordered endpoints | fast callback passed |
| `schedules_and_intensity.py:151` | 93 effective rows, joint band and binding limits | fast callback passed |
| `separable_effects.py:92` | Four refits, 18 risks, 12 changes and two figures | fast callback passed |
| `sequential_pricing.py:415` | Two renewal and revenue rows, simultaneous band and ladder | fast callback passed |
| `subgroup_effects.py:116` | Group, age, direct, stratum and ratio coefficient intervals | fast callback passed |
| `treatment_rules.py:145` | Learned values, groups and optimal rule | fast callback passed |
| `trial_with_external_data.py:91` | Working-model gap distinguished from unbounded pilot | fast callback passed |
| `twins_causal_inference.py:407` | Four dose intervals and pooling criteria, new table shape | old stored column blocks check |
| `two_decision_rules.py:52` | Learned pair value and its theory gap | fast callback passed |
| `weekly_outcomes.py:147` | Joint band and first-week scope, historical sweep retained | fast callback passed |
## Commands and last lines

Commands use the selected worktree's own source and test paths. Both imports resolved to that tree's `src/cleverly/__init__.py`. [Checks](evidence/switch-c/checks.txt) lists every failing test ID. Scripts are in [evidence/switch-c](evidence/switch-c/).

- `git clone --filter=blob:none --no-checkout` for both repositories, lean checkout and detached comparison worktree succeeded. `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` ended with `+ wcwidth==0.9.4`.
- `ruff check src scripts tests/unit docs/examples` passed. `ruff format --check docs/examples docs/development/example-notebooks.md tests/unit/tutorial_semantics` reported 67 files already formatted. `mypy` reported no issues in 421 source files. `git diff --check` was clean.
- `python -m tests.prose --path <page>` ran on each changed page. Remaining advice includes existing long sentences, an unchanged pricing paragraph and unlinked claims outside the edits.
- `CLEVERLY_TEST_TIER=static python -m pytest -q -p no:cacheprovider tests/unit --tb=line` ended with 30 failed, 12,424 passed, 1 skipped. The 28 links lacked only the forthcoming guide anchor. Two ledger tests need the omitted `continuous_time_longitudinal/longitudinal-rows.csv.gz`.
- After the index edit, the navigation tests and its relative-link test gave 8 passed and 1 failed. BASE passed that link. [Final link scan](evidence/switch-c/links.txt) found only the same missing guide heading at 29 sources. No stand-in heading was added.
- `python -m pytest -q -p no:cacheprovider tests/unit/test_{execute_notebook,notebook_freshness,documentation_runtime}.py -k 'not nonsemantic_example and not tutorial_semantics_at_documented_size' --tb=line` ended with 24 failed, 277 passed, 93 deselected. The 23 changed-code stamps and TWINS stored dose table await regeneration. Runtime-only repeat gave 24 failed, 230 passed. Narration, reader gates, refit registry and version checks passed.
- BASE rerun of the original 54 failed IDs gave 52 passed and the same two absent-file failures. The new failures are the explicitly deferred stamps, TWINS output and guide heading. No check was disabled in the library.
- `python -m pytest -q tests/unit/test_documentation_runtime.py -m slow -k randomized-pilot` gave 1 failed, 346 deselected. Both callbacks passed. Only the text around numbers in `att-atc` and `comparison` differed. BASE gave 1 passed. The remaining full refits, TWINS download and plots study were outside the local allowance. No notebook-specific memory guard was found.
- `python docs.py <build-dir>` invoked Sphinx with warnings as errors, keep-going and no network inventories. It stopped at `No module named 'myst_nb'` before rendering. No findings about new library names can be drawn from that run.
- Only the two authorized GitHub repositories and Python package index distribution hosts were used. No push.
