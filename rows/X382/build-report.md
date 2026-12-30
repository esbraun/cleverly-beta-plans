# X382 build report

## Open questions

None about the rule. **All 112 masked fits agreed with deletion** on names, inference status, interval availability, node presence and support label. All 27 test failures reproduced on BASE. No study was rerun.

BASE was `efd57bf035812820707bffbd26d167c199f5ce4f` in both worktrees. The build remains uncommitted on `codex/x382`. Nothing was pushed.

## Decisions and departures

I wrote rev 2 before editing the library. A1 adds sequential IPW, g-computation, IPSI and longitudinal Riesz. A2 removes the proposed flag, saved field and compatibility work. The four minors correct the SDR projection explanation, expand tests and docs, and identify the intervals withheld on deletion. The SDR projection ignores per-regimen constant-node status even after deletion. X401 owns that limitation.

There was no change to the statistical rule. **Point preservation is subject to rounding.** Skipping the unnecessary LTMLE solve changed the last digits by at most `3.23e-13` on the 112 fits and `3.80e-13` on the additional cases. Every other route had zero change. Physical deletion differed from masked LTMLE by up to `3.928916058160148e-6` on the 14 ordinary draws, matching the plan. Deletion can change normalization, finite-sample corrections and splits.

I added a clarification to `scope-and-refusals.md` after the documentation impact check. I limited validation to the static tier and the nearest files from the search, and ran only failed IDs on BASE under the large-list instruction. The offline docs build and two Torch checks remained unavailable.

## Files and call audit

Under `src/cleverly/longitudinal/` unless qualified. Lines are BASE → build. “Positive” means intersecting the original fitted rows with strictly positive observation weight for that fit. No threshold, learner rows, prediction rows, loss weights, score masks, split, support label or variance formula changed.

| File and function | Lines | Before → after |
|---|---|---|
| `sequential.py` · `_fit_node_regression` | 4260 → 4260 | Training followers, including arm restrictions → positive training followers, after existing scaling |
| `_fluctuate_node` | 4904 → 4911 | Solve rows → positive solve rows for both target and initial |
| `_fluctuate_node_bounded` | 5002 → 5013 | Same change on the rescaled pair, forwarding observation weights |
| `_fluctuate_node_ruled` | 5148 → 5164 | Same change on the input scale |
| `constant_nodes` | 5310 → 5327 | Stored `trained_on` → positive stored rows using `fit.obs_weights`, preferring `regression_target` |
| `boundary_cells` | 5347 → 5365 | Same change for both the endpoint and the cell rows |
| `plan_recursion` | 6288 → 6308 | Horizon followers in the planned sample → positive subset |
| `_untargeted_recursion_in_fold` | 6357 → 6377 | Complement followers → positive subset before slicing |
| `joint.py` · `_stitch_cell` | 636 → 636 | Training followers → positive subset for each override |
| `sdr.py` and `ipsi.py` · each `_recursion` | 397 → 397, 442 → 442 | Each regression's fitted rows → positive subset before slicing |
| `baselines.py` · `fit_ipw_cell` | 666, 667, 672 unchanged | Followers → positive followers for cause, all-cause and scaled final terms |
| `../riesz/longitudinal.py` · `_constant_node`, `_target_node` | 502 → 502 | Node rows → positive rows for target and equality |
| `../validation/longitudinal.py` · `_longitudinal_nuisances` | 1835 → 1835 | Stored mask → positive stored rows only for the omission decision |
| `frequency.py` · `_regress`, `_targeted` | 545 → 545 | Regression already reads present followers. Targeting now passes counts on present rows |
| `msm.py` · `fit_regimens_msm.backward_pass` | 718 → 721 | All fitted rows retained. A comment explains that a broader refusal loses estimable coefficients |

The other touched functions in `sequential.py` are `fit_regimen`, `_pooled_targeting` and `_fold_fluctuations`. They supply observation weights separately, keeping the fold-owner intersection. Only documentation changed for `SequentialStep.constant_folds` and `constant_target`. Neither `estimator.py` nor `hazard.py` changed.

