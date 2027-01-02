# X414 Retire the support registry without losing evidence
Rev 2, 2027-01-01

**Wait for X413 to merge.** Answer 7 clears the 117 point floors. Only the longitudinal floor cut waits for X418. [Google paired replay](runner-brief-replay.md) follows the build. No X414 study.

## 0. Sources read

Library 4faa773c80325bf8725ae1c7e796cf79ff622021 (BASE), CLAUDE.md, architecture-invariants, roadmap and development guides on checks and studies. Paths below start in src/cleverly, tests/unit or tests/studies. Plans bba0bdbc, X414 scope and guide/{cautions,science,early-challenge,studies,step-prompts}. Review and probes at def8b6c8, X413 build-answers-3 §§5–8 and updated X414 finding 3 and X418 review at 5e07979ce govern the handoff. Rebase with X413 repair d78172a3 (fitted chances, final SE, worst score and arm union), X385 hazard masks and restored levels, X396 adaptive variance and contrasts. Archived scopes and X396 plan unavailable.

## 1. Scope and handoff

Require X413 caution display, count and leak checks first. estimates_table, ParameterEstimate exports and repr, both CV reports, nested results, bootstrap, study.available_methods, plots, assessment and summarize_replications must map all eight shown statuses to influence_curve. Preserve all 20 withholding statuses. Verify blip and dose readings. BASE has display off. Its 12/12 ordinary binary ATEs in probes/readers.py carried a label and OutcomeTailWarning. First estimate 0.165 [0.083,0.244]. This is removal work, S1.3.

Keep all decision inputs live until replaced. An empty classifier skips score_verdict_support (estimators/tmle.py:1615) and risks losing longitudinal _with_score_verdict and _level_findings. No new option, learner tracking or old pickle migration. No numerical change or new linear-remainder claim. Existing H1, H2 and known-mechanism requirements stand.

## 2. Rule

Compare with the integrated tree just before X414. Allow only the named sensitivity changes, private deletions and, in the final cut alone, X418 panel annotations. Keep the estimand and instrument registries.

1. Keep numerical branches, constants and errors. Extract the score guard before classification. Preserve exclusions, separation, worst-score order and finish/refresh timing. Derive assumptions including rate and rule conditions at source.
2. In validation/_interpretation.py use _clear_interval(e) = e is not None and e.supplies_inference and not e.cautions, on the final target. Missing target fails. Replace only the fit-label test in cap_tilt, studied_tilts and OVB limit_causes (plain, plugin, learned_rule, optimal_rule). Keep the instrument's study, conditions, level and strength tests. A note is not a caution.
3. At design_width keep a frozen private record of clear/wide/unread, the ordered (columns, events) pairs, the ratio and limit for same_rows and the tilt exception bit. Use existing precision and applicability. Missing evidence is unread. Only a wide arm-only reading with nonempty pairs all ≤3 columns and ≥34 events and no other breach clears for tilt. Carry through copies and derived estimates with their own width. No parsing. As today use tilt_width, without_columns, resolve, cap_tilt. Return unchanged if unlicensed or no row/grid. Otherwise a remaining width fault gives L0 even at measured gamma. With clear width retain the reading at measured gamma or if _clear_interval, else descriptive L0. OVB has no exception.
4. Drop support comparisons from median_estimates, _split_support and _fitted_replay_matches including the identical-policy workaround, keep names, statuses, transformations, scales and numbers, and key the assessment cache on cautions and width in addition to existing non-registry inputs.
5. Remove classification and decorations, preserving actual narrowed bands, incomplete draws, covariance, zero-variance checks and component validation. Never rebuild label predicates or compare cautions in place of labels.
6. Remove point_estimand_kind, its floor table, stamps, metadata and point branch of derived_floor. Keep point_arms_read, effective counts, family reference rules, dominance, centring, df and withholding. Comment both sites. “The caution compares information directly, so rounding 19.6 to 20 would hide it.” “The reference rule uses a discrete cluster count, rounded by floor(K + 0.5).” Keep inference/_readings.py:178 raw effective count (nominal fallback) below 20 or df below 15. Keep X413's point bootstrap line for every kind, range below 10 effective clusters, interval with its caution from 10 to below 20, plain from 20. Keep panel bootstrap unchanged until step 8.

