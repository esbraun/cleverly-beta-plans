# X334 flag build · revision 19

## Open questions and routes outside the table

**No unresolved decision about the flag.** One earlier reporting issue needs review. Should §3 item 6’s `influence_curve_std_err` always report the curve SE? On the policy-weighted pricing fit with a supplement, `inference/influence.py:3965–3976` at 5207cf1 overwrites it with the square root of the reported variance. The field reads 0.0219394017 while the curve SE is 0.0159107163. I left item 6 unchanged. Reproduce from the library root with the evidence directory on the script path.

```python
from options import policy
policy()
```

Equivalently run `python ../plans/rows/X334/evidence/flag-build/options.py policy`. The flag correctly uses the reported variance. I found no other concrete mismatch in items 1–6. The bootstrap note names both supplements but still describes a node with one value, which can be misleading for a policy difference.

Item 7’s general sentence covers these routes without a separate table row.

| Route | Treatment |
|---|---|
| Sparse history on replay, component restoration, replicate and jackknife updates | Carry ordinary reasons, including each arm’s own sparse history. Rebuild the contrast flag from the current records. |
| Working-model rows, unseen histories and status precedence | Withholding wins. Keep the ordinary status and allow a missing support record on a withheld row. |
| Learned split means and bootstrap refits | Combine ordinary records. Decide once on the mean. Studentize with the curve SE. Keep the diagnostic note for an applied supplement. |
| Saved results and exact replay comparisons | Preserve both records, T and the applied amount. A saved fit reloads its original decision. |
| Summaries, tables, plots, assessment, refutation and coverage | Show combined support wherever support is shown. Read the estimate’s interval or test. These readers make no new decision. |

**Result:** all three paired runs had identical failure and error IDs. The focused rerun passed 531 tests. The first 200 hazard replicates gave 61.5% and 42.0%, below the longer pilot’s rounded 63% and 44%.

## Scope and departures

Built step 3 in `tmle` on `codex/x334`. The comparison tree was `base` at `5207cf10029d9211241de3f8bcbcc553cc50146c`. No commit, push, network access, study declaration, committed cell, ratio work or widening of repeated medians. No threshold, law, seed, gate or floor changed.

- No statistical departure from item 7. The ordinary record lives behind displayed support. A median or derived estimate retains its own reason. With several decisions, the fit adds the net bound only above `1.3 × (1 + 1e-9)` on the SE scale, or for positive T with nonpositive V. Held identities do not count. One decision and separable effects keep the previous rule.
- I supplied release text in [changelog.md](evidence/flag-build/changelog.md). The repository uses release notes and has no tracked changelog. Study pages, method evidence and “Recorded before” await the second run.
- The static command explicitly excluded `test_method_evidence.py` as requested. The docs checker’s Git diffs were path-restricted to exclude canonical data. I tested proposed waivers locally and made no PR edit.

## Pre-edit inventory

The [full function-by-function table](evidence/flag-build/inventory.md) gives file, access lines and governing row, including indirect calls and same-name search hits. It uses the starting tree under `src/cleverly`. The table below groups the flag paths. Numbers are definition or access lines. `L` means `longitudinal/estimator.py`, `I` means `inference/influence.py` and `R` means `inference/results.py`.

