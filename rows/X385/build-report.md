# X385 build

## Sampled gates

The [fixed reading](evidence-review/sampled-gates/README.md) answers the earlier question about unidentified losses. Use each clause's own adverse set and the study reader. Extend eligible open screens in increasing price order, inside the original cap. See the [gate report](replay/gates-report.md) for the checks, remaining questions and runner commands. Merge remains blocked.

## Answers and handoff

The reviewer cleared the floors and answered the band question. I applied the remaining changes to step 4, T9f, the roadmap and release instruction, the follow-limit provision and the static count. Section 5 and `replay-gates.md` now give all four band conditions. `amendment-floors.md` shows old and new text. The library remains on `codex/x385` at `edd7cb45c590c772503660c31868caca9dd77a6e`. No merge with main or X382, commit, push or download was made.

The earlier handoff stands. `evidence/build/handoff.out` ends in PASS. It found 364 eligible entries, exactly the 187 frozen shared keys (51 rule means, 44 rule contrasts, 48 stochastic means, 44 stochastic contrasts), and 177 static or continuous entries. It checked 358 unverified 40s, six measured entries backed by 912 passing cells and all 628 final floors including 180 model links. The 14 queued combinations still cost an estimated 342.25 CPU-hours with an 800 CPU-hour cap. The nine mean designs also replace 44 static entries. Four X353 static measurements stand and the other 173 unmeasured static or continuous 40s enter the maxima until replaced.

## Replay state and limits

The original inventory found 251 registered studies, three new registrations, four shifted reader references and no missing reader file. The frozen gate list had 508 closed and 416 waiting class A gates, 880 closed and 843 waiting class B gates. `replay/additions.csv` adds 84 rows for learned-regimen fold covariance and 89 for the thin-node supplement. Five-fold CV-TMLE uses static targets. The two_fold sizing rounds have no independent registration.

The original two-pair smoke matched repeated SDR draws 8 and 94 and stopped on a missing band member. That stop is resolved. The only changed direct interval readers in the library tree are `_fit_drawn` in `tests/studies/sdr_repeated_properties.py` and `result_rows` in `tests/studies/canonical_longitudinal_sdr.py`. Both use `reported_inference`. The replay uses a separate external band adapter. No registered gate or reader threshold changed.

On `survival_crossfit` draw 1082, seed 2143463966, 41 scored units at visit two level zero had no event. The dynamic risk and its contrast with never were absent from the band with exactly the required status. The rule-on row records a miss at the whole-family critical value 2.5840. All eight remaining members were covered at 2.5586. The pointwise control stayed a hit at 1.8999887368317252. A synthetic one-member remainder produced an unbuilt-band miss. Wrong members, an unexplained absent band, three kinds of control change and a split verdict all stopped as required. A two-miss example with 2,262 complete hits in 2,398 complete draws passed both readings.

The screen uses only BASE and the plans checkout. `replay/inject.py` applies the bundled status and reader changes in memory in the on process. Separate interpreters preserve the off side. `streams.py`, `modules.txt`, `masks.py`, `bands.py` and `worker.py` use registered keys, seeds and fit functions. `manifest.py` checked the identities and counts for all 56 studies, including the 43 waiting for masks, shared primary fits and multiple property loops. Derived slopes use their ladder inputs. `replay.py`, `requirements.txt`, `shards.csv` and `runner-brief.md` give the commands, checkpoints, hashes, CPU ledger and stopping rules. There are 114 shards, 153,600 sampled keys and 68,800 data masks. The projected screen and pair total is 84.777 CPU-hours against a cap of 160. This replaces the earlier 4–44 hour inventory estimate. The thin-node reserve includes both sides of every flagged key. Longitudinal incremental smoke fits took 6.7–20.9 CPU-seconds each.

