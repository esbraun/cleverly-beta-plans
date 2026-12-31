# X385 build

## Open question blocking replay

How should the default simultaneous band gate handle a missing declared member? Run `python plans/rows/X385/evidence/build/band.py` on BASE with base/src and base first on PYTHONPATH. For survival_crossfit draw 1082, seed 2143463966, 41 scored units at visit 2 level 0 have zero events. The original reader returns two rows. With the rule it raises AssertionError because eight of ten members remain. The missing members are

- `ate_regimen[treat then continue if l2 positive vs never @ t=2]`
- `risk_regimen[treat then continue if l2 positive @ t=2]`

Replay stopped. No remedy selected. See `evidence/build/B.out` and `evidence/build/band.out`.

## Replay and handoff

BASE is `edd7cb45c590c772503660c31868caca9dd77a6e`. I reused the completed handoff without rerunning it. `evidence/build/handoff.out` ends in PASS. There were 364 eligible entries, exactly the 187 frozen shared keys (51 rule means, 44 rule contrasts, 48 stochastic means, 44 stochastic contrasts), and 177 static or continuous entries. There were 358 unverified 40s and six measured entries backed by 912 passing cells. All 628 final floors matched, including 180 model links. X353 had already applied the final maxima.

I amended only the four requested points in sections 5 and 8. `amendment-floors.md` pairs old and new wording. The 14 queued combinations still cost an estimated 342.25 CPU-hours with an 800 CPU-hour cap. The nine mean designs also replace 44 static entries. Four X353 static measurements stand and the other 173 static or continuous 40s enter the maxima until replaced. No table has been changed in the library.

`python plans/rows/X385/replay/inventory.py` found 251 registered studies, three new registrations, no missing reader file and four shifted reader references. The frozen inventory counted 508 closed and 416 waiting class A gates, 880 closed and 843 waiting class B gates. Its projection was 123,752 paired fits at 3.44–37.81 CPU-hours, or 144,012 including reports at 4–44 hours. These figures exclude new declarations and full fits. `python plans/rows/X385/replay/additions.py` reads declarations only. Its CSV supplements the frozen list with 84 rows for learned-regimen fold covariance and 89 for the thin-node supplement, including reporting and paired rows. Five-fold CV-TMLE uses static targets. The two-fold sizing folder has no independent registration.

The two smoke commands below use the unmodified BASE with its source and root first on PYTHONPATH. Each checkpoint records commit, reader digests, versions, seeds, draw indices and CPU seconds. Reusing its path resumes that study and draw block. The original log names the worktree used at BASE. The status injection is external.

```sh
python plans/rows/X385/replay/replay.py longitudinal-repeated-sdr tmp/A.json --start 0 --end 2400 --pairs 2
python plans/rows/X385/replay/replay.py default-simultaneous-bands tmp/B.json --start 0 --end 2400 --pairs 2
```

The repeated SDR pairs at 8 and 94 matched in 1.25 CPU-seconds. The band smoke used 3.86 CPU-seconds. The band pair stopped with `STOP required reader failed`. I did not run further replay, a full gate, a pilot, a floor run or a registered study. The driver covers the smoke routes only. The other screens, worst-case decisions, full-fit pricing, reporting rows and final replay verification remain unresolved. The only direct interval readers changed are `_fit_drawn` in `tests/studies/sdr_repeated_properties.py` and `result_rows` in `tests/studies/canonical_longitudinal_sdr.py`. Both use the existing `reported_inference` for unavailable intervals. The band reader and gate definitions are unchanged.

## Implementation and BASE locations

Paths below are under `src/cleverly` unless otherwise specified. The line numbers locate the code on BASE before this change.