| Item 7 row | Functions and locations |
|---|---|
| Replace and replay | I:2832 `__post_init__`, 4758 `with_components`. L:6216 `_regimen_record`, 16106 `_refit_bound`, 16156 `_replayed_history_labels`, 16194 `_curve_estimates`, 16222 `_with_support_of`, 16241 `taken`, 16261 `_exact_replay_equal`, 16289 `_fitted_replay_matches`. `_support.py:6719 replay_support`. |
| Derived | R:1231 `smooth_contrast`, 1235 `support_at`, 1408 `_derived_support`, 1429 `_difference_of_means`, 1586 `transform_estimate`, 2549 `derived_bootstrap`. L:3483 `_qualify_restricted`, 12129 `with_restricted`. |
| Repeated derived | R:1764 `median_derived`. L:2939 `contrast`, 3591 `_linear`. Read flags on input medians. |
| Median | I:5781 `with_precedent_status`, 5794 `_record_of`, 5846 `restamp_parameter_statuses`, 5872 `_one_reference_kind`, 6031/6105 `median_estimates`. |
| Splits under report | I:1543 `carry_support`. R:1653 `as_reported`, 1669 `_with_fewest_rows_support`. L:2285 `_component_support`, 2295 `updated`, 2328 `_following_report`, 2344 `_own_estimates`, 2811 `_draw_estimates`. `interventions/learned.py:1880 _split_support` combines ordinary records for the mean. |
| Bands | `_support.py:6970 band_support`. `inference/multiplier.py` 963 `simultaneous_bands`, 1163 `_sidak_bands`, 1295 `_replicate_bands`, 1427 `_t_bands`, 1522 `_band_std_error`, 1864 `median_bands`. L:11695 `_attach_bootstrap`, 12721 `_bands`. `study.py` 4435 `_narrow_bands`, 4496 `_narrow_bootstrap_band`. |
| Later checks | `_support.py` 335 `with_width`, 6295 `experimental_for`, 6390 `qualify_target`. L:3226 `_targets`, 5558 `sparse_history_labels`, 5585 `with_target_check`, 5727 `labelled`, 5760 `with_bootstrap_target_check`, 7725 `_msm_estimates`. `estimators/_arm_leverage.py` 1260 `with_sparse_note`, 1384 `label_sparse_rows`. |
| General status and variance updates | `inference/unseen_history.py` 248 `with_unseen`, 276 `with_status_of`. `inference/cluster_jackknife.py:838 with_jackknife`. `inference/replicate.py` 890 `with_linearized`, 986 `replicate_estimates`, 1132 `with_refit`. Fast paths at L:12304 and `estimators/tmle.py:12438`. |
| Save and display | `estimators/serialize.py` 118/195 `_write/_read`, 251/289 `save/load`, 322/347 `dumps/loads`. `_summary/_estimates.py` 186 `additional_support_reason`, 214 `plain_status_reason`, 342 `_band_reason`, 541 `experimental_reason_lines`, 614–802 `estimates_table`. I:3940 `to_dict`, 4131 `support_notes`. |
| Plots and checks of the fit | `plotting/_core.py:1830 estimate_interval`, `plotting/_curves.py:153 _support_notes`, 178 `_band_note`. L:3780 `assess`. `assessment.py` 5424 `_support_item`, 5465 `_experimental_note`. `validation/refute.py` 5785 `_z_clause`, 6538 `refute`, 7676 `_refute_fit`. `validation/simulation.py` 546 `summarize_replications`, 998 `run_replication`. |

**All original `_added` sites** use the applied part. The bound-end row inherits it. No public output exposes the unused T.

| File | Lines and functions |
|---|---|
| I | 2733 declaration, 2832 constructor write, 585 `bootstrap_diagnostic_reason`, 632 `bootstrap_line`, 2787 `variance_source`, 3196 `_default_std_error`, 3322 `_bootstrap_std_error`, 3335 `_plugin_std_error`, 3716 `curve_std_error`, 3973/3976 `to_dict`, 5042 `interval_reference`. |
| R | 868 `estimate_covariance`, 2920/2925 `attach_bootstrap.summary`. |
| `inference/multiplier.py` | 1547 `_critical_std_error`. |

## Files changed