The [withheld-draw ruling](evidence-review/withheld-draws/README.md) requires a fresh replay with the repaired injection. Follow the [runner brief](replay/runner-brief.md) through the second reduction. The [current report](replay/withheld-report.md) supersedes the prior replay handoff. Every study with a withheld draw needs a reader repair in the same library pull request. No full gate fit is authorized.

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
| _inference_status.py 445–66, 659, 789–805 | `_model_floor` 446, point table 679, longitudinal table 810, unmeasured set 835, lookup 994. The floor edits below join the status texts near 2030 and 2250 and `BOUNDARY_NODE_OUT_OF_REACH` near 2524. `inference/node_variance.py` has a module docstring change only. The existing reach cap and uncapped binomial term are unchanged. |
| tests/unit/test_few_cluster_longitudinal_committed_record.py 243–55, 272–310 | 247–64 and 300–26 already check the merged record and final inheritance. The new tests are described below. |

Two implementation details differ from a literal reading of the plan. Computing hits once before projection lets both existing estimate builders and the bound replay share them. The joint identity test uses the component-level dose predicate because checking a categorical map requires evaluating unobserved inputs as well. Neither variance policy changed.

I added a covariance safeguard after a reproducible one-bit difference in the retained JK1 standard error of `ey_regimen[never]`. Removing two withheld columns changed the matrix product's rounding. The longitudinal refit calculation now retains the old columns for that product and applies the linearized fallback to each newly withheld replicate estimate. The test compares the retained standard error and both endpoints exactly with the check disabled. The recorded refit failures and the whole-node check still apply.

## Numerical comparison before and after the floors

The original comparison preceded the floor change. The additional 39-cluster comparison in `labels.py` tested the affected point rules, G07 and competing-risk projections. All 34 estimates, plug-in standard errors and intervals matched BASE bit for bit. There were 28 changes to floor, inference label and reason. Two point rules moved from `sparse_arm_plugin` and 24 log-link coefficients and the two G07 parameters moved from `influence_curve` to `unmeasured_estimand_plugin`. Only the G07 rule mean and its contrast moved from supported to experimental. The other six readings stayed unchanged. See `labels.out` and `labels-{base,tmle}.json`.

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
| T9f | Both dry-run and installed lookup checks rejected missing, extra, static or measured changes, a raw maximum, last-write wins, identity-only inheritance, retained defaults, incomplete acceptance, dropped static maxima and two omitted pilot inputs. The paired estimate and synthetic licensing checks are below. |
| T10 | Static, rule, learned, stochastic, policy and tilt estimates, raw and calibrated propensity, strata, retargeting, AdaptiveIPTW in both forms and missing outcomes. Reverting to whole arms failed in each form and on the learned rule. |
| T11 | Static and whole-node supplements and an earlier empty visit. Giving the level check precedence or excusing the later visit failed. |

## Applied floors and shared test changes

I regenerated `evidence/build/floors.patch` and `release-note.md` with `floors.py` on the earlier worktree before application. Its "unapplied" message describes generation only. The library now contains the patch with formatting, test repairs and documentation refinements. The script expects the earlier unpatched tables. It is not a command to run on top of the finished tree.

The tables in `src/cleverly/_longitudinal_floors.py` remove the two G07 rule kinds from `MEASURED_KINDS` and add 60 direct model defaults. In `src/cleverly/_inference_status.py`, `_direct_floors`, `_model_floor` and `estimand_interval_floor` combine direct raises by maximum, apply the unmeasured lists, inherit the final mean and contrast maximum for identity and carry the one-node never-mean minimum to every link. The unverified point entries are separate from the historical measured maxima. No new default is recorded as a measured raise. A 40 retained because a follow minimum would exceed the shipped limit stays unmeasured. No follow limit changed.

All 281 frozen entries read 40 with the reason **floor not verified for this version**. Two rule entries and 60 working-model entries rose. Of the 94 frozen model entries, 34 already inherited 40. Across the entire table 458 keys carry the mark, 360 means and contrasts and 98 working-model entries. The nine separate one-visit changes are below. All other point entries retain the earlier lookup, including the static known regime. Only a complete eligible new run can replace a default. A measured 40 remains distinguishable.

