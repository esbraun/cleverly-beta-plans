# X396 and X384 build report

## Open questions

No unresolved rule question. The build is ready for review. **The production screen remains on hold.** There is no new coverage claim or change to a registered verdict.

The §4E example needs a numerical correction. On seed 4, subtracting the d and h levels gives T = 2.3105435402051242e−5 and SE .00493071. The example's 3.239233612458315e−5 and .00580 use relative ties alone. Run `python plans/rows/X396/evidence/build/seed.py` with the build on the import path. It compares both calculations with the fitted result on one and five splits. The explicit prediction tie rule resolves this discrepancy.

## Scope and departures

Both library heads are `aa07f60949df2b08d2d32ab7ac6a0d887ed4a542`. The build uses the reviewed X352 base with main merged, without X395. X338 merged after the plan and added only `msm-cumulative-bound`, a noncandidate with 44 rows (1 summary, 42 properties, 1 performance, 0 equivalence), taking 252 studies and 430,604 rows to 253 and 430,648 with the same 20 candidates and no other study changes.

- §2 eligibility follows the actual inference stamp. BASE displays conditional `estimated_weight_plugin` inference as experimental. An eligible known-design pair gets the check there. Estimated mechanisms and withheld cases keep their existing treatment.
- I extended `leverage_scaled` for one-name covariance because applying the multiplier to the complete median there disagreed with the reported variance. Joint matrix ordering is unchanged.
- I checked the historical main control using BASE with its pre-X352 split formula restored in memory. I did not run a separate historical checkout.
- The search found 347 files. I applied the requested cut to 76 nearest files plus the static tier. The full type check reached the memory limit.
- No gate, support label, study law, seed, floor or margin changed. No committed study output was written. No commit or push.

## BASE inventory and implementation

Paths in this table are relative to `src/cleverly`. BASE anchors identify the reviewed functions. Build anchors list the edits, including the places shared with X352.

| BASE functions | Build changes |
|---|---|
| `estimators/iptw.py:755–792,1109–1165,1472,1575,1713` | Kept `_specs`, `_has_known_keys`, `_inference_status`, `_solve_key`, `_retarget_detailed`, `_ht_terms` and `_residual_parts`. The new calculation uses the two observed signed loads before squaring. |
| `estimators/iptw.py:2044–2120,2324–2370` and `targets/builtin.py:708–760` | `_assemble.regime_records`, `with_records`, stratum rebuild and `_leveraged` at `iptw.py:2072,2130,2221,2424` attach scope-local records by owner and reference, including omitted levels. Updated checked and no-gap notices. Kept the natural-course and arm records, `_level_per_code` and `_difference_against_reference`. |
| `inference/_hidden.py:64–164,218–576` | `_reach` and `_cuts` at `:229–280` accept an optional absolute tolerance. Only AdaptiveIPTW prediction cuts use 1e−10. `AdaptivePopulation`, `AdaptiveRecord` and `adaptive_variance` at `:284–348` use positive weights, raw and effective probabilities, initial predictions and signed residual credit. No zeroing. Kept `_gap`, `PolicyRecord` compatibility, sharing and identity, `hidden_variance`, `_groups`, `_factor_groups`, `_factor_gaps` and `_shared_views`. |
| `inference/results.py:1121–1198,1311–1445` | `smooth_contrast` and `_difference_of_means` at `:1242,1459,1591–1630` check scope, slopes, point and curve in either order. Kept X352's scaled slopes, `policy_contrast`, `attributable`, `observed_variance` and tilt decisions. `estimators/base.py:1272` documents `contrast`. |
| `inference/influence.py:2947–3047,3236–3324` | Reasons, private fields, `__post_init__`, `_checked_difference`, `_takes_skew` and signature at `:536,2851,2995,3044,3355,4394` handle stamps, zero additions and exact cancellation. Kept `_apply_bound`, `_difference_arms`, `_mover_arms`, the .3 boundary and the several-decision gate. |
| `inference/influence.py:2977,5974,6007,6340–6397` and `inference/results.py:878,1997–2013` | `_split_variance` and `median_estimates` at `influence.py:2991,6295,6414–6474` take the median of complete split variance plus squared displacement after reconciliation. Keep the base separately, require unanimous eligible skew, preserve the flag rule and never gate twice. `results.py:893,2009` handles one-name leverage and documents `median_covariance`. `estimate_covariance` already adds before ordering. |
| `inference/influence.py:2896,3553,4217,4948` and `inference/multiplier.py:1537,1869` | `variance_source`, `_bootstrap_std_error`, `apply_leverage` at `influence.py:2920,3610,5067` and `_critical_std_error` at `multiplier.py:1547–1555` separate curve resampling from full widths. `_summary/_estimates.py:845–854` distinguishes implicit skew from X352 policy explanations. Kept `to_dict` and `median_bands` readers. |
| `inference/results.py:1107,1794,1931–1945,2795,3127` | `_input_reason` and `median_derived` at `:1120–1129,1980` retain the loss notice for subtraction of supplemented differences. Kept `as_reported`, draw restamping, `derived_bootstrap` and `attach_bootstrap`. |
| `inference/influence.py:2430,5299` and `inference/results.py:1686–1778` | `interval_reference` at `influence.py:5370–5381` transports the fitted addition once and clears pair context. Kept `_PolicyInterval.mapped`. The two existing `transform_estimate` faults remain at `results.py:1752–1756,1797–1807`. Mapping an already pooled median drops split provenance, including the new base. A second mapping applies another slope to the mapped curve. |