| Plan location | BASE and edits |
| --- | --- |
| X345 line 12, longitudinal/sequential.py | `RegimenFit` 1247 gained private masks and level details. `constant_last_outcome` 5270 now shares `scored_rows` with `constant_levels`. Existing `constant_nodes` 5292, `constant_target` 5530 and separation records stay separate. |
| longitudinal/baselines.py 255, 666 | `stacked_gcomp_curve` and `fit_gcomp_cell` 138 carry the final nonzero weighted multiplier mask, with the existing clever covariate as fallback. |
| interventions/policy.py 5721 | `component_codes` 5758, `policy_moves_dose` 2914, `joint_policy_moves` 5306. Added `_identity_maps` and `_identity_joint`. Each positive branch tests all categorical inputs and checks its dose component with the existing dose helper. |
| longitudinal/estimator.py 6381, 6700, 7116, 15754 | `_estimates` 6341 and `_policy_estimates` 6764 already use `_parameter_status` 7204. Added `_observed_course`, `_level_details`, `_with_levels`. `_fit_draw` 11210 and `_refit_bound` 15842 compute hits before `_project_fits` 5081. Its existing pooled blocks include unchanged members. The replay calls the same builders at 15993 and 16016. |
| 7471, 7558–60, 7607–27 and X345 7584–86, 7642–43 | `_msm_estimates` 7577, whole-node check 7667 and stamp 7725. Added `_row_support` beside `_model_scope.cells_read` 110. The original cell reads still decide existing checks. Positive observation and projection mass determine live rows. Scaled pivoted QR determines blocks. Link slopes and weights determine loadings. Unresolved terms get a diagnostic. |
| 7325 and 8150 | `_warn_parameter_statuses` 7415, `constant_node_parameters` 7554, `_Reported` 5864, `_fit_preflighted` 9291, `_replicate_refit` 8260, `_jackknife` 8386. Only full samples apply the new check. |
| estimators/tmle.py 6265–79, 6354, 11840, 12755 | `TMLE._jackknife` 6337 and `_replicate_refit` 6426 copy settings near 6382 and 6472. `_estimates_for` 12078 calls `_arms_read_by_code` 13191 near 12264. Added `_warn_level_hits`. In estimators/iptw.py, `AdaptiveIPTW._targets` 2003 uses the same helper near 2017. BASE already subsets strata. |
| _inference_status.py 445–66, 659, 789–805 | `_model_floor` 446, point table 679, longitudinal table 810, unmeasured set 835, lookup 994. Only status texts near 2030 and 2250 and `BOUNDARY_NODE_OUT_OF_REACH` near 2524 changed in this file. `inference/node_variance.py` has a module docstring change only. The existing reach cap and uncapped binomial term are unchanged. |
| tests/unit/test_few_cluster_longitudinal_committed_record.py 243–55, 272–310 | 247–64 and 300–26 already check the merged record and final inheritance. The staged changes are described below. |

Two implementation details differ from a literal reading of the plan. Computing hits once before projection lets both existing estimate builders and the bound replay share them. The joint identity test uses the component-level dose predicate because checking a categorical map requires evaluating unobserved inputs as well. Neither variance policy changed.

I added a covariance safeguard after a reproducible one-bit difference in the retained JK1 standard error of `ey_regimen[never]`. Removing two withheld columns changed the matrix product's rounding. The longitudinal refit calculation now retains the old columns for that product and applies the linearized fallback to each newly withheld replicate estimate. The test compares the retained standard error and both endpoints exactly with the check disabled. The recorded refit failures and the whole-node check still apply.

## Numerical comparison

`evidence/build/compare.py` and `extra.py` captured 646 named results on each tree, including controls, repeated fits and fits with the check disabled. All 646 point estimates matched as packed binary64 values. For **all 445 retained intervals**, both endpoints, the plug-in standard error, inference status, support label and support row matched. No support label or row changed in this sample. The numerical checks cover these witnesses only.

| Route | Retained | Newly withheld |
| --- | ---: | ---: |
| LTMLE, SDR, IPSI | 12 | 6 |
| Working models including separate projections and smooth slope | 260 | 45 |
| Point TMLE and AdaptiveIPTW with strata | 18 | 18 |
| Policies and tilts in both engines | 8 | 11 |
| Replicate weights and cluster refits | 16 | 12 |
| Bootstrap and saved fits including strata, weights, clusters and missing outcomes | 15 | 30 |
| Competing risks, early empty visit and survival recursions | 21 | 9 |
| Additional hazards, joint treatment and removed causes | 2 | 8 |
| Isotonic projection and band | 5 | 4 |
| Repeated outcome and natural visits | 1 | 3 |
| Stacked regression, Riesz and policy-weighted variance | 3 | 6 |
| Learned rule and raw or calibrated repeated point fits | 3 | 6 |
| Separable, static survival, whole-node, separation and missing-outcome controls | 81 | 0 |

