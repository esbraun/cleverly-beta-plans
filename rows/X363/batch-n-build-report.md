# Batch N build on 7a2fd5a9

## Open points

The static tier still has the 15 known failures. All 13 in test_ci_scope_sites.py use the unavailable Bash
environment. Both in test_red_cell_ledger.py need continuous_time_longitudinal/longitudinal-rows.csv.gz,
absent from this lean checkout. Only those 15 test IDs ran on base and all 15 failed there too. No new
failure remains. The existing test_lean_checkout.py skip measures files absent from this checkout. No
exemption or skip was added.

All five rows are included. No fitting rule, public option, seed, support threshold, gate, study design or
recorded result changed. The work is uncommitted. The five patches in tmp/rows are X363.patch, X365.patch,
X368.patch, X377.patch and X378.patch, in that order. The two edits to longitudinal-plans.md have separate
hunks against successive versions. verify.py applied the patches in memory to base and checked the
resulting bytes and full changed-file list against tmle, including the new test helper. All 29 files
matched.

## Evidence common to the rows

run.py started fresh Python 3.13 processes with the selected checkout's src and root first on PYTHONPATH,
one native thread per numerical library and a fixed hash seed. check.py asserted the path of cleverly
before the comparisons. snap.py compared ordered values recursively, with floating-point bits, array
dtypes, shapes and byte digests, and frame indices, columns, dtypes and missing masks. A one-bit change to
1.0 differed. The fit comparisons included retained draws, seeds, curves, variance records, intervals,
bands, diagnostics and failures where present. Save and load used each checkout's own current format. No
pickle bytes were compared.

The comparisons omit creation time, the new restoration map and nested ParameterEstimate support, checked
separately in X363. They retain the support of levels and contrasts. They compare estimator settings where
exposed and use type names for opaque objects. They cannot establish equality of arbitrary private
callback state. Only the selected fixtures were compared. No study runs, artifact regeneration, full
suite, broad fast run, Sphinx build or cross-version loads. The two edited pages went through tests.prose.
The advice did not identify a sentence to change in the edits.

## X363

The longitudinal history check now updates the support of each named copy from its own level. A copy with
an independent experimental reason keeps it and receives the sparse note where needed. Draws follow the
levels that took report support. The original nested records are saved by contrast and side for
restoration before replay. The single-repeat replay finishes the level support at the fitted bound before
it labels the copies. The global carry rule and median construction are unchanged. The component and
sparse-history docstrings describe this behavior.

- The G13.in_sample control in check.py found eight mismatches among 16 copies in the original report and
  eight in its draw. test_each_cause_and_history_labels_its_own_copy checks the two causes, both labels,
  the copy's frame and unchanged parent frame. It lives in test_ltmle_bootstrap.py because that module
  already uses study fixtures. This avoids changing the tier lists. test_arm_leverage_compositions.py
  covers one sparse side and a separate experimental reason.
- test_a_replay_takes_the_sparse_history_label_of_its_own_bound checks the 19 versus 27 effective-row
  crossing both ways, at both fitted bounds and after load. The two ordered copies are required on a
  single repeat, including the F44 evidence on the already experimental level. The repeated median stays
  component-free. test_draw_components_follow_and_release_the_report captures each draw before carry,
  compares both sides and restores the original records after load too. The n=500 control runs with the
  installed floor and with the plan's temporary test-only floor of 100.
- The numerical records in b363.log and t363.log match for G13, both bounds at one and two repeats, the
  dense fit and the carry witness. bex.log and tex.log match on the weighted cluster jackknife, JK1 survey
  refit, paired-PSU BRR strata, censored bootstrap and the known-mechanism two- and three-level LTMLE and
  SDR frequency and materialized fits. test_bootstrap_fast_path.py compares the two algorithms at the
  library's existing tolerance. Each algorithm separately matched its own baseline bitwise. Frequency
  draws only return numbers. The bootstrap, cluster and survey tests check the retained copies. The
  stratified repeats check both folds. Baseline strata are unavailable for LongitudinalData. Missing
  follow-up is represented by censoring.