- Under `src/cleverly` — `_support.py`, `_summary/_estimates.py`, `estimators/_arm_leverage.py`, `interventions/learned.py`, `longitudinal/estimator.py`, `study.py` and `inference/{_hidden,cluster_jackknife,delta,influence,multiplier,replicate,results,unseen_history}.py`.
- `tests/tiers.py` registers the new `tests/unit/test_hidden_flag.py` with the existing every-interpreter tests that import study fixtures.
- Shared tests under `tests/unit` — `test_riesz_hidden_variance.py`, `test_hidden_variance_refits.py` and `test_ipsi_e2e.py` keep the original 400-row low-factor case and exercise the applied part on its first 120 rows. `test_repeated_outcome_container.py` keeps the full panel and adds a positive case on its first 150 rows. `test_measured_targets.py` and `test_hazard_time_varying_multinode_study_design.py` check the full original ordinary set plus the exact G29/G63 flagged names, reasons and additions. No blanket permission for label changes.
- `docs/{references,roadmap}.md`, `docs/technical-reference/{collaborative-tmle,cv-tmle,index,inference,longitudinal-tmle,point-treatment-tmle,validation-methods}.md` and `docs/user-guide/{inference,learned-rules,longitudinal-estimators,longitudinal,policies,reading-output,results-assessment,sensitivity,survival-competing-events,survival-fitting,survival}.md`.
- Both inference pages give the six limits, including failure on fresh laws, the two failure patterns, selection and one-sided risk, lack of flagged coverage, frequent flags and the jump near 1.3, and long unflagged one-decision intervals. Both warn that a repeated median can be far too short.
- [Scripts, inventories, manifests, logs and pilot rows](evidence/flag-build/) and [this report](build-report-flag.md) are under `plans/rows/X334`.

## T14 and mutations

All 12 T14 tests passed. They cover the hand bound, factors at 1.3 and relative offsets 5e−10 and 2e−9, zero V, held and separable records, two decisions with only one gap, reported variance, subtraction of a node supplement, mean and median splits, withheld status, conflicting ordinary reasons, derived results, bound ends, 99% intervals, both replay directions, saving, band membership and narrowing, and equality without the check.

[Mutation transcript](evidence/flag-build/mut05.log) — each change ran in memory, failed, was removed, and passed on restoration.

| Mutation | Failing test and observation |
|---|---|
| Compare T/V with F | `test_flag_limit` lost the required addition |
| Use curve V | `test_flag_reported_variance` flagged the 1.2 reported factor |
| Flag one decision | `test_flag_one_decision` lost its unconditional T |
| Drop label | `test_flag_limit` lost experimental support |
| Keep label and drop T | `test_flag_limit` lost the addition |
| Decide again at an end | `test_flag_end` got the wrong variance |
| Count held identities | `test_flag_one_decision` counted more than one |
| Carry replay reason | `test_flag_replay` retained stale support |
| Combine displayed supports | `test_flag_median` raised on unequal flags |
| Copy median flag down | `test_flag_median` changed the low split |

## Numerical checks

**Bit comparisons.** [compare.py](evidence/flag-build/compare.py) checked 195 estimate records, including splits, medians, survival and replays. Zero point or curve byte differences. All original estimate fields, intervals and dictionary values agreed on 42 G49 separable, 15 G63 held and 15 G31 survival records. Ten multi-decision records with positive unused T matched the baseline with its addition removed. Disabling the calculation on the build changed only `_hidden`. [whole.py](evidence/flag-build/whole.py) independently refit the 400-row sample both ways and compared 24 result fields, visiting 309 distinct pairs with zero other differences. These are fixture comparisons, not an exhaustive proof over all possible data.

| Pilot | Flagged | Coverage | Mean reported SE / bare SE per fit |
|---|---:|---:|---:|
| half_hidden | 319/738 = .432249 | 1.000 | — |
| none_hidden | 275/1,000 = .275 | .975 | — |
| multinode_rule, first 200 | 123/200 = .615 | .995 | 1.379421 |
| multinode_policy, first 200 | 84/200 = .420 | .980 | 1.243872 |

The first 400 hidden-cell draws gave .410 and .305. Continuing the same streams reproduced the requested shares. Unflagged coverage was 1.000 and .966897. The hazard draws used root 3340016, replicates 0–199. The plan’s 63% and 44% use 1,130 fits. The first 200 approximate the 1.39 and 1.24 pilot factors. Ratios of mean SEs were 1.356919 and 1.215583.