| One-visit family | Regime mean | Regime contrast | Learned contrast with static | Learned mean |
| --- | --- | --- | --- | --- |
| In sample | 30 → 40 | 15 → 40 | unchanged | unchanged |
| Stacked | 30 → 40 | 9 → 40 | 39 → 40 | unchanged |
| Fold evaluated | 20 → 40 | 8 → 40 | 30 → 40 | 39 → 40 |

The release note is a draft in the row because the library has versioned release pages. I updated `docs/roadmap.md`, `docs/technical-reference/inference.md` and the three `docs/technical-reference/method-evidence/few-cluster-*.md` pages for point estimands, longitudinal designs and longitudinal MSM. The existing change to `tests/studies/few_cluster_longitudinal_looks.py` stays confined to `main`. Repeated `--only DESIGN` restricts the specification, timing and gates for property and resolution. Tests intercept both runners before any draw.

- `test_few_cluster_point_estimands_record.py` still compares the measured maxima with the historical records and separately checks exactly the nine defaults. Historical red cells retain their lower measured cutoffs. The X313 screen checks its full historical cell set and requires the current selection to be a subset.
- `test_estimand_floor_snapshot.py` captures the installed lookup before its historical fixture, checks all nine old and new values and verifies the reason. The old JSON snapshot stays intact.
- `test_estimand_floors.py` removes a mark only for a fixture supplying a measured replacement. The competing-risk log-link witness checks both the historical 30 and today's unmeasured 40 on both families.
- `test_few_cluster_longitudinal_committed_record.py` checks the marked keys against the shipped lookup, both duplicate orders, complete restoration, partial routes, higher static inheritance and the special all-link rule.

`floor_witness.py` compared the actual five-term coefficient with its rule mean at 15 clusters on the first panel of the review fixture. Both estimates were 0.5647598 to seven decimals. Both took `unmeasured_estimand_plugin` with the two-entry input and with the frozen 281. On synthetic pilot moments at six clusters the ratio changed from .700252 to .699 and licensing switched. The decision sequence changed from five passes to open, open, open, fail, fail. This exercises the arithmetic without launching a pilot. The earlier dry run exercised all 448 single-entry shocks in both orders.

## Other files and shared tests

Under `tests/unit` I changed the following existing tests.

- `test_constant_arm_any_outcome.py` now expects the exact mixed-regimen withholding in T14a. `test_plotting_result_matrix.py` covers a withheld level beside retained values.
- `test_sequential_baselines.py` reads the curve from the new return pair. `test_longitudinal_mixed_node_sites.py` includes the new categorical reader in the two reviewed lists.
- `test_estimand_floor_snapshot.py`, `test_estimand_floors.py`, `test_hazard_limit_targets.py`, `test_learned_regimen_fold_covariance.py`, `test_learned_rule_fold_covariance.py`, `test_outcome_floor_witnesses.py` and `test_working_model_constant_cells.py` have witnesses where the new rule withholds an interval or takes precedence. They keep the earlier checks with the level rule disabled and check the new behavior on the original inputs. The documentation runtime witness now prints the estimate and status for the affected example.

The new test file is `tests/unit/test_constant_level.py`. The documentation changes are `docs/architecture-invariants.md`, `docs/roadmap.md`, and the following Markdown pages.

- Under `docs/technical-reference` I changed `adaptive-iptw`, `inference`, `longitudinal-tmle`, `msm-projections`, `point-treatment-tmle`, `scope-and-refusals` and `sequential-baselines`.
- Under `docs/user-guide` I changed `estimands`, `inference`, `learned-rules`, `longitudinal-estimators`, `longitudinal-plans`, `longitudinal`, `policies` and `survival-fitting`.

The row contains the amended plan, side-by-side amendment, draft release note, report, replay files and `evidence/build` scripts, manifests, patch and small outputs. `locations.py` generates the function map in `locations.out`. The earlier branch included the original amendment and smoke at `1efaeaa7`. No historical results were overwritten.

