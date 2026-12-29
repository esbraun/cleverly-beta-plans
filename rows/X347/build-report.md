# X347 build report

## Open question

**Does the exact 1 in T15 apply to the iterated mean with zero-weight survivors still present?** Both models refuse the later horizon with and without those survivors. Hazard targeting gives exactly 1 at the first horizon in both samples. The iterated mean includes the zero-weight rows when it determines whether a regression is constant. With those rows present it withholds the interval but can give a value just below 1. Section 4 warns against comparing the models at a limit on such a sample. Changing that regression would exceed the positive-weight support check in item 7. I left that decision open. T15 checks the refusal, withheld interval and proximity to one there, and checks exact one for the hazard fit and the sample without the survivors.

Run this from tmle. The dynamic plan has 200 followers, of whom 20 survive with weight zero.

```python
from tests.unit.test_hazard_limit_targets import RULE, fit, panel, risk

d = panel()
d.loc[d.A == d.W, ["Y1", "Y2"]] = 1
d.loc[d.index[d.A == d.W][:20], ["Y1", "Y2", "wt"]] = 0
for x in (d, d[d.wt > 0].reset_index(drop=True)):
    for model in ("iter", "iterative"):
        e = risk(fit(x, regs={"rule": RULE, "ctl": 0}, algorithm=model, weighted=True))
        print(len(x), model, e.psi, e.inference)
```

## Release note

- A direct hazard risk in `LTMLE` now reports zero when nobody following the plan had that event. It reports one when everyone still following the plan at a visit had the event and there were no competing events through the horizon. These risks used to sit just inside the endpoints. A declared bound can keep the estimate inside the range. The risk loses its interval, as does a difference, ratio or restricted mean that uses it. The other targets can now converge on their own.
- Longitudinal fits can now refuse a plan supported only by people with zero observation weight. This includes training samples and refits. A studentized bootstrap band can widen or disappear when a draw has a zero standard error.

## Files, decisions and departures

All source paths below start at src/cleverly. The shared edits are local.

| Shared file | Edit |
|---|---|
| longitudinal/estimator.py | `_project_fits` omits excluded risks from pooling levels and unseen-history shifts, then raises omitted levels to the preceding maximum. `_separated` reads the exclusion flag. `_warn_parameter_statuses` names the regimen, cause and horizon. `_plan_hazard_block` passes the presence of resolved bounds to the continuation count. |
| longitudinal/sequential.py | Added `RegimenFit.hazard_limit_excluded`. The two shared support checks mask both demand and supply as applicable. `_risk_set_hint` counts positive weights and gives the earlier-horizon remedy. `_rule_hint` stops at the last declared treatment. |
| inference/bootstrap.py | `studentized_critical_value` counts zero standard errors as infinite deviations. `bootstrap_band` returns None and warns with the reason only when the selected deviation is infinite. A rank beyond the usable draws keeps the band with NaN limits. |
| _inference_status.py | Added a bound excluding the follower limit to both explanations of `separated_score_plugin`. |
| longitudinal/_memory_guard.py, inference/results.py, _support.py | Unchanged. |

- longitudinal/hazard.py holds the follower masks and cumulative limits, score and update exclusions, endpoint states, initial levels, cells, and targeting records. A negative level code in `bound_excludes_data` counts regimens from -1 for an exclusion across levels. Existing level entries retain their keys.
- longitudinal/hazard_backward.py applies the same limits on node panels. An internal pass flag prevents recursion. A separate targeted pass contributes only the bounded risks and curves. Its `BoundPass` value in `limit_targets` records the limit, convergence, step count and failure. It suppresses width logging and learner retention. Pooled cross-fits reuse their stitched predictions.
- validation/longitudinal.py distinguishes an unsolved limit from a separate bounded pass in the score row. study.py handles an absent band when narrowing a family. This caller needed a local guard because it copies the band with `replace`.
- tests/unit/test_hazard_limit_targets.py is new. The only edited shared test is tests/unit/test_hazard_mtp.py, `test_a_held_dose_cell_holds_every_slot`. Removing a hold on the old law now leaves a zero target. A single earlier dose cell with deaths keeps both horizons active. The hold and its mutation now read visit two. The original truth, convergence, step and score criteria remain in force.
- Documentation changes cover architecture-invariants.md, roadmap.md, technical-reference/{hard-stop-review,inference,longitudinal-tmle,scope-and-refusals}.md and user-guide/{assessment,longitudinal,longitudinal-plans,survival,survival-fitting}.md. The checkout has no X347 backlog line. The release note is above for the next release. Published release notes are unchanged.
- Plan files changed are studies.md and this report. No registration, study run, recorded-before entry, commit, push or checkout expansion. I used the existing preflight on both hazard routes. A missing band uses the warning channel to give its reason, preserving the return type of successful bands.