The shared reducer also reaches `estimators/base.py:1717`, `estimators/tmle.py:7053,7094`, `longitudinal/estimator.py:10331,17053`, `longitudinal/structural.py:2397` and `sensitivity/{_derived.py:73,missingness.py:984,positivity.py:1782}` on BASE. X352's `tests/studies/policy_ratio_interval.py:611,648–653` and its results are untouched.

Expected overlap with X395 from its plan includes `ParameterEstimate` fields and signature, skew dispatch, `median_estimates`, `interval_reference`, `AdaptiveIPTW._assemble` and `estimates_table`. The generic `smooth_contrast` builder must stay unmarked for static ratios. No X395 branch comparison was used.

## Tests and mutations

On unchanged library code, `test_flag_median`, `test_complete_split_variance`, both `test_shared_follower_difference` counts, `test_static_split_skew` and `test_direct_median_band` failed. All six now pass. Each mutation below failed its witness and was removed. The unmutated witnesses passed.

| Test under `tests/unit` | Check and failed mutations |
|---|---|
| A · `test_hidden_variance_refits.py:287,315` | `test_signed_remainder` enumerates expectation, variance and perturbed remainder. `test_reduced_keys` reconstructs both curves with varying g. Initial instead of final, omit R, double p, reverse correction and ignore second load all failed. |
| B · `test_hidden_flag.py:429`, `test_hidden_variance_refits.py:388` | `test_adaptive_prefixes` and `test_policy_replay` cover all three winning orders, ties, reversal, zero raw probability, skipped levels, absent followers, zero gap, zero weights, scaling, strata and guards. Relative-only prediction ties failed. |
| C · `test_hidden_flag.py:196,395,472`, `test_hidden_variance_refits.py:198` | Complete triples, even counts, held nodes, cancellation, mixed routes, gate boundaries, supported static skew and inversion passed. Dropping a split and gating twice failed `test_complete_split_variance`. Adding node variances failed `test_factor_and_paths`. Transforming after pooling failed `test_median_complete`. |
| D · `test_hidden_variance_refits.py:239,488` and `test_hidden_flag.py:395,472` | Direct and repeated bands, leverage, base resampling and marginal and joint covariance passed. Using the full SE for the critical value failed `test_direct_median_band`. The seed 5 critical value stayed near 2.20 with width based on SE .00361. |
| E · `test_adaptive_iptw_repeats.py:800` and `test_hidden_variance_refits.py:388` | Level subtraction preserves the check. Subtracting differences loses it with notice. Using draw zero's records or reading only `_added` failed `test_shared_follower_difference`. Reusing pre-retarget weights failed `test_policy_replay`. Stochastic T moved from 2.628790e−5 to 2.284193e−5 and back. |
| F · `test_policy_ratio_interval.py:1017` and `test_adaptive_iptw_pairing_design.py:435` | Ratio/log, PAR/PAF, mediation, signed slopes, derived inputs and tilt regressions passed. Omitting T failed `test_agreement_isolates_curve`. |