**After X353 merges**, retain its rewritten `boundary_cells`, including the hazard return, `inside` test, `_iterated_mass` and `_replace(order=order, mass=mass)`. In its iterated-mean loop form `rows = step.trained_on & (fit.obs_weights > 0.0)`. Use `constant_target(target, rows)` and `BoundaryCell(step.time, rows, value)`. Restore the positive-row docstring. Repeat the masked/deleted comparisons and verify unit counts, loadings, intervals and contrasts against X353's bound. The current hand calculation in `_loading` checks BASE's bound. I inspected `origin/claude/project-thread-qe7h19` at `76bac3d84ff86f631064b4eebd1588ca0f303501` without merging it.

The new file is `tests/unit/test_positive_weight_nodes.py`. Existing `test_cross_fitted_longitudinal_msm.py`, `test_mtp_tuned_caps.py`, `test_pooled_longitudinal_targeting.py` and `test_stopping_rule_longitudinal.py` now supply the required private solver argument. No existing assertion changed.

Docs changed in `docs/architecture-invariants.md` and `docs/technical-reference/{longitudinal-tmle,inference,sequential-baselines,scope-and-refusals}.md`. The longitudinal page includes IPSI. Planning files are `plans/rows/X382/plan.md`, `build-report.md` and the scripts and results in `evidence/build/`.

## Section 4 tests and mutations

All 43 new cases passed. `mutations.py`, `negative.py` and `witnesses.py` changed functions in memory, observed failures and restored them. All restored witnesses passed. The table distinguishes mutated code from changes to the input.

| Test group | Control and result |
|---|---|
| Exact law | Both references gave .20, .36 and ∓.16 with centered curves and zero live late residual. LTMLE added variance for a and the difference only. SDR withheld those two. Reversing the curve sign, dropping the reference loading or restoring all old masks failed. |
| Target and initial | Each of three shortcuts failed separately with the old target rows, old equality rows or loss weights. Losing bounded delegation, dropping equality, overwriting off-mask predictions, accepting empty or interior targets, rounding one ulp or excluding a `1e-12` follower also failed. Both endpoints and a nonzero residual were exercised. |
| Deletion and HT final | Both regimens, both horizons, competing cause, empty cluster and tiny mass matched deletion. Removing each IPW mask failed, including independent cause and all-cause controls. |
| Pooled refusal | Applying positivity at `msm.py` raised `CapabilityError` and lost both coefficients. Actual all-row constants retained the refusal. |
| Folds and saved steps | Old training flags, ignoring the stitched target and pooling the wrong rows failed. With 65 events in one held fold only fold 1 flagged. Risks were .5288146 and .5284387. A second split had no affected fold. Empty validation ran pooled, empty training or support refused. |
| Saved consumers | Old cell or omission masks and counting rows as clusters failed. The cell held 175 followers in 57 clusters. Risk limits, components, both contrast directions, covariance refusal, band exclusions, plots, summaries, validation, serialization and fitted-bound replay passed. |
| Riesz, IPSI and repeated outcomes | Restoring the Riesz mask lost the zero update and raised a direction error. Restoring the IPSI flag mask failed the two-fold witness. Repeated outcomes matched deletion. |
| Survey refits | Deleting the event PSU left 598 or 568 positive rows, risks .19699437 or .19626830 and a node under `unmeasured_estimand_plugin`. All 40 or 38 columns ran, df 20 or 19. Outer inference returned. Linearized and refit diagnostics agreed under weight rescaling. The existing failed-replicate test retained missing-follower failures. |
| Joint, policy, arm and planning | Removing the joint override, regression mask or planning mask failed. Both stack candidates, constant learners, per-arm predictions and missing-policy-arm preflight passed. |
| Continuous and precedence | Affine rescaling preserved the original-unit constant outcome decision. Interior carried values stayed interior. Limiting a different solve retained its convergence warning and deletion status. |

## Comparisons and commands