7. Only after X418 confirms and supplies its single threshold, remove _longitudinal_floors.py, MODEL_FLOORS, MODEL_ENTRY_RAISES, unverified masks, longitudinal estimand floor lookup, stamps and floor-only design checks. No replacement table. In inference/_readings.py:194 (repair d78172a3:229), design reads X418's line instead of estimate.estimand_floor. Use the same raw count and fallback as point fits. At the proposed 20, few_clusters fires below 20, never at equality. Keep the separate design-df check below 15. If X418 selects 30 or 40 for panels, use its confirmed line. Do not choose a threshold in X414.
8. Apply X413 answer 7's bootstrap wording to panels with X418. Preserve effective and follower counts, other cautions, withholding, references, estimates, intervals and bootstrap limits. Until this cut keep the panel reader and its inputs working independently of the support registry.

### Wording in the sensitivity PR

- BETWEEN_CELLS_SENTENCE. “The study measured gamma = {measured}. Between those values the interval relies on the estimate's own interval. That interval is missing or carries a caution, so this tilted interval is descriptive.”
- PLAIN_BETWEEN_CELLS. “Between the measured values {measured}, the estimate needs an interval without a caution. This interval is descriptive.”
- Use the same condition in the positive tilt explanation and limit_cause_clauses. “The estimate has no interval or carries a caution.” Keep study declarations intact.

### Marginal bounds and status audit

In sensitivity/marginal.py:534,609 let marginal_bound_refusal pass few_cluster_plugin, few_cluster_estimand_plugin, unmeasured_estimand_plugin and sparse_arm_plugin as it passes influence_curve. Remove the two floor overrides in _withheld_status. Keep the selecting-mechanism refit exception, all prior gates, withholding, constant-cell checks and default-target deferral. Use the same helpers for availability and the call. Do not globally substitute the exported status for the internal one.

Release note. “Marginal sensitivity bounds now answer when the only obstacle was a cluster or sparse-arm status with a shown interval. The result carries the estimate's cautions.” Copy the target's ordered cautions to MarginalSensitivityBounds.cautions, show once in both summaries and assessment. A target that the fit did not report has no cautions to copy, and today the fit-level refusal covers it. Read few_clusters for it with the same line from effective_clusters (inference/cluster.py:2065) on the clusters, weights, strata and centring of the rows its bound reads and the arms it compares, as a reported target does, never from the nominal count. Add the note “Effective clusters checked. Other counts were not checked.” Keep its t reference and independent limit reading.

The census scans Python source for status literals, aliases and sets, inference comparisons, supplies_inference, refuse_inference, precedent_status, status_record, is_labelled, spread_name and bootstrap flags. No other direct refusal of the four found. Recheck after merge.
- Keep withholding in sensitivity/{_limits,evalue,missingness,omitted_variable}, multiplier, effect curves, longitudinal blip and structural contrasts. Keep cluster_jackknife's exclusions and replicate's cluster reset. Keep selection, arm leverage and coefficient checks before display.
- validation/_interpretation.fit_configuration, _longitudinal_configuration and continuous_survival_configuration feed CalibrationScope and _plain_inference. Compare instrument scope matches independently before and after. The public name must never broaden instrument eligibility. Stop on any extra match.
- Use X413's display mapping in sensitivity/{_objects,_summaries}, score, nuisance, refutation, simulation, assessment, summaries, plots and exports. Keep diagnostic spread names for withheld intervals and noninferential tilts. Check availability, derived estimates and bootstrap ranges separately.