- fault.py and mut363.log record six failures. Suppressing propagation broke G13. Taking the parent's
  record on both sides broke the dense side. Blanket replacement erased the independent reason.
  Suppressing replay propagation and retaining the fitted stamp each broke the cross-bound copy
  comparison. Disabling restoration broke the lifted-floor draw comparison. The first fixture checks were
  corrected to read the support column directly and to construct the independent reason below the width
  layer.

## X365

Tests only. The original fallback already handles mixed refit records. The event-free test now shares its
frame builder. The cumulative-omission test checks a withheld and a shown risk, a restricted mean with a
nonzero coefficient on the withheld risk, the restricted difference, refused intervals and positive finite
diagnostic errors. Two shown treated risks must retain a joint covariance on each boundary fit. The
original ratio check remains.

- d365.py and derived.py cover truncation, a constant node under isotonic projection and a supplemented
  out-of-range risk, each with 25 cluster deletions and 25 JK1 replicate columns. All twelve mean and
  contrast diagnostics returned with intervals withheld. The fits, derived contrasts and load round trips
  agreed in bd365.log, td365.log, bd.log and td.log. The withheld risk in the truncation contrast is
  always at time 2, with always at time 1 shown.
- fault365.py bypassed the fallback during construction and separately after fitting. Each route raised
  CapabilityError first on the mixed mean, then on the mixed contrast in the separate run. Dropping all
  records broke the shown pair on both routes. See f365.log. The existing reads_refits rule and
  out-of-range exception remain in place.
- The JK1 design supplies weights and the jackknife supplies clusters. BRR stratification is covered by
  the shared categorical control in extra.py. These refit variance routes refuse truncation replay.
  test_a_replayed_restricted_mean_drops_the_sparse_reason_of_the_fit checks admitted replay. A frequency
  draw has no joint refit records. Censored follow-up and failed survey records have separate controls in
  X363. There is no separate baseline-stratum branch or new fitted calculation here.

## X368

configuration_json in replication.py writes sets and immutable sets as sorted arrays, including nested
fields. Other unsupported objects raise TypeError. Only the configuration writes changed in the five
properties modules. The encoder documents separate outputs and checkpoint roots for each generation.

- The five design tests compare the pre-encoding trial mappings, readings and rejection flags with every
  row. T1, L1, PJ1, I2-F on the smoke stream and continuous survival size at trial zero wrote 7, 5, 2, 17
  and 16 rows. Each continuous-survival reading uses its own estimand and law. The isolated small fit
  checks the law and model set too.
- The original writers cannot produce these strings. d368.py gave only the original writer module an
  in-memory JSON adapter with sorted set representation. All row payloads agreed bitwise in b368.log and
  t368.log. The comparison therefore uses the inputs with the planned representation. The shared test
  helper checks separate synthetic batches with and without the field, all cell keys, event extrema,
  law-specific shares, sparse variation and excluded partner rows. Mixed generations and a changed fixed
  axis raise RuntimeError. Five manifest checks passed. No committed study file was edited.
- fault368.py restored plain dumps at each writer, causing five TypeErrors, using the isolated
  continuous-survival witness for the fifth. String conversion and field deletion failed decoded equality.
  Ignoring the field and pooling by keeping only one row per cell broke the batch checks. See f368.log.
  Sets of either type, insertion order, empty sets, nested keys and an unsupported object are covered.
- Fitting, resampling, load and replay are unchanged. Design fields pass through as part of the mapping.
  The writer has no separate branch for weights, strata, clusters or missing outcomes. No historical run
  was resumed or pooled. The complete continuous-survival trial accounts for most of the design-test
  runtime.

## X377

_mixed_factor now enumerates the fitted columns from all uncensored, event-free rows at risk, in component
order. Positive weight is still required for the rows contributing to the moments. The column-count
assertion and the classifier and single-cell omissions remain. Both the technical reference and the
existing user-guide condition on mixed visits were corrected.