**158 intervals were newly withheld.** Of 43 already unavailable intervals, 41 retained their status. Two changed only their inference label to `constant_node_plugin`. The first-cause term f of the competing hazard lines case had `few_deciding_units_plugin`. The fold-average regimen had `separated_score_plugin` and retains its separation record. Twenty-six newly withheld estimates changed diagnostic spread, eight on replicate designs and eighteen on point fits where the withholding status changes the variance correction. The exact names and values are in `compare.out`, `tmle-options.out`, `routes.out` and the paired JSON files under `evidence/build`.

## Section 4 tests and mutations

`tests/unit/test_constant_level.py` contains the new witnesses. `evidence/build/mutate.py` replaces one loaded function at a time, requires an assertion failure, restores the original and checks its identity. All 94 recorded mutations failed as required. The individual cases are in `mutations.out`. The floor checks run separately on copies.

| Test | Witness and detected mutation |
| --- | --- |
| T1 | Zero and positive costs, both binary limits, mean and contrast. Reading only the whole node or limiting the test to binary outcomes failed. |
| T2 | Followers, nonzero score, observation and positive weight, singleton levels, two values and floating-point tolerance. Omitting each mask, excluding singletons, exact comparison and scaling on all rows failed. |
| T3 | LTMLE, SDR, IPSI, Riesz, policy-weighted variance, stacked regression, survival baselines, joint treatments and joint learner, pooled and later hazards, removed cause, separable and static controls. Skipping routes, using the stacked clever covariate, combining the separable arms and forcing level hits on static survival fits failed. The joint learner uses the repository's prediction stub. |
| T4 | Earlier and natural visits, repeated horizons, single treatment and cause swaps. Last or changed visit only, wrong horizon and all causes failed. |
| T5 | Contrast, ratio, restricted mean, incidence total, saved results, bands and isotonic blocks. Resetting the inherited status or dropping the pooled block failed. |
| T6 | Full sample, repeats, five folds, bootstrap, bound replay, linearized and refitted replicate weights, cluster jackknife. Applying the check inside either refitter in either engine and shrinking the covariance product failed. |
| T7 | Equal or unequal tilts, natural and moving policies, mixed doses, absent inputs, missing outcomes and a stochastic density equal to the fitted law. Using declaration alone, scored movements alone or skipping the dose failed. |
| T8 | Real fold separation and a constant level coexist. Conflating the level with a constant node failed. |
| T9a | Indicator and slope coding, independent regimen, varying twin. Omitting the level check, sharing support or flagging all coefficients failed. |
| T9b | Units, masses, dead rows, regimen and visit splits, nonlinear links, centred and transformed lines. Pooling, exact partition, including zero mass or weight and omitting scaling failed. Each of six codings gave 21 withheld and 19 shown differences. Both twins used 24 transformations. |
| T9c | Two causes, both recursions, saturated and partial hazard models, seven smooth controls. Pooling, sharing across visits, changing the risk set, skipping hazards and singleton blocks failed. |
| T9d | Weighted pivot inputs, scaled bridges on either side of tolerance, failed solve and bad slopes. Weighting the partition, fixing tolerance, forcing all support, ignoring failure and requiring one-direction curvature failed. |
| T9e | Identity, log and logit slopes, endpoint-only loadings and a smooth slope. Least squares for every link and unrestricted blocks failed. |
| T9f | Dry-run table checks rejected missing, extra, static or measured changes, a raw maximum, last-write wins, identity-only inheritance, retained defaults, incomplete acceptance, dropped static maxima and two omitted pilot inputs. This checks arithmetic only. |
| T10 | Static, rule, learned, stochastic, policy and tilt estimates, raw and calibrated propensity, strata, retargeting, AdaptiveIPTW in both forms and missing outcomes. Reverting to whole arms failed in each form and on the learned rule. |
| T11 | Static and whole-node supplements and an earlier empty visit. Giving the level check precedence or excusing the later visit failed. |