## 2a. Early challenge

1. The reference for a sensitivity name is its instrument with the fit test forced open, then the interval and caution check. In probes/grid.py the real BASE readers and the replacement gate run on identical targets. With two covariates, 144 fits with missing outcomes and 144 complete, 576 readings per instrument, the covered/old/new counts were 247/0/229 for gamma 0.26 and 53/53/48 for plain Riesz limits. Dropping just the caution condition restores 18 and 5. All five have poor_overlap. Compare every key, not just totals.
2. Release note. “Between measured tilts, 229 readings in our check changed from descriptive to licensed under the study conditions. Five plain bound readings changed from licensed to descriptive because the estimate warned of poor overlap. The numerical limits did not change.” These are fixture counts, not prevalence. Keep measured gamma and unstudied settings distinct.
3. Hardest inputs
   - At measured gamma 1 the arm exception kept L2 for 3 columns and 34 events. At 33.99 events or 4 columns it gave L0. Between cells a caution still rules out a licence.
   - An injected label alone changed 100/100 repeat, component replay and cache comparisons. That distinction goes. A changed number must still fail replay. A changed caution or width must miss the cache.
   - X418's review found 0.941 coverage in 25,855 otherwise unmarked rows at 20 versus 0.950 in 1,830 with the table. Its five floorless checks preserved numbers and limits. Small cells remain uncertain. X418 owns confirmation.
4. Stop on an unexplained difference, missing failure or ineffective control. No change in estimand, influence curve, remainder or theory.

## 3. Code and readers

Run probes/census.py in the library root for files and lines. Direct hits on BASE cover 76 source, 157 unit, 15 study and six other files. The wider status scan flags 147 source candidates. Reconcile dynamic names and mixed uses after X413.

- Move learner predicates and node limits to _design_width, score checks to inference/_readings, counts to inference/cluster, family selection to _inference_status and policy descriptors to interventions/policy. Keep preflight, validation/_fit_record, longitudinal/_memory_guard, riesz/engine, interventions/{support,_support_summary} and estimators/_option_support operational.
- Switch missingness._tilt_evidence and _TiltEvidence.reading/studied, omitted_variable._limit_reading, omitted_variable_bounds, robustness_value and validation/_interpretation. Remove cautions from ParameterEstimate._cache_token's exclusion list and include width explicitly through _assessment_cache.result_cache_token.
- Move copy, trim, median, ratio, sum, percentile and component paths in inference/{influence,results}, estimators/base, interventions/learned and longitudinal/estimator. Remove decoration from study._narrow_bands, targeting_curves._band_support, exposure_ranking.adjustment_support, dose_response and effect, structural, survival and blip bands. Keep policy gaps and adaptive records.
- Remove classify_key, recorder, switch, _cost_check wrapper, _support.py, _support_rows.py, _support_folds.py and _support_families only after callers move. Keep refusal and cost checks.

## 4. Tests and CI

- At the panel cut test 19, 20 and 21 effective clusters and 25 nominal with fewer than 20 effective. Bracket the confirmed line if different. Check split medians inherit cautions, missing overlap stays “not checked” and design df acts independently.
- Test marginal availability and call at 10 clusters (ATE and ey1), few_rows and all four statuses. Check cautions and reference df. Bound an unreported target at 10 clusters and at 25 unequal clusters with fewer than 20 effective: few_clusters with the effective count, and the note, never silence. Compare Gamma 1 with the calculation bypassing only those vetoes. Constant arm, estimated weights, replicate and jackknife still refuse.
- Drop planted support comparisons in test_oat_repeated_stack and test_correlated_contrast_interval. Retain one-ULP, status, scale and target mismatches. Mutate a caution, width and grid separately through assessment, cold and warm. Promote a losing score to worst. Compare same-version save/load, zero weights, empty arms, constant outcome, failed targeting, folds, repeats, refits, 199/200 draws, ratios, policy contrasts, units and permutations with their own baselines.
- Keep numerical, reference, refusal, band, score and caution tests. Split mixed support tests and measured-target inventories. Rehome point, structural and end-of-study fixtures. Remove registry-only conftest hooks, caution-site scan and licence-only design-width refits. Keep independent mutations.
- No standalone label job. Keep CI, verification windows, study and property differential gates. Remove only obsolete EXEMPT_STUDIES membership. Keep blip-projection-ladder and diagnostic checks. Update tiers, budget and docs_map. Run replay.py and grid.py per brief. Audit excluded fields for genuine overlap support and compare private numerical state separately.

