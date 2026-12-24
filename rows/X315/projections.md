# X315 · Registered impact projections

Rev 2, 2026-12-24

Declaration for design review only. No fits, regeneration or licensing here. This updates
[study impact](study-impact.md) under [§5](plan.md#impact-of-the-shared-code), [the rerun rule](../../guide/studies.md#when-a-study-reruns)
and library docs/development/method-benchmarking.md, “When a study reruns”.
Plans base 4fe72412ecaf. Library before fb2d39d7d9ed0af3a6f9491255360e534cc3929c,
candidate 80ce1184148d7d6b3486f02e70ff8fc194b167ea (production through ccd84485c16).
Use these Git objects even for lean checkout omissions. Check subsequent changes to
production, study sources, controls and registration before launch and again before PR.

## Inventory delta and rulings without a probe

The returned registry in tests/studies/evidence/registry.py adds two to the original 230.
Keep the previous out-of-path classifications and four fixes. The new
**in_sample_design_width_longitudinal** uses longitudinal engines, including the dose
and MSM configurations. **in_sample_design_width_events** inherits point.Design's
prior treatment learner on every EventDesign, including weighted, by-arm and wide
controls. Each arm's tied scores give one initial block, hence the same rescaling at
either minimum or fallback. Both are unaffected. The other driver changes since
b8da26d12e79 (including full-refit bootstrap, hazard, longitudinal and policy helpers)
add no new ordinary estimated-treatment verdict. Sparse is separate. Directory names
below index tests/canonical, source names index tests/studies unless qualified.

For point-only rulings, the candidate changes the mechanism read *after* targeting.
It changes neither the bounded treatment used for fitting nor the observations, fitted
points or resampling indices. Withholding inference is different from losing a fit.
These conclusions require unchanged successful sets. In implementation review check
the full failure route, including wrappers that require finite outputs, using targeted
fixed input parity tests for every such adapter. A new exception, nonfinite required
field, changed dropped row or support promotion breaks the argument. Stop, investigate
and repair it before retaining the ruling. Do not silently condition on common successes.

| Registration | Disposition and decisive statistic |
| --- | --- |
| case_control_known_prevalence_small | Stands. 500 cases, seed 20271731, three reporting designs, no licensed property or independent label. Ordinary inner or comparison intervals may change. |
| two_phase_tmle_small | Stands. 1,000, 20271711. The case-cohort primary can move, shift cannot. Reporting only, no property gate. Neither small record inherits a large-record fix. |
| known_mechanism | Stands. known_mechanism_properties.py uses declared g for licensed inference. The wrong intercept comparison is constant-score, and variance_direction compares empirical spreads of paired estimates. Its parametric comparator's printed SE can move. |
| tmle_mar, tmle_mar_attributable | Stands. Only missingness_necessity complete-case ATE or PAR and PAF lose delta. The shared _displacement_verdicts reads bias equivalence/discrimination and minimum paired displacement in empirical SD units. No reported SE enters those clauses. PAF's own bias check still applies. Robustness, calibration and bands keep delta. |
| tmle_mar_natural_course | Unaffected for the reading. Same necessity rule. The complete-case observed mean and its centered observed-outcome curve have no intervention weights. |
| lmtp_regimes | Stands. regime_property_helpers.py:212 compares the maximum absolute within-replicate **estimate** difference to zero, never__regime vs never__arm. Any changed EY0 SE is incidental. |
| replicate_weight_tmle | Stands. The iid control rereads a design fit. CausalData.with_replicate_weights retains PSU groups. The design-free UW interval can move, its only control clause is a 99% bias interval wholly beyond half an empirical SD (replicate_weight_tmle_properties.py:380). Check any no-design A31m diagnostic for printed changes only. |
| full_refit_bootstrap | Unaffected for the reading. For the n=1,000 point cell the CellMeans fit and resampled points feed bootstrap.std_error, percentile limits, failed count and any shrink about the median. The plugin_std_error branches of _rows apply to other targets. |
| score_assessment_compositions | Unaffected. assess_insample_2k passes an ATE fit to effect_curves.score_assessment. _target_scores reads original nuisance predictions and truncated g. The external-score risk, calibration and paired differences build their own curves and support from design/configuration. Neither ATE variance nor its count labels enter. |

This resolves eight Check and two P. Retain Recorded before for moved records even
when their licensed readings are invariant. Reporting policy alone cannot exempt a
named property, control or support decision below.

## Fixed comparison and reading

1. One probe per registration. Use the first **240** registered replicate IDs per
   listed independent stream unless specified below, truncated to its original count.
   Use the actual ordered payloads (including their starting index), own STUDY seed,
   scenario seed owners, original n, law, learner and fit seeds, bounds, folds, weights,
   controls, truth and resampling namespace. Never generate a shorter design by changing
   STUDY. Union all rows sharing one draw. No new pilot seeds. Process in complete
   rounds across streams, in table then declaration order. Budget **7,200 CPU seconds
   total per registration**, including both sides and summaries, single-threaded.
   Measure CPU on the first complete round within this budget. Reserve time for
   summaries, stop before another round would exceed the cap and retain every attempted
   key. Publish shortfalls and incomplete pairs. Never stop based on a favorable reading.
2. On one locked candidate environment run the unchanged study adapter with
   TMLE._guard_calibration forced false (original 20) and with the native guard.
   Validate the former on the first key of each route against the archived before
   implementation, including each orientation, encoded mechanism, counts, CI and
   control outputs. Preserve the same data and random streams. Never disable
   calibrate_propensity. A shared frozen nuisance and targeting replay may save CPU
   only after exact agreement of both readings with separate end-to-end calls,
   including downstream support, covariance, warnings and losses. Otherwise fit both.
   Keep unaffected paired arms fixed. For comparator studies read the original
   reference rows by implementation, scenario, replicate and estimand from the pinned
   replicates.parquet (present in Git for all three). Verify sample identity, pairing
   and reference compatibility. Missing reference inputs leave comparison pending,
   with Python truth/property work proceeding independently.
3. Before fitting, map each applicable row to manifest SHA-256, sample and fit key,
   requested R and committed full-precision statistic, boundary, inequality and
   signed slack. Use performance-tests.csv, equivalence.csv, properties.csv and
   study-specific tables, including failed-replicate corrections and ledger exceptions.
   Require the registered reader on committed rows to recover the original decisions.
   Do not use a newer margin or recompute a different historical anchor. Record
   eligible, fallback and changed counts separately, both support directions, lost
   and withheld transitions, overlap, filled and shown denominators. Any new promotion
   stops shipment. A deterministic witness or implementation failure needs direct
   diagnosis, never averaging.
4. For **each numeric verdict endpoint** T apply T_registered + T_head,pairs −
   T_before,pairs. Rebuild T with the original summary and failure reader on each
   side, including both CI ends, exact tails, paired gains, rate fits, resolution
   clauses, error and control directions. Preserve original loss accounting and
   requested-key denominators on the paired subset. Never subtract Boolean passes.
   For discrete fixed-count rules project paired changes in proportions onto original
   denominators and show both adjacent integer outcomes. For unequal phase lengths
   estimate shifts in each disjoint phase and combine by the original weights.
   Also report implied full-R counts and exact bounds as a sensitivity reading.
   Use identical resample indices for aligned keys and the original bootstrap counts,
   levels and transforms. Reuse the existing paired resamples of whole
   draws for smooth shifts. Give switch counts and exact directional limits on
   discrete changes, even at zero. Mark unresolved uncertainty on nonlinear
   endpoints explicitly. A separate nested bootstrap is unnecessary. Rebuild
   both endpoints with the original reader. Preserve original IDs for inputs
   and indexed controls. For summaries use the actual number attempted per
   phase, counting statistical failures under the original rules. A computationally
   missing partner makes the comparison incomplete. Translate joint categories
   together, preserving their total and testing adjacent feasible integer counts.
   No conditional gain is measurable with zero discordances unless all registered
   keys are proved unchanged and the original reading can be carried.
5. Compare the translated endpoints with **all** original clauses and joint logic,
   including control separation. A projected failed passing verdict, material measurement
   defect or theoretically demonstrated margin-sized effect means rerun, invalidated.
   Resolve within X315. Unidentified shifts, empty denominators, inadequate precision,
   incompatible baselines or exhausted budget are explicitly inconclusive. With no
   invalidating evidence the record stands under the guide, without asserting parity.
   Escalate conflicting readings for review. No outcome-driven extensions. Preserve
   all existing reds and owners. Only reviewed pending-ledger entries may regenerate.
   Pin moved stands in recorded-before.md and method evidence.

## Probe matrix

Seed after each directory is the registration root. Driver-owned substreams take
precedence, especially explicit PropertyCell seeds. Apply primary truth gates **T**
where declared, on every exposed estimand and inference scale. T includes the
failure bound, bias interval within 0.25 empirical SD, 99% coverage lower ≥ .90,
overcoverage screen at .99 and SE/SD interval against [.80,1.20] under the registered
resolution rule. Use each original reader for the distinction between screens and
binding clauses. **K** means interval_calibration, 99% SE/SD interval inside
[.93,1.07] and coverage interval inside [.92,.98], with each declared derived
control regenerated on the same draw. Shrunken SE upper < .93, inflated lower > 1.07,
noise requires empirical efficiency lower > 1.10 when declared and the below-band ratio
otherwise. Keep any declared efficiency and bias clauses. **D** means the actual
double_robustness positives and both_wrong control, respective bias equivalence
and discrimination plus point SE/SD in [.1,10]. Apply failure readers to all.
For both options below, carry the both_intercept or lda_both_intercept D control
unchanged (one tied block). Probe treatment_correct with intercept outcome and
varying g. Include the carried rows in the joint verdict.

### Ordinary primary and repeated-sampling families

For each of these three add the original R paired equivalence reader to T. Keep
paired mean margin .15 SD, RMSE upper 1.10, coverage difference lower −.025,
calibration excess upper .05 where comparable, resolution and superiority logic.
Read both sides of absolute calibration error. Project n=500, 2000, 8000 ladder
coverage lower ≥ .90, point SE/SD [.8,1.2], bias, and both empirical and reported
log slopes (−.5 ± .125 equivalence, exclude −.25). Include null rejection upper
≤ .10 and coverage lower ≥ .90, power lower ≥ .80. Preserve all control rows.
Necessity and alternative-target bias/displacement clauses depend only on points
on unchanged successful sets.

| Directory and seed | Actual keys |
| --- | --- |
| tmle3 20240819 | canonical_tmle binary and continuous n=1000. canonical_properties linear K n=2000 seed 11100, ladder 8100/8200/8300, sharp_null and alternative n=1000 seeds 9100/9200. Nonlinear D by DOUBLE_ROBUST_SEED + index, treatment_correct n=2000, others 700. |
| tmle_weighted 20261001 | canonical_weighted_tmle binary_biased_sample n=2000. OracleTreatment is a supplied learner. Use actual selected-law mass. weighted_tmle_properties D and K at 2000 including [.90,1.10] efficiency ratios, null and alternative at 1000, original ladder. Weight omission and untargeted necessity remain point checks. |
| tmle_learned_weighted 20261201 | continuous_selected_weighted_nuisances n=2000. learned_weighted_tmle_properties treatment_correct K, target_null and alternative at 2000, original ladder. No efficiency claim. Preserve unweighted and weighted plugin/targeted point controls. |

The three K SE-ratio upper anchors in order are 1.03965, 1.04509, 1.05059
(slacks .03035, .02491, .01941). These rounded values are cross-checks only.

### Options, design and bounds

* **in_sample_design_width 20267752**. Use in_sample_design_width_properties.payloads
  for confounded_4k, confounded_8k, skedastic_4k and mechanism_4k at the suffix n.
  K plus bias equivalence and inside_limit lower ≥ .99, label_supported lower ≥ .99
  where positive (mechanism is diagnostic for that label). Carry arm diagnostics.
  Primary logistic_1k, ordinary, weighted, by-arm and nonclustered past-limit designs
  use prior g, identical as above. Whole/by-row/site are clustered, blip and missing
  excluded. No past-limit gate moves.
* **option_outcome_by_arm 20267531**. T LB and K in_sample_binary LB,
  in_sample_continuous LB-c at 2000, corresponding pooled diagnostics on shared
  draws, D treatment_correct and both_wrong at 2000. Stacked LB and LB-b excluded.
* **option_treatment_adjustment 20267641**. T LDA, K in_sample and D
  treatment_correct/both_wrong at 2000 under _option_adjustment_laws settings.
  Keep subset columns. instrument_slow_outcome at 16000 gates only bias via
  bias_role_verdicts. Lower ladder, reference and parametric arms diagnostic.
* **option_stopping_point 20267621**. T binary and continuous, n=2000 throughout.
  Use option_stopping_point_properties._payloads and with_controls. K on all eight
  L1 widened combinations (binary/continuous × ss/sv × newton/one_step). Recompute
  plain and widened limits and |score|/SE. Both sv_one_step witness shares at .01
  SE need lower ≥ .50. LN ln_ey1 plain upper < .92 and widened lower ≥ .90.
  Relative, step-bound, L2 and other diagnostic rows add no gate.
* **omitted_variable_bound 20262201**. T linear and property_sample /
  interval_calibration / linear at 1000. make_linear_ate and bound_standard_errors,
  cf_y=.5, cf_d=.3, rho=1. K both ends of ATE, ATT and ATC and both ATT
  without_share_term inflated controls. Check curve and one-sided package limit
  reconstruction separately from two-sided property intervals. No plugin-fix pooling.

### Joint and paired inference

* **variable_importance 2026112601**. 200 pairs per stream at 4000. T the five gated
  in-sample scenarios (60 truth rows). Exclude reported collinear_pair. Independent property_sample law
  streams for independent_null, negative_pairs_null, independent_mixed,
  nulls_beside_signals and dobriban_like. Refit the full family, recompute correlation,
  margin-adjusted statistics and step-down max-t on matched random draws. At .05
  and .10 the two complete nulls need 99% FWER intervals inside [.5α,1.5α],
  unadjusted and shrunken controls lower > 1.5α. Mixed positives require upper
  ≤ 1.5α. Use every registered positive power key at .05, lower ≥ .80 and both
  X4 one_sided controls upper < .80. K X1 and X5 on nulls_beside_signals. Keep
  shape/identity checks. No FDR or collinear property gate.
* **default_bands 20263601** and **band_t_reference 20263621**. Separate ordinary_binary
  streams at 1000. Also default_band_properties SOURCES weighted and learned_weighted
  at 2000. Reconstruct simultaneous covariance, critical values and all-arm hits
  and pointwise joint controls. 99% joint bounds within [.92,.98], pointwise upper
  < .95. On t_band retain registered implementation agreement, expansion and
  widening checks. Normal gain reports only. Default primary folded.
* **tmle3_cvtmle 20240820**, **cvtmle_fold 20240821**, **zepid_cvtmle 20240822**.
  Each crossfit_overfitting bounded twin n=500, PropertyCell seed 10100,
  leaf-one tree and logistic g, paired in_sample_control (pooled, one repeat,
  evaluation off) vs respectively stacked, fold_evaluated and fold_targeted
  positives. _paired_cell_verdicts requires control SE/SD upper ≤ .75, paired
  coverage-gain lower ≥ .15 and positive SE/SD interval in [.85,1.20]. Reuse
  a control only with identical sample, fit and protocol. Preserve each own gain.
* **adaptive_tmle_trial 20290311**. Primary a1b only, 4000 pooled (1000 trial,
  3000 external). Run naive pooled K1 with its original _control_columns limits
  against Psi. coverage_row exact upper < .90 (committed .86321477). Trial-only
  comparator RMSE uses points. No adaptive engine change.

### Wald and assessment

For H1 and D2 first read all original arm counts on the original streams, or
regenerate just the samples on the assigned VM within budget. With either arm
below 160 positive rows the old minimum is mandatory. An unchanged path proved
on every key carries the original gate. Otherwise fit the eligible keys of the
prescribed pairs, including every forced zero in the paired denominator.
The [law bounds](projections-review.md#sparse-wald-routes-can-largely-be-settled-before-fitting)
justify this ordering but cannot prove a fixed-key result. Do not transfer the
bound to the sparse three-arm or smooth laws.


* **small_sample_wald 2026111201**. property_sample ho_sparse_treat H1 at 2000,
  EY1 and ATE, 99% lower ≥ .92 counting lost/withheld misses and shown-only
  upper ≤ .98. Keep controls and falsifiers. Both paired-gain keys, diagnosis
  and the in-sample forest leverage fit are stratified (small_sample_laws.py:145,
  small_sample_wald.py:483). H2 stratified, H3 MSM.
* **asymmetric_wald 2026111301**. Separate property_sample d2 EY0/ATE and
  ho_sparse_treat ATE at 2000. Pair first 200 keys in each of the first and
  second 2000-draw halves. Preserve the original phase masks. In a short
  reader pass 200 attempted first-leg keys explicitly and 400 for the full
  reading, with conditional clauses using the actual shown counts. Check
  the adapter first against the full historical 2,000 + 2,000 split.
  Combine counts before computing nonlinear limits. First half only for
  the same two legs. Both halves
  for each shown tail's 99% exact lower ≤ .040 and owner ATE gain over identity
  normal (conditional 99.5% lower for wins among discordances > .5). Preserve
  failure fill, arm correlation, alternative controls, mover_swap witness and
  falsifiers. D1, C1–3 and inherited diagnosis stratified.
* **learner_assessment_point 20271301**. L1 n=1000, all 200 declared P-ins
  learner_ladder sample_seed indices. Refit full-sample forest/logistic pairs.
  Subset spread uses only unchanged estimates. Reuse registered per-index rho
  times before SE divided by head SE after verifying on the first two full
  matched ladders (120 refits at .7 and .2, same seeds, both sides) that original
  rho, successful indices, full SE and subset_reading agree. Require 120
  successes for 119 df, otherwise use the original reader with the actual count. Recompute two-sided chi-square
  p with 119 df and count upward rejections (rho > 1, p < .05). Top rate ≥ .80,
  its 95% lower > P-ok upper. Small rung diagnostic. If historical rho cannot be
  validated use complete paired ladders only within cap.
* **learner_assessment_reassignment 20271308**. S6 only, L1-1000-P-ins,
  run_sample DECLARED sample_seed and fit_seed by block/index. Keep all 30
  registered sets in the denominator and all 400 reassignment draws per attempted
  set. Count se_ratio_below and not withheld, misses include failures, require
  ≥21/30. The declared one CPU-second per fit makes even single-path full replay
  exceed budget. Use complete paired outer sets in index order, initially budget
  seven at 2 × (400 + 3.5) seconds each, up to 30 if measured timing permits.
  Include 403.5 seconds for the first archive set and 600 for summary,
  leaving 547.5 for startup and variation with seven pairs.
  Apply paired switch-rate projection to committed 30-set count. Also replace
  observed sets in that count and bound all unobserved outcomes both ways. Mark
  unresolved if bounds straddle 21, retain any projected failure for review.
  Never shrink the inner design or claim full replay from a partial projection.

### Separate sparse registration

**sparse_arm_support**. Pin provenance.json and registered-summary.json plus
registered-report.txt (run 0d99f0708cb29cd344fc5cd0d58c24dec888008a).
Use sparse_arm_support.replicate_seeds(cell, rep), boot_seed and run_unit order.
All n=2000, 240 pairs each. Read the **14 COVERAGE** entries, 99% exact lower
≥ .92 among supported fits. Closest registered lower .9389323 (A3_0.12 EY0).
Report mean(hw)/sd(psi) and its registered bootstrap lower too. None belongs to
CALIBRATION, so this ratio has no gate here.

| Cell | Law | Gated readings |
| --- | --- | --- |
| A3 | _arm3(.03) | EY0, EY1, ATE 1 vs 0 |
| A3_0.12 | _arm3(.12) | all three means and both ATE vs 0 |
| IS_S0.03_3 | _smooth(.03,3,False) | ATT, EY0 |
| IS_iid_equal100_noid | IID, d2 equal100 without id | ATE, ATT, EY0, EY1 |

Retain errors, finite counts, all arm and oriented pair counts under every reference,
label precedence, supported denominator, concentration, band migrations, interval
replay and safety assertions. W, W0.02, W0.16, IS_L0.02_noid, scale_IS and A3_ATT
enter no BANDS, ATT_POOL, rule 1′, RULE3_CELLS or mutation gate. Keep their reported
rule 4′ status and enforce the same implementation invariants by fixed fixtures.
No independent coverage probe there. Do not disturb X313 or X314, F18 scale/ladder
or M1. A margin projection cannot establish fresh safety.

Use a common paired-key reader, before/after adapter, loss and endpoint ledger,
with separate adapters for joint fits, Wald phases, nested assessments and sparse
units. Review the implemented adapters, endpoint/slack map and mechanical brief
before running. Keep results and checkpoints isolated from registered artifacts.