Shared tests `test_flag_median` and X352's `test_multi_decision_median` asserted the superseded omission. They now require the complete variance and preserve flag checks. `test_longitudinal_mixed_node_sites.py:42` adds the reviewed point-treatment reader. Two new assertions initially assumed identity band widths and a withheld estimated-weight status. I corrected them to check range-logit widths and the displayed conditional status.

## Comparisons and second paths

`evidence/build/compare.py` checked 228 fitted, reloaded and constructed records in separate interpreters. **220 matched BASE bit for bit** for the numeric and curve bytes and the recorded exports, summaries, statuses, support and notices. These include disjoint, clustered, missing, continuous, estimated-mechanism, constant, unbounded, MOVER, learned-mean and X352 controls. The other eight were checked separately.

- Four repeated missing-outcome PAR/PAF records matched after restoring old leverage for comparison. Actual PAR variance changed from 1.8218560393e−6 to 1.8214047805e−6 and PAF from .0008150836401 to .0008148912338. Each equals its one-name covariance. The comparison caught and I repaired a repeated PAR summary wording regression.
- Four estimated-weight differences matched on point, status and label. Both forms now take positive T on this example.

`options.py` exercised 18 configurations per form through fit, save/load, truncation sweep, retarget and resampled bootstrap point refit. These included strata, clusters, weights, missing outcomes, estimated mechanisms, in-sample and folded fits, even repeats, caps and empty followers. Both fresh [.2,.8] fits refused as expected. Frame, summary, forest and negative-control refuter checks passed. This was a selected matrix, without an exhaustive cross-product or full bootstrap distribution for every option.

## Screen and registered cells

`tests/studies/policy_difference_interval.py:16,97,111,178,195–end` and `runner-brief.md` define the laws, same-fit control, skew-only comparison, Wilson checks, paired percentile ratio and disjoint confirmation. Development root 39638972 gave 24 fits and 60 matching displayed controls, peak 245 MiB. The 1,000/3,000 Wilson cutoffs were 942/2,804, 919/2,733 and 881/2,667. No reserved key or seed was drawn.

The plan found 16 moving cells without replicate tables. The replay found the same 16. The available tables contain **98,400 subject rows** in those cells plus 32,000 separate sizing rows. Of 636 distinct matched rows, all points agreed within the planned tolerances, all limits moved against the reconstructed prior rule, 26 SEs moved and two archived misses became hits.

| Registered cells | Archived rows | Replayed | SE changes | Hit changes |
|---|---:|---:|---:|---:|
| `adaptive-iptw` PD calibration, d and s vs never, targeted and one-step | 4 × 4,400 | 12 | 2 | 0 |
| `adaptive-iptw-repeats` same four calibration cells | 4 × 6,400 | 12 | 0 | 0 |
| `adaptive-iptw-pairing` same four primary cells | 4 × 1,000 | 600 | 24 | +1 per stochastic cell |
| `longitudinal-repeated-crossfit` law D dynamic vs never, LTMLE and SDR, calibration and primary | 2 × 24,000 and 2 × 1,600 | 12 | 0 | 0 |

`tests/studies/canonical_adaptive_iptw_pairing.py:36,86,992–1004,1087` removes leverage and T only for curve agreement. The projected deterministic q99 SE factors were 1.093551 and 1.111344. Against the committed comparator on 150 pairs per form, corrected q99 relative SE gaps in targeted d/s then one-step d/s order were .000540117, .001619884, 3.056167e−9 and 2.161980e−9. All cleared .05 or .0001 as applicable. Omitting T gave .093568, .004002, .111344 and .035180, failing three cells. Reported SE and coverage retain T.