## Staged floors

Run `python plans/rows/X385/evidence/build/floors.py` from the workspace root with the library on PYTHONPATH. It writes `floors.patch` beside the script and `release-note.md` in the row. It has no apply option. The proposed lookup uses the X353 reason “floor not verified for this version”. Isolated evaluation checked every final longitudinal entry, 458 unverified marks including 98 model links across all designs, and the nine point marks. Of 281 frozen entries, 62 rise, two G07 rule entries and 60 direct working-model entries. The 34 other frozen model entries already inherit 40. The arithmetic checks ran all 448 single-entry shocks in both orders.

| One-visit family | Regime mean | Regime contrast | Learned contrast with static | Learned mean |
| --- | --- | --- | --- | --- |
| In sample | 30 → 40 | 15 → 40 | unchanged | unchanged |
| Stacked | 30 → 40 | 9 → 40 | 39 → 40 | unchanged |
| Fold evaluated | 20 → 40 | 8 → 40 | 30 → 40 | 39 → 40 |

These are precautionary labels. A complete eligible run can replace them. A measured 40 carries no unverified mark. The staged patch includes the raw and effective floor code, record and snapshot checks, synthetic floor fixture and the three few-cluster evidence pages. The release note is a draft because the repository has versioned release pages. The live change to `tests/studies/few_cluster_longitudinal_looks.py` is confined to `main`. Repeated `--only DESIGN` restricts the specification, timing and gates for property and resolution. Tests intercept both runners before any draw.

## Other files and shared tests

Under `tests/unit` I changed the following existing tests.

- `test_constant_arm_any_outcome.py` now expects the exact mixed-regimen withholding in T14a. `test_plotting_result_matrix.py` covers a withheld level beside retained values.
- `test_sequential_baselines.py` reads the curve from the new return pair. `test_longitudinal_mixed_node_sites.py` includes the new categorical reader in the two reviewed lists.
- `test_estimand_floor_snapshot.py`, `test_estimand_floors.py`, `test_hazard_limit_targets.py`, `test_learned_regimen_fold_covariance.py`, `test_learned_rule_fold_covariance.py`, `test_outcome_floor_witnesses.py` and `test_working_model_constant_cells.py` have witnesses where the new rule withholds an interval or takes precedence. They keep the earlier checks with the level rule disabled and check the new behavior on the original inputs. The documentation runtime witness now prints the estimate and status for the affected example.

The new test file is `tests/unit/test_constant_level.py`. The documentation changes are `docs/architecture-invariants.md`, `docs/roadmap.md`, and the following Markdown pages.

- Under `docs/technical-reference` I changed `adaptive-iptw`, `inference`, `longitudinal-tmle`, `msm-projections`, `point-treatment-tmle`, `scope-and-refusals` and `sequential-baselines`.
- Under `docs/user-guide` I changed `estimands`, `inference`, `learned-rules`, `longitudinal-estimators`, `longitudinal-plans`, `longitudinal`, `policies` and `survival-fitting`.

The row contains the amended plan, side-by-side amendment, draft release note, report, replay files and `evidence/build` scripts, manifests, patch and small outputs. `locations.py` generates the function map in `locations.out`. I made no commits or pushes. The plans branch advanced during the run to `1efaeaa7`, including the amendment and some replay artifacts. I did not treat that as clearance. The library remains on `codex/x385` at BASE.

## Commands and results

Use the workspace interpreter `env/Scripts/python.exe` as `python`, set `PYTHONDONTWRITEBYTECODE=1` and put the selected tree's absolute `src` and root first on PYTHONPATH. The library checks verified `cleverly.__file__`. The environment was Python 3.13.7, NumPy 2.5.5, SciPy 1.18.1 and pandas 3.1.2. I limited OpenBLAS and OpenMP to one thread. In the table, `E` denotes the absolute `plans/rows/X385/evidence/build` directory. Run checks from the selected tree. The `check.py` tag chooses a fresh temporary directory under `tmp`, with the static tier for tags starting with `static`. The parallel commands used `-n 2 --dist loadgroup`.