## Section 4

mut6.py temporarily swaps the targeted function body in one Python process, runs the named test and restores the original in a finally block. It never writes a mutated library file. mu7.log exposed two weak witnesses. Reading only the first decision passed when the shared panel had already removed every other path, so T4 now includes the opposite second decision. Counting any full node still obeyed the separate competing-event check. T3 now covers both the split at one visit and a competing event before a later full visit. mu8.log and mu9.log record the follow-ups. The final rerun in mufinal.log caught all 40 mutations.

| Test | Observation and mutation result |
|---|---|
| T1 | Both algorithms return zero and withhold on the original and unreceived-level laws. The 4,000-row diagnostic matches the iterated mean and the probe's .0009614. Dropping limits or skipping held levels fails. |
| T2 | Full, partial then full, static weighted, unweighted, and censored B1 risks give one. Skipping held full cells or retaining an initially zero score fails. |
| T3 | Cause-specific zero, split failures and an earlier competing event distinguish the limits. Using any event, treating a split as full for each cause or omitting the competing-event condition fails. |
| T4 | Only the first two horizons are zero. The third agrees with the fit of that horizon alone. Using the final horizon everywhere or the first decision's followers fails. |
| T5 | Modified and stochastic policies respect positive mass. Counting zero mass fails. |
| T6 | A positive event weight changes the decision. Clustered diagnostics match the iterated mean. Removing the weight test fails. |
| T7 | Repeated and isotonic fits give the constant status. The .80 and .55 pair gives .80 twice, versus .675 twice without the flag. Dropping cells, pooling the excluded level or starting at the learner fails. |
| T8 | The two .002 floors give .003996. The full second visit gives .82 after .80 under both algorithms, as in B2. Tested B1 bounded, upper and competing bounds, later bounds, continuous dose residual and standard error. Removing exclusion, keeping its score, using all times, reading the wrong cause, treating any bounded visit as binding or missing the observed slot fails. |
| T9 | Restricted mean 1.998, lost time, differences including zero minus zero, ratios, and unaffected controls. Removing the fit flag fails. The frame leaves interval fields missing. Summary, survival and incidence with difference panels, and forest run. Joint bands, sensitivity bounds and E-value refuse. |
| T10 | Save/load, two truncation limits, percentile zeros and a jackknife deletion at zero. The existing jackknife rule keeps that finite out-of-range point. At 90% two zeros give 39 and twenty give no band. At 95% one gives 40 and two give no band. All read 40. Three draws with unit standard errors at 95% keep every field of the base band, including the NaN critical value and limits. Omitting the flag, filtering percentile zeros, dropping zero errors or emitting an infinite band fails. |
| T11 | Static two-cause cells keep both terms. Riesz refuses survival. Collapsing held cells or invoking the direct limit rule on a working model fails. See the cross-tree comparison below. |
| T12 | The control agrees in estimate, spread and influence curve. Keeping the limit direction fails. |
| T13 | One event keeps an interval. Counting one as zero fails. |
| T14 | The score row reports the unsolved target. A fit of limits alone converges in zero steps at an initial risk of .5. Validation and assessment run. Deleting the target or taking the initial value after replacement fails. |
| T15 | Static and dynamic full-node refusals, weighted training complements, later covariates, both survival routes, a mean, policy demand, very small positive weights and JK1. Removing the guard, ignoring weights, masking only followers, masking supply alone, restricting demand to training rows or using original refit weights fails. The last two protect the added held-out and named replicate cases. See the question above. |
| T16 | Later covariates, an unreceived treatment, both endpoints, a binding first or both bounds, retained learners and an ordinary neighbor in sample and with folds. Dropping the mask, skipping the separate pass or reading nonfollowers fails. |