**Repeated fit, seed 73103.** Policy factors 1.217488 and 1.346955 gave an unflagged median −.33793333, CI [−.36069356, −.31517311]. Rule factors 1.243394 and 1.446715 gave a flagged median −.29997780, CI [−.34443348, −.25552213]. Neither added variance. Doubling the latter through `result.contrast()` returned −.59995561, experimental with its own no-addition reason.

**Options and second paths.** [Option log](evidence/flag-build/opt02.log) and [display checks](evidence/flag-build/surf03.log) cover same-version saves, 99% reads, fitted and changed bounds, fast refits and bands where available. An unflagged estimate can still have an unrelated experimental reason.

| Case | V | Net T | Flag | Fast SE | Engine / bootstrap critical values |
|---|---:|---:|---|---:|---|
| 120-row prefix | .000319793 | .000338613 | yes | .0178827 | 2.26268 / 2.53209 |
| 400 rows, 82 missing outcomes | .000107837 | .000008160 | no | .0103845 | 2.30915 / 2.09100 |
| Observation weights | .000105238 | .000003485 | no | .0102586 | 2.31377 / 2.28818 |
| Clusters | .000098583 | 0 | no | .0099289 | 2.30366 / 2.75897 |
| 800 rows | .000050324 | 0 | no | .0070940 | 2.30474 / 2.27806 |
| Baseline stratum contrast | .002434042 | 0 | no | .0506423 for the level | 2.61284 / unavailable |
| Policy-weighted pricing | .000481337 | .000517474 | yes | unavailable | unavailable |

The stratum level was .39649989 on fast and retargeted paths. Pricing stayed flagged at .05, with 99% CI [.065673, .220388]. The 120-row 99% CI was [−.004236, .135446]. Five of 30 hazard replay comparisons crossed the cutoff. Seed 86204 moved from 1.368581 to 1.295941 and back on return. Flag text appeared in the flagged summary, assessment note, plot interval, row and table only. Both subset refutations returned one test with no verdict.

## Commands and last lines

Used the supplied Python 3.13 environment with bytecode disabled, the selected tree’s absolute `src` and root first on `PYTHONPATH`, and verified `cleverly.__file__`. Each pytest run used its own temporary directory. [checks.py](evidence/flag-build/checks.py) and [more.py](evidence/flag-build/more.py) searched names and routes, including memory guards and reviewed functions. The [441-file](evidence/flag-build/selection.txt) and [378-file](evidence/flag-build/extra.txt) lists are disjoint. Counts across tiers overlap.

| Command or harness | Baseline last result | Build last result |
|---|---|---|
| `CLEVERLY_TEST_TIER=static pytest -q -n 4 --dist loadgroup tests/unit --ignore=tests/unit/test_method_evidence.py` | 15 failed, 12,109 passed, 1 skipped in 202.45s | 15 failed, 12,111 passed, 1 skipped in 181.44s |
| `python checks.py selected <run>` | 82 failed, 26,434 passed, 57 skipped, 3 xfailed, 34,611 warnings, 19 errors in 5313.80s | 82 failed, 26,437 passed, 57 skipped, 3 xfailed, 37,131 warnings, 19 errors in 5690.53s |
| `python checks.py extra <run>` | 356 failed, 22,355 passed, 29 skipped, 66,276 warnings, 16 errors in 4866.91s | 356 failed, 22,355 passed, 29 skipped, 64,375 warnings, 16 errors in 4715.84s |
| `ruff check .` | All checks passed! | All checks passed! |
| `ruff format --check .` | 4043 files already formatted | 4044 files already formatted |
| `python -m mypy` | Success, 413 source files | Success, 413 source files |