Scripts ran with `env/Scripts/python.exe`, bytecode disabled, the selected worktree's `src` and root first on `PYTHONPATH`, and the import location checked. The evidence directory contains paired outputs and numerical records. Several supplied scripts install trial patches, so the native comparisons below ran separately.

| Command or script | Last result or comparison |
|---|---|
| `probes/ordinary.py` | 14/200 exposed. All 14 regained LTMLE risk and difference intervals and withheld both under SDR. The trial MSM override refused 14/14 on both trees. |
| `probes/check.py` | Maximum deletion gap `3.928916058160148e-6`. Pooled LTMLE retained 14 separated differences. SDR retained 10 shown and four sparse differences. |
| `probes/laws.py` | No zero mass among 43,520 records. Existing totals agree on 526,400 property and 75,200 pilot columns. Last line reports 12 declared pilot failures including 10 replayed. |
| `evidence-review/routes.py`, `simple.py` | Native discrepancies fell to zero. The IPSI comparison ended 7/7. The parametric g-formula retained its GLM failures. |
| `evidence-review/cost.py`, `attack.py` | Maximum coefficient shift zero. All 36 attack decisions matched deletion, including four identical no-follower refusals. |
| `compare.py` | 21 each for LTMLE, SDR, Hájek IPW, HT IPW and g-computation, plus seven IPSI. All 112 matched deletion. All 153 positive, nine unweighted, 15 additional controls and 112 deleted fits matched BASE bit for bit. |
| `other.py`, `replay.py` | 25 additional controls matched, including 16 positive Fay columns. All 56 masked working-model fits and 80 cost fits matched bit for bit. The 56 replays, 40 JKn refits and outer fit gave 97 status matches and zero coefficient shift. |
| `options.py` | All 16 combinations of engine, censoring, clusters and folds passed saved replay, deletion and scaling checks. Fast bootstrap versus materialized refits differed by at most `2.23e-16`. Longitudinal data have no baseline-strata option. Balanced baseline groups and survey design strata were tested. |
| `mutations.py`, `negative.py`, `witnesses.py` | 22 individual mutations, seven separate or combined mask witnesses and 11 additional controls caught. None survived. |
| `ruff check .`, `ruff format --check .`, `mypy` | All checks passed. 4,046 files already formatted. No issues in 412 source files. |
| `tests.prose --path` on five pages, `impact.py --body-file waivers.md` | All returned zero. Docs impact passed with seven waivers and path-limited diffs. |
| `nox -s docs --no-venv --no-install` | Session failed because `myst_nb` is missing. |
| `select_tests.py`, `checks.py static`, `checks.py near` | 437 matches, 98 nearest including 14 static files. Static passed 12,109, failed 15, skipped one. The other 84 files passed 4,296, failed 12, skipped two. Two workers, `--dist loadgroup`, distinct temporary directories. |
| `checks.py failures` on BASE, `summarize.py` | Same 27 failed IDs and four absent files. No new failure. |
| `checks.py final-focus` | New tests and documentation links passed 8,565 checks. `git diff --check` passed on edited paths. |

The bit comparisons include estimates, diagnostic standard errors and intervals, available inferential standard errors, limits and p-values, plus status and support labels. `compare.py` also compares curve bytes. Its 21 equal g-computation GLM refusals (19 positive and two unweighted) are separate from successful fits. Four-fold cost fits retained their existing refusal, separate from the 80 successful one-fold controls.

## Limits and existing failures

- Bash failed to start for 13 `test_ci_scope_sites.py` cases. The hazard golden test had relative error `1.62612535e-9` on both trees.
- Missing `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz` blocked two ledger checks. Missing `replicates.parquet` under `npcausal_incremental`, `npcausal_stratified_incremental` and `ltmle` blocked five, five and one canonical comparisons respectively. All four paths had the sparse `S` marker.
- The lean size check and two Torch-dependent checks skipped. The joint stub ran. The full site build, complete study checkout, full suite, `test_method_evidence.py` and post-X353 comparison remain unchecked. No claim of recalibration or new study evidence.