## Bit comparisons

Each process ran from its own checkout with absolute src and root first on PYTHONPATH and printed cleverly.__file__. Hexadecimal floats and array-byte digests avoid tolerance and display rounding.

- survey.py and surveyfull.py use L31 property indices 0 through 4. Each draw refits 32 BRR and 62 JKn columns. The 30 reported rows from 470 refits agree in point, plug-in and reported standard errors, both endpoints, failure counts, inference, full support and route. basesurveyfull.txt and tmlesurveyfull.txt have SHA-256 `a49b01c0f8f6eb7c2b69fd959384985314776a32a25f94bbf47e3edd4d543df1`.
- compare6.py covers 18 fits with 148 estimates. It compares both algorithms in sample and over three folds, static, dynamic, stochastic, modified policy, a held static zero, a working model, later covariates, SDR and the iterated mean, and a 40-draw band with positive standard errors. The weighted cases have 150 zeros in 500 rows. It includes intervals, labels, curves, pre-existing targeting records, bootstrap summaries and the band. basecmp6.txt and tmlecmp6.txt have SHA-256 `59ff294aeee9e500ee9bcb9bd1c9f6f167ae2677a68538595969df1497acddf8`.

- extra6.py checks the excluded backward targets at both visits with one and two folds. The base plug-ins are .002004712702220311 at visit one and .002248999999999946 or .002244100934656269 at visit two. The separate estimates, curves, convergence flags and 40,000 total steps agree bit for bit, while `influence_curve` becomes `separated_score_plugin`. baseback6.txt and tmleback6.txt match. tmleextra6.log also records the T15 example above, including the retained-row iterated mean of .9999999999996207 under `separated_score_plugin`.

## Checkout map

Both checkouts identified commit 15be3f69926f266fc10ccc891739fb1c2d70752c. The library branch is codex/x347. Paths below are relative to src/cleverly/longitudinal unless otherwise qualified.

| e59fdeb8 | 15be3f699 | Check |
|---|---|---|
| hazard 580, 1422, 2455 | HazardInputs 592 (loss_weight 682, path_weight 898), HazardFit 1456 (targets 1535, converged 1539, n_iter 1540, scores 1541–43, initial_levels 1545, bound_excludes_data 1555), mtp_inputs 2419 | Slot and path distinction remains |
| hazard 3286, 3310, 3800, 4021, 4147 | scores 3320, influence 3344, solve_per_horizon 3970, _newton 4197, _bounded_hazard_step 4319 | Basis also enters the secant step at 4080 |
| hazard 4835, 4953, 5040, 5152, 5302 | target_regimens 5237, _target 5356, target_mtp 5471, _cell_fits 5584, target_hazard_msm 5744 | Separate MSM entry |
| hazard_backward 1008, 1122, 1554, 1673 | backward_pass 1010, _assemble 1124, plan_time_varying 1556, _regimen_fits 1675 | Same pass structure |
| sequential 1289, 3744, 3783, 5244, 6842, 6866 | RegimenFit 1237, hazard_constant_nodes 1331, hazard_boundary 1335, _check_policy_arm_support 3827, _require_regimen_followers 3866, constant_nodes 5245, boundary_loadings 5330, _risk_set_hint 6985, _rule_hint 7009 | frequency still calls both at 536 and 539 |
| estimator 4979, 6664, 6687, 6819, 11958 | _project_fits 4987, _parameter_status 7046, _separated 7069, _warn_parameter_statuses 7225, _boundary_reach 12556 | Constant outside reach still wins over separation. _separated skips constant nodes. STATUS_RECORDS and precedent_status (2691) put unseen history (1472) and cumulative truncation (1545) ahead of constant (1975), separated (2231) and out of range (2262) |
| validation/longitudinal 1299, learned 386/420, inference/bootstrap | _hazard_score_row 1332, learned unchanged, studentized_critical_value 608, bootstrap_band 646 | Existing score lookup and learned refusal |
| test_hazard_mtp | test_the_loss_is_weighted_by_omega 598, test_a_held_dose_cell_holds_every_slot 813 | Both present |
| longitudinal-tmle 1332, 1634, 1642, 1700, 1845 | 1584, 1924, 1932, 1990, 2141 | Prefix holds also at 2294 |
| inference status rows, scope 153, invariants 330/1015, hard-stop 129, survival 83 | 1647/1654/1655, 163, 324/1052, 129, 83 | Scope row moved |
| roadmap F31/F41, X347 | 2685/2794, no literal X347 | No numbered backlog entry to remove |