## 5. Studies

No study, screen or registered key. No changed numerical method, false pass or targeted red under method-benchmarking.md:680–708. Study CPU-hours 0. Google replay estimate 1.41 CPU-hours plus grid and overhead. On BASE probes/evidence.py read 496,468 table rows in 253 studies. Substituting historical point floors moved zero red records. The lean tree omits 15,326 canonical files including draws. Full CI must still reconstruct verdicts.

- In few_cluster_point_estimands use registered_floors and recorded_floors (point-floors-registered.csv and point-floors.csv). For each family take max of both ATEs and POINT_CONTRAST_FLOORS_BEFORE_L. Max each pair of kind entries with this, then apply the nine 40s in test_few_cluster_point_estimands_record. Keep the pre-override map for x313_later_code. All 121 keys matched, including four ATEs.
- In few_cluster_longitudinal_record read both designs and MSM point-floors.csv by package family, design and kind. Keep measured values and pilot bounds separate. Move historical package floors into the study alongside those records. Ledger comparisons use the historical floors, never the new caution threshold. Preserve moment, transfer, inheritance and diagnosis checks on recorded inputs.
- evidence/red_cells.package_floor dispatches to these study helpers. Keep over_package, moment_floor_keys, replacement_tables and earlier few_cluster_floor.estimand_floor. Update floor design, snapshot, cluster status and committed record tests. Keep test_method_evidence regenerating accounting, summaries, truth, paired and property verdicts from committed rows. Preserve manifests, gates, owners, margins and outcome functions.
- Remove only support_row joins in canonical_hazard variants, case_control_known_prevalence, point_shift_learned_density and two_phase_tmle. Retire label recounts in curve_levels_recount/replay, longitudinal_width_counts and evidence/cluster_limits. Keep independent counts.
- Read historical labels from records in design-width laws, clustered_site_composition_properties, ovb_limit_plain, learned-rule OVB, x334_parts/fits, thin_node_supplement, clustered_arm_reference, correlated_contrast_interval, policy_ratio_interval, msm_cumulative_bound and mtp_boundary_pilot. Preserve X338 columns and shared loss. Never infer a pass from silence. Keep numerical refit checks. Stop if a gate needs fresh classification.
- Remove X54 pending notes, reruns-pending.md entry, DECIDING_UNITS and _reruns_pending entry. Keep the mechanism. Move the manifest hash and pre-X319/X337 facts to recorded-before.md. Do not register the provisional rerun.

## 6. Plots and assessment

No new KINDS entry. Keep plot and validation matrices, including E-values, positivity and learned rules. Check the sensitivity changes in assessment.

## 7. Evidence and docs

Run probes/evidence.py on BASE without -O. Its one-off JSONL lists page, omission reason if any, text and source keys. Check each against its measuring cell. Record one sentence and page per restriction or why it adds nothing. Cross-link other methods. Use the corrections below. Link CSVs and red-cells.md without copying rows or adding tokens.

