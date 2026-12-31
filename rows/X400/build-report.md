# X400 build report

## Open questions

None about the rule. The build is uncommitted on `codex/x400` against BASE `3896fb6bde954ce310d27d2f19f3e1921c830274`. No new test failure remains in the selected runs. **No clustered interval moved.** The direct arm-code checks improved from 16/18 to 18/18.

## Departures and limits

- The point check also runs before in-sample tuner work and in the fast bootstrap, which bypasses ordinary preflight. Both needed small calls in `tmle.py`. The shared check in `targets/base.py` is unchanged.
- The original policy and read probes request three folds, and the grid part of the routes probe requests two. I ran them unchanged and supplemented them with five-fold point runs and the existing three-fold policy test module. I changed no gate, law, seed, floor or support label.
- The search found 1,227 files. Under the size rule I selected 121 nearby files and ran only failures on BASE. No whole-suite run, study, commit or push. The separate BASE worktree stayed clean.
- I ran documentation checks offline because the normal build installs packages and fetches inventories. Sphinx stopped at missing `myst_nb`. The environment also lacks `sphinx_copybutton` and `sphinx_design`. I could not verify rendered pages.

## BASE locations and files changed

Paths below are relative to the library. The standalone plan preceded code. It and this report are in `plans/rows/X400/`, with scripts, selections and logs under `evidence/build/`. Line numbers below refer to BASE. The function index is in `search.txt`.

Under `src/cleverly/` the changes were as follows.

- `estimators/mediation.py` near 1058 and 1120 now checks incremental blocks in `_check_incremental` before allocation and static blocks in `_codes` after code validation. Both use the writers’ block names.
- `longitudinal/structural.py` at 2318, 2932 and 3158 now calls `_check_blip_names` after parsing in `StructuralNestedMean.fit`, `_preflight_policies` and `_plan_prepared`. In `longitudinal/blip.py` both paths reach `_declare` near 1501. It checks all coefficient names together and intermediate terms per node, sharing `_node_terms` with `_node_design`.
- In shared `study.py`, `IdentifiedEffect._point_parameter_keys` near 9739 and the former `_learned_contrast_keys` near 9828 now share generation in `estimators/_estimand_kinds.py` through `_point_aliases`, `_point_labels` and `_check_point_names`. These follow requested built-ins, retained axes, binary collapse, learned direction, terms and actual strata. Custom targets retain their path. Updated class docstrings for `RegimeMean`, `RegimeContrast`, `ModifiedTreatmentPolicy` and `IncrementalMediation`.
- Shared `estimators/tmle.py` changes cover `TMLE.fit` (docstring), `_preflight_fit_configuration` (5185, after filtering), `_check_policies` (8555), `_retarget_detailed` (10241 and 10727) and `_bootstrap_point_estimates` (12755). `estimators/iptw.py` checks `AdaptiveIPTW._retarget_detailed` near 1756 and passes the reference near 1857. Initial checks are inherited. Shared `longitudinal/estimator.py` and `inference/results.py` were untouched.
- `survival/result.py` near 863–965 now shares `_check_survival_names` with `survival/engine.py::_initial_inputs` near 1780 and `survival/longitudinal.py::_Fit._preflight` near 1959. After reference resolution it checks levels, differences and potential ratios per time, plus baseline restricted rows per cutoff. Late guards remain.
- `estimators/_tuned_policies.py` near 283, 764 and 856–1085 shares `_policy_label` and `_check_policy_names` between tuning checks and resolution. Final names and actual fold components are checked separately.
- `estimators/_arm_leverage.py::regime_counts` near 868 uses the declared reference. In `estimators/_estimand_kinds.py` near 182–249 and 460–515, `_codes_read`, `point_arms_read`, `_contrast_sides` and `point_estimand_kind` match whole names against declared coordinates. `sensitivity/omitted_variable.py::axis_parameters` near 689 reads only the reported learned direction.

Under `tests/unit/` I added `test_parameter_owners.py` and extended `test_point_tuned_caps.py` for its existing few-fold setup. In `test_clustered_leverage.py`, `test_a_regime_that_treats_everyone_reads_the_treated_arm` now declares reference `zero` for the pair it asserts. Previously it relied on counts for an unrequested pair. In `test_point_memory_guard.py`, `test_cluster_samples_count_levels_but_share_repeats_and_strata` now supplies the default one-column name `V1` alongside synthetic stratum levels. No assertion was removed or relaxed.

Updated Markdown pages under `docs/technical-reference/` were `adaptive-iptw`, `blip-projections`, `continuous-time-longitudinal`, `continuous-time-survival`, `mediation`, `point-treatment-tmle` and `structural-dynamic-effects`. Under `docs/user-guide/` they were `mediation`, `policies` and `survival-exact-times`. The grid rename was already documented.

## T3 and mutations

The first red run had 16 failures. Paired tests use absolute tolerance 1e−10 and zero relative tolerance for numeric comparisons. Fit spies check timing. Each temporary mutation was undone. `mutate.py` recorded 32 failures as expected, two late collisions caught and `survivors []`.