## Study result in three lines

- Zero affected hazard draws in 726,500 sample keys after the held-cell exception.
- All 398,000 band resamples had positive standard errors.
- Under the support ruling 0 of 5,600 L31 draws could change, so section 5 passes and no recorded-before row is due. The literal zero-weight screen flags all 5,600.

## Commands and checks

The supplied interpreter is Python 3.13. All caches, basetemp directories and scratch scripts are under tmp. Worktree commands ran with bytecode writes off. Base loaded base/src/cleverly/__init__.py and the build loaded tmle/src/cleverly/__init__.py.

| Command | Last line or result |
|---|---|
| git status -sb, rev-parse HEAD in both trees | codex/x347 in tmle, commit in the table above |
| python ../tmp/surveyfull.py, compare6.py and extra6.py in each checkout | matching outputs detailed above |
| python -m pytest -q tests/unit/test_hazard_limit_targets.py tests/unit/test_hazard_mtp.py::test_a_held_dose_cell_holds_every_slot --durations=6 --disable-warnings | Before the additional T10 check, 50 passed, 385 warnings in 377.52s (0:06:17), unew6.log |
| python ../tmp/mut6.py | 16c AssertionError on the bounded target status, mufinal.log |
| python ../tmp/ops6.py | Jackknife covariance recorded a zero in the first deletion. The initial plot call used the wrong keyword. T9 reran with scale, cause and forest on the actual plotting API. |
| ruff check . in each tree | All checks passed! |
| ruff format --check . | 4016 files already formatted on base, 4017 on tmle |
| mypy in each tree | Success: no issues found in 411 source files |
| python -m tests.prose --path on all edited pages | advisory findings reviewed, prose6.log |
| python ../tmp/impact6.py | PASS, impact7.log. This runs tests.docs_impact against HEAD with git diff restricted to src, tests/unit and docs. waivers6.md explains the four general pages left unchanged. |
| python ../tmp/docs7.py | build finished with problems, 623 warnings (with warnings treated as errors). Same 623 warnings on both trees after normalizing paths, no new ones. This runs Sphinx -W --keep-going -b html on scratch copies with external inventories disabled. Nox would install dependencies and request inventories, contrary to the offline restriction. |
| CLEVERLY_TEST_TIER=static python -m pytest -q -n 4 --dist loadgroup tests/unit on base | 13 failed, 12068 passed, 1 skipped, 1 warning in 153.24s. bs6.log shows bash exiting with E_ACCESSDENIED and a pytest cache rename warning in tmp. |
| Static tier on tmle after the stop | 13 failed, 12,070 passed, 1 skipped in 154.07s (static.log). Both trees failed the same 13 tests in test_ci_scope_sites.py when Bash could not start the CI scripts. |

## Coverage after the stop

The wide sweep was cut short. The build half never ran on list6.txt or add6.txt. The separate checks after the stop used sel.txt, which selects files naming distinctive changed functions, classes or fields, hazard tests, memory tests and tests listing reviewed functions. The counts below refer to these file runs. The static tier is separate.

| Files | Base | Build |
|---|---|---|
| 99 in both list6.txt and sel.txt | Completed | Completed |
| 415 in list6.txt outside sel.txt | Completed | Did not run |
| 8 in both add6.txt and sel.txt | Partial run of the list | Completed |
| 21 in add6.txt outside sel.txt | Partial run of the list | Did not run |
| 6 in sel.txt outside both lists | Did not run | Completed |