- The worksheet groups 425 distinct texts across categories, with 114 destination pages and six display-only omissions. Give each of 402 limits (1,300 occurrences) and five shortfalls one home. For shared limits cite all applicable designs. For example, “The study used one split with at least five folds. It did not test fewer folds.” Check the 42 distinct disposition limits, three DECISIONS texts, eight NO_SHORTFALL reasons and all 138 keys, including F27's restriction. Label-only choices add nothing to the linked verdict.
- On stratified-incremental-msm the logit slope in the smallest stratum missed SE calibration (0.7818–0.9387). On controlled-direct-effect-tmle at z=0 and ordinary-categorical-longitudinal-tmle in sample the default bands had joint coverage intervals 0.9119–0.9397 and 0.9191–0.9458 respectively. Link default-simultaneous-bands and the separate t results. On mtp-pricing at five nodes and n=5,000, price_down covered 0.9200 for LTMLE and 0.9230 for SDR, SE ratios 0.9310 and 0.9339. Link the policy-weighted analysis separately.
- Update active census hits across technical reference, user guide, development, architecture and roadmap. Keep historical releases. Remove X54 pending wording also from roadmap-delivered, validation-grid and few-cluster-longitudinal-msm.
- The audit regenerates the ledger block exactly. All 1,072 displayed keys match. The 1,073rd is already named in the exception paragraph, not in the table. Expand that paragraph in place. “The truth gate failed for cleverly-adaptive-tmle-selective/s6_cv/psi. Its bias interval was 0.0216 to 0.0366, coverage 0.9437 and SE ratio 0.9521. This result was accepted by exception.” Keep the test and owner rules. Rerun the BASE audit with the candidate root to check the ledger, full exception name and committed tables.
- Check FLAGGED_EXPERIMENTAL against the linked verdicts. On learned-rule-cvtmle-boundary the exceptional and weak-blip laws covered 0.8938 and 0.8948, SE ratios 0.8211 and 0.8314. On mtp-boundaries the p4 SDR calibration missed with SE ratio interval 0.9087–0.9764. Keep comparator results separate on mtp-pricing.
- For every implementation use its actual performance-tests.csv targets by scenario and its separate property targets (test_measured_target_inventory.py). Never infer marginal checks from contrasts or simultaneous coverage.

### Replacement sentences

In tests/canonical, P means properties.csv and V performance-tests.csv.