Of 66 static and regimen fits only the six law D dynamic intervals moved, by factors 1.004976–1.005632 at unchanged SE. No additional moving cell was identified. The replay counts do not establish full-archive movement or revalidate a verdict.

## Documentation and CI

Updated `docs/technical-reference/adaptive-iptw.md:213,227,397,498`, `inference.md:86,140,181,226,306`, and `method-evidence/{adaptive-iptw.md:10,adaptive-iptw-repeats.md:9,adaptive-iptw-pairing.md:4,352,repeated-cross-fitted-longitudinal.md:12}`. These include shared X352 explanations and recorded-run notes. Updated `docs/user-guide/{inference.md:271,reading-output.md:286,results-assessment.md:162}` and `tests/canonical/recorded-before.md:99,179–180,262`.

`tests/docs_map.py:349` maps both policy interval modules with one pattern because the new module is untracked. `tests/tiers.py:554` declares the existing test's study import. The CI budget is unchanged. The scoped impact check supplied waiver text for the two development pages because no tier policy or handoff changed.

## Commands and limits

Scripts and outputs are under `plans/rows/X396/evidence/build/`. Use one numerical thread, bytecode off, and the selected tree's `src` and root on the import path. `run.py` checks the import, disables the pytest cache and uses a fresh temp directory. Each test list was collected with `--collect-only -q` first. `selection.txt`, `verification.txt` and `mutate.txt` give the file list, run endings, failures and mutations.

| Command or run | Last result |
|---|---|
| `python check.py`, `python tables.py`, `python replays/inventory.py` | `BASE 253 430648 20`, `removed []`, `equivalence.csv 0`, `total 253 430648 20` |
| `python mutate.py`, `python compare.py`, `python options.py`, `python smoke.py` | 15 expected failures restored, 228 compared, 36 completed configurations, 60 matching controls |
| `python replays/replay.py 3`, `python replays/paired.py 150`, `python replays/audit.py`, `python replays/static.py`, `python count.py` | 41 and 300 fit records, 4 studies, no additional support references, 66 fits, 4 agreement passes |
| `CLEVERLY_TEST_TIER=static` with pytest | 12,386 collected, 12,368 passed, 17 failed, 1 skipped before fixes |
| Nearest pytest files outside static, eight batches | 4,228 collected, 4,223 passed and 5 failed before fixes. Joint memory guard skipped at collection without torch |
| BASE failures only, then affected build files and ledger | 18 failed and 2 passed on BASE. Final build reruns 216 passed and 634 passed |
| `ruff check`, `ruff format --check`, scoped `git diff --check`, `python impact.py` | All checks passed, 3,211 already formatted, clean diff, PASS |
| `python typecheck.py`, then `--follow-imports=skip` on seven edited library files | Full mypy reached 700 MiB. Scoped runs gave the same 20 diagnostics in six files on both trees after removing line numbers |
| `python tools/plans_check.py` inside plans | 0 errors, 5 warnings for unavailable archive commits |

The two existing failures unique to the build were the docs map and reviewed reader list. Both passed after repair. The remaining 18 reproduced on BASE. Bash failed to start in 13 `test_ci_scope_sites.py` cases. Two `test_red_cell_ledger.py` cases and one `test_band_scale.py` case need absent study data. `test_package_metadata.py::test_runtime_version_matches_distribution_metadata` and `test_refute_checkpoint.py::test_w1_a_stop_and_resume_in_fresh_processes_equal_the_call` need an installed package. All 86 collected `test_plotting_diagnostics.py` cases passed here. Installed-package verification remains for CI.

The lean-checkout size test skipped. Sphinx lacked `myst_nb`. Prose checks reported length advisories. The support audit reused the archived retries and left two G65 fits, G68 and T16.dose_logit unread. One large replay briefly reached about 715 MiB. I did not run the whole suite, the full registered gates and floors, a new reference-language run, or the production screen. Frozen X413 readings are still needed for silent-fit assessment.
