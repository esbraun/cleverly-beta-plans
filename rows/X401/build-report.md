# X401 build report · S2

## Open checks and questions

- Google check pending. See `runner-brief-filter.md`. Run the 3,000-panel T1 filter on both trees. Require identical 105 exposures and diagnostic inputs, BASE 29 of 105 covering and no flagged interval shown on the build. No conditional coverage claim follows from withholding.
- No unresolved decision on the withholding rule. The project chose every coefficient that reads the visit. X417's tolerance remains open and X413 display is pending.

## Changes since planning

- BASE 3433b5da versus ce2f794c. X385 and the interval-reference fix changed `interval_reference` at influence.py:5603. Pooled additions stay counted once and a moved ratio keeps its scale. No intervening edits to the projection decision, endpoint detector or row support. X372 changed hazard and summary handling separately. X396 was already present. See anchors.txt.
- Plan rev 2 incorporates the five review findings and the later X417 update. See tried-alternative.md. A wrong treatment model left 40 intervals shown without a caution, only 31 covering. In the five-visit example 92/400 panels had a hit. Of 180 coefficients in the first 60 such panels, 151 lost intervals and 145 of those intervals covered.
- The numerical limit comes from _model_scope.py:180–253. The helper uses the larger of its minimum relative tolerance and a multiple of machine precision times the scaled condition number. Very small nonzero loadings can be missed. Tests stay away from both proposed cutoffs.

## Departures and implementation

- Applying the status before cluster calculations bypassed centring and lost the diagnostic t reference. With 20 weighted clusters the variance changed from 0.00128953744 to 0.00129248461. The project requires numerical identity. Identify hits before separation, then apply status precedence after cluster or linearized replicate calculations. Keep a private diagnostic df, including on derived combinations. See cluster-before/after.txt and derived-before/after.txt.
- The hit tuple adds two flags for the endpoint and IPSI wording. No arrays. The forest test lives with the new fixtures. The release note is a draft in the row because release notes require a merged PR link. No version change.
- Relative to src/cleverly, longitudinal/sequential.py:5401 shares the exact pooled positive-weight endpoint check with constant_nodes. longitudinal/estimator.py:8464,8482,8615,8705,8762,10694,12788,17310,17362 finds candidates, uses the existing row support once per cause, attaches records and handles replay and survey designs.
- inference/influence.py:2449,2476,2913,4098,4624,6906 holds the formatter, union, diagnostic reference, export and split median. inference/results.py:1066,1117,1460,1612,1960,1998,2707 carries selected hits through contrasts, transforms, draw views and ratios. Level restoration cannot clear them.
- longitudinal/estimator.py:8205 caps the warning. _summary/_estimates.py:752 and longitudinal/_summary.py:1096 show full notes once. plotting/_core.py:1837 adds forest notes. Existing withholding controls bootstrap and band membership.
- Documentation covers both endpoints, selection costs and diagnostics in technical-reference/longitudinal-tmle.md:1819, technical-reference/inference.md:2287, user-guide/longitudinal-estimators.md:110, user-guide/inference.md:115 and architecture-invariants.md:333. Related guide, plot and result pages follow the docs map. Coefficient and frame docstrings at estimator.py:4319,4473.
- Shared test tests/unit/test_positive_weight_nodes.py:288 expected SDR inference in precisely the case T4 changes. BASE passed. Require constant_node_plugin and the exact hit, and require influence_curve when all rows have positive weight. Keep pooled refusal, separation and intercept assertions. The new module falls in the every-interpreter tier without study imports. No new source module, docs map entry, CI budget exception, label, threshold or floor.

## Tests and mutation evidence

Nine BASE reds. The final module has 27 passing cases. Each of the 13 substitutions in mutations.py failed its test and passed on restoration. Other checks below are controls.

| Test in tests/unit/test_msm_event_visits.py | Witness and result |
|---|---|
| T1 two_empty_plans | 47 and 64 at risk. Prior upper limit below .0432. Skipping nodes failed. |
| T2 selective, unchanged | Six engine/link cases, direct difference and unaffected reference. Global veto and raw design column failed. |
| T3 calendar, cause_and_time | Varying early targets, distinct horizons and causes, interior and empty arrays. Calendar-only, last-only, pooled causes and zero-only failed. |
| T4 positive_weight, cluster_units | Deletion, scaling, reversal, restored event and whole-cluster events. Ignoring weights and counting rows as clusters failed. |
| T4 weights_design, cluster_diagnostic | Stratified JKn and weighted small-cluster diagnostics passed. Premature withholding changed the variance and contrast limits. |
| T5 recoding, mass_and_tilt | Independent inverse, swapped columns, subgroup, zero mass, tiny tilt and unresolved support. Discarding small loadings failed. |
| T6 repeated, split_union | Five folds, three repeats, nonmedian hit and distinct equal-status hits. Taking the first split failed. |
| T6 bootstrap, training_only_and_resample | Constant complement and draw-only hits, point draws and failure counts, both band families shrinking to two passed. |
| T7 readers, ratio_and_transform | Save, summaries, forest, covariance, unavailable fields, transformed and ratio results passed. Forgetting a selected contrast hit or replay engine failed. |
| T8 exclusions, other_routes, also_level | Empty followers, rank, nonlinear solve, pooled refusal, terminal, repeated, direct, hazard and simultaneous level witness passed. |