## Earlier commands and results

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
| `python E/floors.py` from the workspace root | PASS. Generation only at that stage |

A second symbol search added 12 files or individual cases in `second.list`. I compared the 330 distinct existing failures and errors with BASE because the search exceeded 150 files. The 37 passing on BASE are in `changed.list`. The repairs included reusing working-model coordinates to avoid extra peak memory and handling warnings on paired fits. Four cases needed the second repair. All 37 were covered by passing repair runs. I did not rerun the whole list.

## Closing commands and comparisons

Here R is `plans/rows/X385/replay`. Replay checks used BASE first on PYTHONPATH in fresh processes. `replay/runner-brief.md` gives every Linux command and projected CPU cost. Local smoke ran below one CPU-hour. These were short draw checks, not complete fitted gates.

| Command | Result |
| --- | --- |
| `python R/inventory.py`, `python R/additions.py` in the first run | 251 registrations, 84 and 89 additional gate or report rows |
| Original `python R/replay.py STUDY CHECKPOINT --start 0 --end 2400 --pairs 2` at the earlier revision | Repeated SDR matched, default bands stopped. Superseded |
| `python R/manifest.py`, `python R/replay.py list` | 56 studies, 114 blocks, 222,400 keys. Binding check ended at 134.6 CPU-seconds |
| `python R/smoke.py on tmp/smoke385.db`, then `off` | No failures in either run, 98.95 and 111.52 CPU-seconds. Includes two static band draws and checks of both sizing rounds |
| `python R/checks.py`, `python -W ignore R/test_band.py` | PASS, PASS. See `replay-mask-checks.out` and `replay-band.out` |
| `python R/checkpoint_check.py SIDE tmp/proof385b` with on, on, off | COMPLETE default-simultaneous-bands-1082 2 1, 38.33 CPU-seconds, including resume |
| `python E/loss.py` | Means .05902 and 0 after the same count of omissions |
| `python E/floors.py`, then apply generated hunks | 628 final longitudinal values, 458 marks and nine point marks passed. Generation log in `final-floors.out` |
| `python E/floor_witness.py` | PASS, 13 mutations rejected and both paired fixtures matched |
| `python E/labels.py` in base, then tmle | 34 intervals, binary64 PASS |
| `python E/check.py floor385a E/final.list -n 2 --dist loadgroup` | 4 failed, 972 passed, 1 xfailed, 1 error |
| `python E/check.py repair385b E/floor-repair.list -n 2 --dist loadgroup` | 257 passed |
| `python E/check.py static385b tests/unit -n 2 --dist loadgroup` | 16 failed, 12,236 passed, 1 skipped |
| `python E/check.py static385c tests/unit/test_test_tiers.py` | 5 passed |
| BASE `python E/check.py floorbase385 E/floor-base.list` | 15 failed, 4 passed, 1 error |
| `python E/close.py` | 16 shared failures or errors, five repaired cases, 34 numerical matches |
| `python -m ruff check .`, `python -m ruff format --check .` with cache under tmp | All checks passed, 4,082 files already formatted |
| `python -m mypy --cache-dir ../tmp/mypy` | Success, no issues in 414 source files |
| `python -m tests.docs_impact --base HEAD --worktree --body-file ../plans/rows/X385/build-report.md` | PASS. E/scoped on PYTHONPATH appended affected paths to unqualified Git diffs |
| `python -m tests.prose --path PAGE` | Five changed pages exited 0. I split two long paragraphs and checked those pages again |
| `git diff --check -- docs src tests/unit tests/tiers.py tests/studies` | Clean in the library |

The search for floor lists, raises, measured kinds, unmeasured statuses and lookup symbols selected 12 files in `final.list` after excluding `test_method_evidence.py`. The first run's long lists and mutations were not repeated. `close.out` maps every failure. BASE passed both curve cases, the historical X313 screen and the static study-import check. The new inheritance test used a non-iterable PanelDesign as a tuple, which I corrected. The three repaired floor files passed. The static repair adds `constant_level` to `EVERY_WITH_STUDY_IMPORTS` in `tests/tiers.py`, retaining its every-interpreter coverage. All five tests in the tier file passed.