| Command | Last result |
| --- | --- |
| `python E/find_tests.py` | 887 candidate files, 132 nearest in the final manifest, including 17 memory files. The first pass used 131 and the static tier covered the additional reviewed-site file. |
| `python E/check.py static1 tests/unit -n 2 --dist loadgroup` | 17 failed, 12,235 passed, 1 skipped |
| `python E/check.py near1 E/near.list -n 2 --dist loadgroup` | 301 failed, 8,738 passed, 3 skipped, 1 xfailed, 13 errors |
| BASE `python E/check.py baseline1 E/failed.list -n 2 --dist loadgroup` | 280 failed, 37 passed, 13 errors |
| `python E/check.py repair1 E/repair.list -n 2 --dist loadgroup` | 4 failed, 751 passed |
| `python E/check.py repair2 tests/unit/test_estimand_floor_snapshot.py tests/unit/test_learned_regimen_fold_covariance.py -n 2 --dist loadgroup` | 95 passed |
| `python E/check.py repair3 tests/unit/test_constant_level.py tests/unit/test_replicate_weights_longitudinal.py tests/unit/test_cluster_jackknife.py -n 2 --dist loadgroup` | 219 passed |
| `python E/check.py new19 tests/unit/test_constant_level.py` | 142 passed |
| `python E/check.py second2 E/second.list -n 2 --dist loadgroup` | 608 passed, 1 optional PyTorch test skipped |
| `python E/mutate.py` | `unexpected []` |
| `python E/compare.py` and `python E/extra.py` on BASE then the change | 567 and 79 results, both ending in `numerical differences []` |
| `python E/repeat.py` on each tree | 12 reproductions per tree of the pre-repair rounding difference. The script now injects the reduced covariance calculation for reproduction. |
| `python E/results.py` from the workspace root | 445 shown, 158 lost, 2 label changes, 41 already withheld, 26 diagnostic changes, 0 support changes |
| `python -m ruff check .` and `python -m ruff format --check .` | All checks passed. 4,082 files already formatted |
| `python -m mypy --cache-dir ../tmp/mypy` | Success, no issues in 414 source files |
| `git diff --check -- src docs tests/unit tests/studies` | Clean |
| `python E/doccheck.py` | Impact exit 0. All 17 prose checks returned 0 with style advisories |
| `python E/docs_offline.py` | Sphinx could not import `myst_nb` |
| `python E/floors.py` from the workspace root | PASS. Patch remains unapplied |

A second symbol search added 12 files or individual cases in `second.list`. I compared the 330 distinct existing failures and errors with BASE because the search exceeded 150 files. The 37 passing on BASE are in `changed.list`. The repairs included reusing working-model coordinates to avoid extra peak memory and handling warnings on paired fits. Four cases needed the second repair. All 37 were covered by passing repair runs. I did not rerun the whole list.

## What remains unverified

- Of 293 cases also failing on BASE, 279 depend on absent study files. The interval audit accounts for 268. Five need the SDR repeated pairing tables. Two red-cell checks need `continuous_time_longitudinal/longitudinal-rows.csv.gz`. The others need the few-cluster floor record, the G14 width census, longitudinal incremental reference rows and LTMLE bootstrap rows. `absent.out` lists the missing paths reported by the exceptions. `base-failed.list` gives the test IDs.
- The other 14 are the 13 Bash startup failures in `test_ci_scope_sites.py` and the pre-existing golden difference of about 1.6e-9 in `test_hazard_walk_blocks.py`. I left `test_method_evidence.py` and the wider suite to CI. No data were fetched.
- Sphinx HTML remains unchecked without `myst_nb`. The prose and impact checks ran offline with Git reads limited to the requested paths.
- The design and saved-result checks exercise strata, clusters, positive and zero weights, missingness, full and fast bootstrap configurations, retargeting and bound replay on applicable routes. They do not exhaust every combination for every builder. I did not run a real neural-network training job, an independent review, the complete historical floor attack or a live pilot. The floor mutations use arithmetic inputs, so the pilot checks do not establish that a study runner reads both streams. The unapplied patch still needs in-tree checks after clearance.
- The replay stop leaves the gate verdicts, further affected readers and study-wide bitwise equality unresolved. Merge remains blocked.