## Paired comparisons

- sweep.py on BASE and build with separate import roots, then compare.py. All 49 fits, 102 estimates matched bitwise on point, variance, plug-in SE, diagnostic limits, pointwise reference quantile, influence curve and fit covariance. All 74 unflagged reports matched including support and statuses. Warning lists matched on 23 unaffected fits. Exactly 28 intervals disappeared. Simultaneous families can change.
- options.py matched 34 output lines with cmp across both trees. Both engines covered weights, clusters, loss to follow-up, repeats, combinations, stratified surveys, causes, all events, percentile and BCa. Fitted replays matched and changed bounds agreed with fresh fits. Saved results, study selection, public truncation and the E-value refusal were checked. Longitudinal retargeting uses bound replay. A separate point-treatment retarget is outside this route. Incremental odds factors must be positive. Exact exclusion used zero projection mass.
- Registered cells moved: none found. probes/studies.py read 253 registrations, 4,260 primary rows and 421,129 property rows. The 30 candidate studies and 21 nearest terminal cells match §5. No new study or rerun. Three separate unregistered smoke fits took 0.468 CPU seconds. The historical 29/105 comes from the reviewed plan.

## Commands and last lines

Run the evidence scripts with the locked dev environment and each worktree's own imports. Paths in this report are repository relative. Command output and selection lists are in evidence/build.

| Command or script | Last result |
|---|---|
| git clone --filter=blob:none --no-checkout for both repositories, lean detached checkout and worktree | library and comparison 3433b5da, plans 258592ac |
| uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project | wcwidth==0.9.4 |
| python -c 'import cleverly; print(cleverly.__file__)' | respective src/cleverly/__init__.py on both trees |
| python probes/studies.py | 253 studies, 4260 and 421129 rows, joint sources in inventory.txt |
| python -m pytest -q tests/unit/test_msm_event_visits.py | 9 failed before implementation, 27 passed after |
| python mutations.py | forget replay failed, restored pass |
| python compare.py base.jsonl tmle.jsonl | 49 fits, counts [23, 102, 74, 28] |
| cmp options-base.txt options-tmle.txt | identical, exit 0 |
| python filter.py smoke | 3 separate fits, 0.468 CPU seconds |
| python docs.py with path-limited docs_impact, python -m tests.prose --path per page | PASS, prose advice reviewed |
| offline_docs.py with remote inventories disabled | Sphinx ExtensionError, myst_nb missing |
| ruff check and ruff format --check with canonical excluded | All checks passed, 3475 files already formatted |
| mypy | Success, no issues found in 418 source files |
| CLEVERLY_TEST_TIER=static python -m pytest -q -n 0 tests/unit | 12426 passed, 1 skipped, 2 failed |
| pytest -q tests/unit/test_constant_level.py -k 'not whole_family and not level_pair_reader' | 189 passed, 2 deselected |
| checks.sh first | 1000 passed, 1 skipped, 1 obsolete expectation described above |
| weight.sh | 1 passed on BASE, 52 passed after the shared test update |
| checks.sh guards | 28 passed, 4 deselected |
| Focused static rerun, four site scans and documentation links and prose | 8776 passed |
| checks.sh second | 1494 passed |

## Limits

- Both static ledger failures require the omitted continuous_time_longitudinal/longitudinal-rows.csv.gz. Lean size check skipped. Joint memory guard skipped without torch. No absent artifact fetched. No full-suite, full docs, or study verdict.
- Search found 517 candidate files. Used the over-150 cutoff. first.txt and second.txt name the nearest files. remaining.txt names 454 files outside full-file runs, including partial plot, guard and simultaneous checks. Excluded registered draws and study-dependent cases. The static tier includes reviewed-function scans.
- A parallel replay test started two workers and tracking processes while mypy ran. This briefly exceeded the process cap. I paused mypy and resumed it after the workers exited.