- test_mixed_ratios_keep_a_weightless_cell independently divides the stored numerator by the observed
  column on every included row and checks natural ratio one and a nontrivial shift before and after load.
  Both engines cover two cells and a weightless middle cell of three with clustered unequal weights.
  test_only_at_risk_tuples_define_mixed_columns adds two flags, censoring and missing outcomes. The
  zero-filled tuple occurs only off risk. test_calibration_keeps_fitted_columns_but_only_positive_rows
  inspects the indicators, score columns, weights and expected sums entering the member calculation. The
  dot product of arrays with different strides initially differed by one bit. The test now sums
  elementwise products on both sides and still checks arrays exactly.
- d377.py compared both engines on the original last-cell witnesses, weighted clusters and full bootstrap.
  Fit records, mechanism arrays, draws, loaded fits and supported truncation curves matched. The original
  three-cell reader raised before it produced a table. Both repaired readers return all three columns.
  Where tables existed, b377.log and t377.log compare the other visit, all row masks and balance
  functions. members.py compares the other calibration members with statistics off and on, including the
  cumulative omissions, and the weighted history report in bm.log and tm.log.
- balance.py compared 48 point calls on the frozen fixtures, the frozen longitudinal table, six over-time
  controls including held, discrete, repeated and dose fits, and ordinary mixed density, classifier and
  one-cell fits. balbase.log and baltmle.log agree. These direct fixture comparisons include matching
  refusals. The point test modules did not run. The comparison covers only these fixtures.
- fault377.py restored the weight filter, losing the two-cell factor and raising on three cells. Reversing
  columns broke the rowwise checks. Counting all rows added a fourth tuple. Admitting zero weights into
  calibration gave 600 rows instead of 331 on the three-cell witness. Each failed for both engines in
  f377.log.
- Mixed nodes take full bootstrap. ref377.py and survey377.py checked the refit boundaries. LTMLE refuses
  the continuous density nuisance for jackknife and survey refits. SDR has no jackknife option and refuses
  survey refits. Paired PSU strata were supplied through the survey container. Baseline strata do not
  apply. No policy is reevaluated by the fix.

## X378

Only _check_tuned_declarations, test_fitted_policy.py and longitudinal-plans.md changed for this row. The
check collects the names used by resolution and compares them after the existing declaration validations.
DataError identifies the two positions, raw names and final name. The only longitudinal suffix is `, fold
average`. A population target keeps its raw name. No point, working-model, reference, fold or claim-name
logic changed.

- Both orders, preview and fit, and both estimators cover fitted policies, quantile caps, learner-backed
  caps, joint components, static regimens and population partners with weights and clusters. The sentinels
  fail on policy fitting, tuning or nuisance training. A censored near miss with an explicit reference
  preserves both names and balance rows after load. Existing one-fold, invalid-source, outcome,
  mixed-target, mass, repeat, bootstrap and working-model checks retain their refusals.
- d378.py measured ten valid fits, including population bootstrap, and their previews, callback inputs,
  tuner outputs, maps, seeds, fitted values, balance and replay. breplay.log and treplay.log match.
  Uncensored dose fits sweep ratio trim. The censored panel uses cumulative bounds. Loading and replay did
  not repeat fitting calls. extra.py and sdr.py cover a categorical LTMLE cluster jackknife, stratified
  BRR on both engines and collision refusals. Survey refits refuse the cross-fitted target or SDR
  recursion. Fold targets exclude bootstrap and repeats. Frequency resampling cannot fit these policies.
- fault378.py dropped the suffix, which let preview through or reached training on fit. Moving the check
  after resolution hit the policy and learner-backed tuner sentinels. Skipping a later static declaration
  hit the sentinel too. See f378.log. All faults were in fresh processes or temporary patches. None remain
  in the worktree. Point suffixes and projection aliases were excluded by the opening decision.

## Targeted tests

The 152 targeted passes count distinct cases after corrections. Repeated cases are counted once. Names in
this table omit test_ and .py. All are under tests/unit.