- X211/212. Only the weighted five-visit calibration missed with SE-ratio interval 0.9807–1.0762 (point_survival P:26, ordinary :20 passed). Cross-fitting missed empirical efficiency at three arms, 1.0101–1.1085. Two arms passed (point_survival_crossfit P:9,6).
- X316. The three-arm cross-fit scored arm 0 and 2 risks and both differences against 0 at visits 1 and 3. No arm 1 risk was scored there (V:11–18). The in-sample three-arm calibration tested only 2 minus 0 at visit 3. Weighted, continuous-time and end-of-study differences establish no arm risks (point_survival P:11,14,23,26, test_measured_target_inventory.py:151–164).
- X222. Learning on validation rows is a failure control. Coverage was zero, against 0.9484 for the correctly specified fit (learned_rule_cvtmle P:3–4). Keep every control out of positive citations. X223. The iterative hazard fit uses point-survival-hazard. The default point-survival-curve walk is one-step, except explicit per-horizon fits (point_survival_curve_properties.py:304, _survival.py:213–239). The multinode one-step comparison is diagnostic (hazard_multinode P:54–57).
- X232. The comparison scored only the fold-targeted binary ATE, coverage 0.958125 against 0.9575 (zepid_cvtmle V:2–3). Use stacked and five-fold pages for pooled targeting.
- X234/235. Randomized missing-outcome results stand on mar-drtmle. The slow response mechanism with wrong Q gave two bias controls covering 0.922 and 0.926 and a diagnostic ATE (drtmle_one_wrong P:2–3,21). The high arm failed with both treatment and outcome missing at three arms, 741/800 or 0.92625 (drtmle_composite V:15), not the binary outcome-only case.
- X243. At six levels the categorical policy missed empirical efficiency, 1.0746–1.1643, and reported efficiency, 1.0948–1.1006 (longitudinal_mtp P:8, canonical_longitudinal_mtp.py:78).
- X258/259. For pooled reductions the binary treatment-correct contraction coverage interval was 0.8921–0.9428. Outcome- and treatment-correct SE ratios were 0.9901 and 0.9730 (drtmle P:11,16–17). At three arms treatment-correct read 1.0022, calibration coverage 0.9321–0.9614 and SE ratio 0.9281–1.0148, and n=500 read 1.0021 (multi_arm_drtmle P:17,20,22). Keep :6 unchanged.
- Stratified treatment-correct SE ratios were 0.9963 marginally and 0.9630, 0.9504, 1.0977 for V=0,1,2. At V=2 calibration coverage was 0.9372–0.9626, SE ratio 0.9592–1.0438, empirical efficiency 1.0348–1.1237 and reported efficiency 1.0626–1.0999 (drtmle_stratified P:5,9,13,17,27). Keep the underpowered paired comparison.
- Remove four obsolete red readings. The stratified treated V=2 mean passed at 0.94, the reference failed at 0.8925 (V:10,19). Randomized three-arm MAR calibration passed at 0.94375 (drtmle_mar_multi_arm P:12). The selector n=500 passed at 0.9475 while calibration failed (multi_arm_ctmle_selector P:7,4). The derivative declared pair passed at 0.92875 (ctmle_derivative V:3). Preserve T12's rare-cluster observation on clustered-site-composition separately.
- X364/348/383. For each scored group write “In [scenario], [implementation] was checked for [actual names].” Weighted TMLE scored ATE, both means and both ratios. Learned weighted scored only ATE and both means. Fold-evaluated scored ATE, ATT, ATC and both means. The few-cluster DR ATE used five folds, foldwise reduction, two linear regressions, ColumnLogistic and bounds 0.01–0.99 (clustered_few_cluster_properties.py:208–241). The point floor study declared the mechanism, pooled targeting, no stratification or bands, up to five folds, 100 iterations and tolerance 1e-10 (few_cluster_floor_tmle.py:153,304,549–585).
- F47. At 500 rows the first blip intercept covered 0.920 and 0.919 at five and ten folds before the SE change. Several longitudinal intervals were wide, including ten-fold always means at 0.967 and 0.968 (two_fold/round-1/reading.json:4454 and docs/roadmap.md:3044–3067). Keep the IPSI fold effect distinct.
- X314. In sparse regions an unregistered 800-draw DR ATE probe covered 0.929 (docs/development/release-notes-0.2.12.md:316–318). The separate 120-stratum report reads 0.935 treated and 0.956 ATE (sparse_arm_support/report.txt:253–254). Scope's 0.944 endpoint lacks an accessible matching summary. Do not publish the combined range without it.

## 8. Green order

Estimated changed lines. Each PR updates tests and docs, runs affected tests, static checks, docs impact and CI. Recount after merge. Keep producers through their last caller.

1. Evidence and corrections, 0.8–1.2k. Audit ledger and worksheet.
2. Study helpers and X54 transfer, 1k. Check historical verdicts before disconnecting gates.
3. Extract live inputs and width, 1k. Check score and caution parity.
4. Switch sensitivity, cache, comparisons and texts, 1.5k. Paired replay.
5. Cut the 117 point floors, 1k. Replay. Keep panel inputs live.
6. Remove licence-only tests and unused study helpers, 10–15k. Keep mixed checks and any live fixtures.
7. Delete unreachable registry and hooks, about 20k. Recheck census, evidence and full replay.
8. Only this PR waits for X418. Remove longitudinal floors and connect the confirmed caution and bootstrap wording, about 1k. Replay against its immediate parent. Steps 1–7 can merge independently of X418.

## 9. Open questions

None blocks review. Wait for X413. Keep X222 attribution provisional without the archived note. Omit X314's unverified endpoint.