Of the remaining cases, 13 in `test_ci_scope_sites.py` failed to start Bash on both trees. Two tests in `test_red_cell_ledger.py` lack `continuous_time_longitudinal/longitudinal-rows.csv.gz`. `test_few_cluster_floor_design.py::test_the_committed_runs_reproduce_the_shipped_floors` needs seven missing files from `few_cluster_floor_tmle`, including `pilot-raw-log.csv.gz`. Those three data cases failed identically on BASE. There is no outstanding new failure in the checks run.

## What remains unverified

- Of 293 cases also failing on BASE, 279 depend on absent study files. The interval audit accounts for 268. Five need the SDR repeated pairing tables. Two red-cell checks need `continuous_time_longitudinal/longitudinal-rows.csv.gz`. The others need the few-cluster floor record, the G14 width census, longitudinal incremental reference rows and LTMLE bootstrap rows. `absent.out` lists the missing paths reported by the exceptions. `base-failed.list` gives the test IDs.
- The other 14 are the 13 Bash startup failures in `test_ci_scope_sites.py` and the pre-existing golden difference of about 1.6e-9 in `test_hazard_walk_blocks.py`. I left `test_method_evidence.py` and the wider suite to CI. No data were fetched.
- Sphinx HTML remains unchecked without `myst_nb`. The prose and impact checks ran offline with Git reads limited to the requested paths.
- The design and saved-result checks exercise strata, clusters, positive and zero weights, missingness, full and fast bootstrap configurations, retargeting and bound replay on applicable routes. They do not exhaust every combination for every builder. I did not run a real neural-network training job, an independent review, the complete historical floor attack or a live pilot.
- The synthetic low-count example tests licensing and decisions. It does not establish that both pilot streams ran. No pilot or floor study ran. Full study rows for the default bands, thin nodes and most other replay studies were absent. Neither committed-row reduction nor study-wide equivalence has been verified. The owner must assess changed studies for `tests/canonical/recorded-before.md` after replay. No new standing verdict was entered.
- The generated unified diff in plans retains blank context lines with the standard single-space prefix. The library diff passes its whitespace check.

## Repairs after the review

The review of the build is answered in [repair-report.md](repair-report.md), with its scripts in `evidence/repair/`.

- Finding 4: the warning of a working model names a constant level once, as pooled or as one separate part of the model.
- Finding 5: each few-cluster page names the `point-floors.csv` that keeps what its run measured.
- The report reads the reviewer's commits `010f7954`, `4df31990` and `dd0a4261` without a finding. It finds one fault in `05e1e7a3`: at a mixed visit every fold gets the same histories. `evidence/repair/mixed.patch` repairs it.
- Four tests of `test_sdr_repeated_method_study.py` ask for a public interval that the rule now withholds. They are left as they are, because the repair of the study readers follows the replay.
- The later merge with X381 and X382 and the changed test of the panel limits are read in [merge-commits-reading.md](evidence-review/build/merge-commits-reading.md).

## Last repairs

[repair-hazard-report.md](repair-hazard-report.md) gives four repairs with their tests, and its scripts are in `evidence/repair-hazard/`. They are in the last commit of `codex/x385`, on `f502a452`.

- `hazard.py`: a regimen reads a cell only through people of positive observation weight, also with several treatment nodes.
- `test_projection_guard.py`: the public standard errors of the shown draws are checked again, and so is the reference of draw 33467.
- Three pages: a risk of 0 or 1 takes `out_of_range_plugin` unless an earlier status already withholds the interval.
- `_observed_course`: at a mixed visit each fold's fitted policy is checked on its held-out people only.

Six fits with positive weights gave the same 72 estimates, standard errors and statuses before and after.