| File | Passed |
| --- | ---: |
| arm_leverage_compositions | 2 |
| longitudinal_truncation_refit | 7 |
| ltmle_bootstrap | 2 |
| bootstrap_fast_path | 6 |
| cluster_jackknife | 1 |
| replicate_weights_longitudinal | 4 |
| cumulative_bound_omission | 6 |
| event_free_node | 3 |
| refuter_calibration_point_design | 2 |
| refuter_calibration_longitudinal_design | 1 |
| refuter_calibration_band_design | 1 |
| refuter_sampled_design | 1 |
| refuter_calibration_continuous_survival_design | 2 |
| study_provenance | 5 |
| learner_assessment_longitudinal | 9 |
| weight_calibration_longitudinal | 4 |
| longitudinal_mixed_node | 4 |
| fitted_policy | 79 |
| mtp_tuned_caps | 8 |
| longitudinal_memory_guard | 3 |
| longitudinal_memory_guard_joint | 1 |
| longitudinal_memory_guard_pooled | 1 |

The targeted logs are x363.log, fix363.log, moved.log, x365.log, x368.log, x377.log, fix377.log, x378.log
and checks.log. Initial failures in newly added tests were corrected and rerun. Those new tests do not
exist in base. The original failures were reproduced with the paired fixture probes. No existing test was
disabled.

## Static tier and tools

CLEVERLY_TEST_TIER=static ran once on tests/unit, with 12,031 passes, 15 failures and one skip. See
static.log and basefail.log. Ruff check passed and Ruff format --check reported 4,017 files formatted.
Mypy passed (no issues found in 411 source files). See ruff.log, format.log and mypy.log.

| Static test file | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| test_assessment_cache_sites.py | 3 | 0 | 0 |
| test_beta_quantile_sites.py | 1 | 0 | 0 |
| test_canonical_line_endings.py | 1566 | 0 | 0 |
| test_canonical_runner_parity.py | 395 | 0 | 0 |
| test_ci_scope_sites.py | 8 | 13 | 0 |
| test_cluster_centring_sites.py | 17 | 0 | 0 |
| test_design_width_longitudinal_sites.py | 1 | 0 | 0 |
| test_docs_impact.py | 30 | 0 | 0 |
| test_docs_map.py | 14 | 0 | 0 |
| test_documentation_capability_map.py | 3 | 0 | 0 |
| test_documentation_examples.py | 42 | 0 | 0 |
| test_documentation_links.py | 8460 | 0 | 0 |
| test_documentation_prose.py | 21 | 0 | 0 |
| test_documentation_settings.py | 15 | 0 | 0 |
| test_examples_navigation.py | 8 | 0 | 0 |
| test_few_cluster_reference_sites.py | 3 | 0 | 0 |
| test_fit_warnings_sites.py | 2 | 0 | 0 |
| test_harness_drift.py | 10 | 0 | 0 |
| test_harness_failures.py | 536 | 0 | 0 |
| test_keep_learners_sites.py | 4 | 0 | 0 |
| test_lean_checkout.py | 7 | 0 | 1 |
| test_learned_rule_fold_covariance_sites.py | 2 | 0 | 0 |
| test_longitudinal_mixed_node_sites.py | 2 | 0 | 0 |
| test_method_evidence_pages.py | 26 | 0 | 0 |
| test_oracle_independence.py | 45 | 0 | 0 |
| test_planned_fits_sites.py | 1 | 0 | 0 |
| test_plugin_stack_sites.py | 2 | 0 | 0 |
| test_recorded_before.py | 577 | 0 | 0 |
| test_red_cell_ledger.py | 83 | 2 | 0 |
| test_refusal_test_names.py | 2 | 0 | 0 |
| test_render_for_reader_review.py | 20 | 0 | 0 |
| test_reruns_pending.py | 17 | 0 | 0 |
| test_roadmap_layout.py | 15 | 0 | 0 |
| test_sharding.py | 18 | 0 | 0 |
| test_skew_interval_sites.py | 2 | 0 | 0 |
| test_small_sample_scale_sites.py | 2 | 0 | 0 |
| test_study_seed_roots.py | 30 | 0 | 0 |
| test_support_registry_layout.py | 32 | 0 | 0 |
| test_test_tiers.py | 5 | 0 | 0 |
| test_user_guide_navigation.py | 4 | 0 | 0 |