| Test | Mutation and observed result |
| --- | --- |
| `test_incremental_blocks` | Skipping the check lost the expected DataError in both orders of both collisions. |
| `test_static_blocks` | Forced equal block names and skipped the check. No early error. |
| `test_blip_nodes` | Removing either global check lost the error. Removing the local term check reached evaluation. |
| `test_stratum_aliases` | Removing first, retarget or bootstrap checks on each estimator lost the early error, reached the late TMLE RuntimeError or called the nuisance spy. Includes conditional collisions and safe names. |
| `test_exact_time_rows`, `test_panel_rows`, `test_panel_contrasts` | Removing preflight missed both baseline cases and both panel cases. Forced late restricted and panel contrast collisions still failed at assembly. |
| `test_panel_zero_risk` and existing reverse-ratio tests | Controls retained the difference, omitted the undefined ratio and preserved reverse orientation and pair support. No new mutation of ratio arithmetic. |
| `test_policy_component_names` | Removing either final or expanded checks for fitted and tuned policies with and without strata failed all eight cases. |
| `test_clustered_owners` | Restoring all pairs, all counts or split-based kinds failed assertions. |
| `test_level_and_contrast_kinds`, `test_learned_sides` | Splitting IPSI labels or admitting both learned directions failed, including both orientations. |

## Six probes on BASE and build

Ran from `plans/rows/X400/` with `run.ps1 base probes` and `run.ps1 tmle probes`. Full output is in `base-probes.txt` and `tmle-probes.txt`.

- `probes/attack.py` reproduced natural 0.4899902 overwritten by 0.4836403, total −0.006350 becoming zero and direct 0.0011556 becoming 0.0082334. The build refuses both collisions early. Comma cases with 10/12 risk names or 17/18 including restricted rows moved from late ValueError to early DataError. Clean fit retained 25. X394 already refused hidden duplicate grid rows for RegimeContrast on both trees. Safe grid runs retained 20 restrictions, 30 rows per draw and weighted value 2.516877656938725.
- `probes/blip.py` reproduced 1.098714 overwritten by 3.066339 and 1.069618 by 3.067098. Both paths now refuse early. Renaming the second node to B preserves both coefficients.
- `review-probes/strata.py` reproduced AdaptiveIPTW storing five of six, replacing 0.4153 with 0.7779. The build refuses early and the clean case keeps six.
- `probes/routes.py` moved TMLE strata and panel collisions from late RuntimeError and ValueError to early DataError. `a][S=9` still gives six. The synthetic ambiguous read changed from (2,3) to unknown for default reference 0. Explicit references 1 and 3 give (0,1) and (2,3). Both runs stopped later at the grid fold minimum.
- `probes/policies.py` hit the fold minimum for all three on BASE. The build catches average and fold 1 first. Fold 4 still reaches the minimum and succeeds in the three-fold test setup. At five folds, average and fold 1 moved from late failures to early errors. Fold 6 retained three estimates.
- `review-probes/reads.py` hit the three-fold gate for references 1–3 on both trees. Supplemental `codes.py` directly checked three contrasts per reference for seeds 0 and 1 at five folds. For reference 2, `ate[a vs b vs c]` now reads (0,2) instead of (1,3) for both seeds. **Zero of 18 intervals or support labels moved.**

## Bit-for-bit comparison and commands

`evidence/build/run.ps1` put each tree’s source and root first on PYTHONPATH, checked `cleverly.__file__`, disabled bytecode and used separate temporary directories. Commands below are abbreviated by script name. Logs use the tree and task names.

- `compare.py` on each tree and `check_results.py` matched **38 fits containing 255 estimates**, all saved round trips and **37 replays containing 239 estimates**. Float bytes matched for estimates, influence arrays, SEs and intervals where available, with plug-in diagnostics for unavailable inference. Order, names, scale, status and support labels matched. Final line was `Different from own replay: []`. Panel replay lacks an X105 adapter on both trees. Its fit and saved result matched.
- `paths.py` ended with `early errors 284 unexpected []`. Coverage included strata crossed with clusters, weights and missing outcomes for both point estimators, preview, fit, saved data, planned and actual refit, retarget and fast bootstrap. It also covered blips, policies, mediation and exact time where applicable. Four cross-fitted missing-outcome policy cases met an earlier capability refusal. In-sample missing outcomes were exercised.
- `select_tests.py` searched symbols, fields, routes, memory guards and review lists. `tests.ps1` used `pytest -q -n 2 --dist loadgroup`. The first focused group passed 466. Static tier over `tests/unit` excluding `test_method_evidence.py` ended with 15 failed, 12,152 passed, 1 skipped. The 104-file nearby batch ended with 4 failed, 6,456 passed, 4 skipped.
- `base_failures.ps1` ran those 19 cases on BASE. **18 failed, 1 passed**. The sole regression was the synthetic memory fixture above. Its full file passed 111 after repair. The final rerun of parameter owners, cluster population and both continuous survival files passed 240.
- `ruff check .` returned `All checks passed!`. `ruff format --check .` reported 4,065 already formatted. `python -m mypy` found no issues in 413 source files. `git diff --check -- src docs tests/unit` was clean.
- `docs.py` reported `impact 0` with five page waivers explained in `body.md`. Prose checks completed with advisory findings. Offline Sphinx ended with `No module named 'myst_nb'`.

## Remaining verification gaps

Thirteen `test_ci_scope_sites.py` failures reproduced on BASE because Bash could not start. Optional platform and dependency skips remain. The comparison covers the exercised fits. CI retains the wider suite and `test_method_evidence.py`.

**Missing study data, separately.** Two `test_red_cell_ledger.py` failures required `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz`. Three `test_mediation_incremental_design.py` failures required `property-replicates.parquet` under `tests/canonical/mediation_incremental/` and `tests/canonical/mediation_incremental_slow_g/`. All five reproduced on BASE. Those study checks remain unverified.