- br6.log covers all 514 files of list6.txt with 54,430 passed, 1,993 failed, 1,613 errors, 2,948 skipped and 3 xfailed. brids6.txt records the failures and errors. brmiss6.txt lists 132 study directories implicated by missing records in this lean checkout.
- ba6.log stops at about 42% of the 29-file addition. It shows no test IDs, so individual base completions cannot be inferred. The eight files also run on the build are test_atmle_engine.py, test_cluster_centring_sites.py, test_continuous_survival_jump_bound.py, test_learned_rule_fold_covariance_sites.py, test_omitted_variable_plugin_second_order.py, test_plugin_stack_engine.py, test_small_sample_scale_sites.py and test_weight_calibration.py.
- The six build files outside both lists are test_hazard_held_cells.py, test_hazard_limit_targets.py, test_hazard_time_varying_study_design.py, test_option_ratio_trim_hazard_design.py, test_point_survival_hazard_scale.py and test_point_survival_hazard_study.py. None of the 14 files without a completed base comparison failed.
- Full CI with the study records covers the remaining files and the comparisons this checkout could not settle. It was not run here.

## Failures and repair

The tests after the stop found a defect in `bootstrap_band`. The 113 files in sel.log had 8,987 passes, 9 skips and 27 failures before repair. Comparing full test IDs after removing the worker group suffix gave 21 matches in brids6.txt.

| Shared failures | Evidence |
|---|---|
| 18 in test_band_rerun.py | Nine study smoke checks and nine manifest checks lacked property-replicates.parquet or replicates.parquet. |
| 2 in test_support_rows.py | Both C09 learner cases lacked ctmle_sequences/r_folds.csv.gz. |
| 1 in test_hazard_walk_blocks.py | `test_the_one_block_fits_are_the_golden_fits` gave the same relapse risk at time 1 on both trees, 0.08182591973346844 against 0.08182591960040923 at relative tolerance 1e-9. |

The other six failed only on the build, two each in test_measured_targets.py, test_bootstrap_intervals.py and test_ltmle_bootstrap.py. The paired reruns recorded 32 passes in six-base.log and 26 passes with those six failures in six-tmle.log. The build discarded the band for every nonfinite critical value. Section 3 item 10 and base agree that too few usable draws must retain the band.

For three draws with unit standard errors at 95%, base returned a NaN critical value, two NaN limits for x, alpha 0.05, three replicates and the default unclassified support. The new T10 check compares every field with that result. Before repair it failed at `assert band is not None` (red.log). The repair limits the warning and absent band to infinity. The docstring and inference page distinguish these cases. The guard in study.py still handles an absent band when narrowing a family. The six existing tests are unchanged.

## Verification after repair

**No test in the comparison passed on base and still failed on the build.** All six regressions and the new T10 check passed. All 20 remaining failures in repair.log matched failing IDs in brids6.txt and reported missing study files. The shared hazard mismatch was outside this rerun.

The rerun used `python -m pytest -q -n 4 --dist load` on all 20 files in sel.txt containing `bootstrap_band` or `studentized_critical_value`. It recorded 3,703 passes and 20 failures in 893.04s. The files were test_hazard_limit_targets.py, test_bootstrap_intervals.py, test_ltmle_bootstrap.py, test_measured_targets.py and the following 16 under tests/unit.

- test_band_exports.py, test_band_family_gates.py, test_band_rerun.py, test_boundary_node_variance.py
- test_continuous_survival_bootstrap.py, test_design_width.py, test_long_horizon_support.py, test_longitudinal_ratio_trim_hazard.py
- test_narrowed_bootstrap_band.py, test_plotting_result_matrix.py, test_projection_fold_rank.py, test_serialization.py
- test_support_key.py, test_support_review_fixes.py, test_support_rows.py, test_support_scope_sources.py

After repair, `ruff check .` passed, `ruff format --check .` found all 4,017 files formatted and `python -m mypy` found no issues in 411 source files.