- `pytest -q` on T1–T14 and adjacent regressions ended with 237 passed, 449 warnings. Including the three files behind six initial new failures gave 531 passed, 461 warnings in 302.01s. I fixed the absent-support constructor case and the five label expectations described above, then reran the 441 files and static tier.
- `python pairs.py` ended with [All failure and error IDs agree](evidence/flag-build/pairs.log). The companion `.failures` files give every ID.
- `python mutations.py` ended with `restored PASS test_flag_median`. `python compare.py` ended with `estimates 195` on both trees. `python whole.py` ended with `differences except _hidden 0 []`.
- `python pilots.py replay/15 hazard/200 half_a/400 none_a/400` ended with none_a .305 over 400. `python complete_pilots.py` ended with `none_a 1000 275 0.275 0.975 0.9668965517241379`.
- `python options.py` ended with `99% 0.06567268559353352 0.22038838486194032`. `python surfaces.py` ended with `derived experimental`. `python refutation.py` ended with `1 test, no pass or fail`.
- `git diff --check` scoped to source, docs and changed test paths produced no findings. `python -m tests.prose --path` on each edited page gave the same paragraph findings as baseline after wrapping fixes.

### Failures separated by cause

- **Missing study data.** The checkout reported 15,150 absent files. The [static](evidence/flag-build/bs02-diagnostics.md), [selected](evidence/flag-build/br02-diagnostics.md) and [extra](evidence/flag-build/be03-diagnostics.md) tables separate direct missing-artifact failures, including two red-ledger cases. The selected run had 87 file errors, five explicit lean-checkout refusals and one missing-file assertion. The extra run had 139 file errors, 215 explicit refusals and two missing-file assertions.
- **Other baseline failures.** Thirteen Bash refusals recur in static and extra. The hazard walk golden comparison also fails on baseline. Other shared failures include the canonical LTMLE audit verdict, hazard MSM calibration and empty label data, longitudinal and replicate pilot declarations, and two empty SNMM concatenations. I did not infer a missing-file cause solely from an assertion mismatch.

## Documentation impact and remaining limits

`python -m tests.docs_impact --worktree` ended with [FAIL](evidence/flag-build/docs05.log). With [the proposed PR 1361 body lines](evidence/flag-build/waivers.md) passed through `--body-file`, it ended with [PASS](evidence/flag-build/waived05.log). Six pages still require waivers, all under `docs/`.

| Page | Reason |
|---|---|
| `development/pull-requests.md` | Adding a test to an existing tier changes no PR procedure. |
| `development/testing-strategy.md` | Tier definitions and scheduling are unchanged. |
| `technical-reference/replicate-weights.md` | Copying ordinary support changes no weight design, calibration or variance formula. |
| `user-guide/data-design.md` | Band narrowing changes no input roles or preparation. |
| `user-guide/estimands.md` | Targets and identification are unchanged. |
| `user-guide/longitudinal-plans.md` | The declarations and value of a single learned plan are unchanged. This page does not specify inference for two plans. |

The checker also named these advisory pages. No waivers are needed for them.

- API pages `estimands`, `interventions`, `results-assessment`, `sensitivity-validation`, `study-design` use the existing interfaces and generated documentation.
- Example notebooks `cross-fitting`, `discharge-to-readmission`, `interventions`, `longitudinal-survival`, `point-treatment-tmle`, `sampling-weights`, `separable-effects`, `sequential-pricing`, `survey-nonresponse`, `treatment-rules`, `two-decision-rules`, `weekly-outcomes` retain their fit calls. I did not regenerate notebook output.
- `getting-started/quickstart.md` and `workflow.md` retain the same workflow. `technical-reference/scope-and-refusals.md` gains no new refusal. `user-guide/assessment.md` and `user-guide/settings.md` gain no new control. I updated `technical-reference/validation-methods.md`, `user-guide/inference.md` and `user-guide/reading-output.md`.

**Unchecked or unavailable.** Offline Sphinx stopped at `No module named 'myst_nb'`. The existing policy-weighted fit refuses bootstrap and simultaneous bands. Baseline strata were exercised on the point path. Clustered contrasts do not take the eligible skew rule. The complete suite, missing evidence, study reruns and X384 median widening remain outside this run.