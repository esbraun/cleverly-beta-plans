# X436 — Which observations decide a fit?
Rev 1, 2027-01-02

## 0. Sources read

BASE fdafcb718b0e767932104adafeb70950a54d8811. Paths without a prefix below start at src/cleverly.
The row scope gives five hypotheses. The probes reconstruct them with fresh inputs.
CLAUDE.md:28-53, docs/architecture-invariants.md:139-162,330-355,1099-1129 and docs/roadmap.md:229-241,368-377 govern saved objects, scores, cells, weighting and acceptance.
The statistical sources are data/weighting.py:13-78,144-165 (tilt and derivative), inference/cluster.py:429-455 (delete-one formula), longitudinal/frequency.py:3-32 (multiplicities) and the design sources in §2.
The user chose conditional counting and required-tuple refusal after the first screen. Both are project choices open to challenge.
Use guide/cautions.md §§1-5 over earlier label rules. No external paper was opened or used as proof.

## 1. Scope

S3. Apply the same positive observation domain to estimation decisions, spread, checks, refits and sampled support. Keep the point and interval wherever the corresponding fit on retained observations gives them. No option, new estimator, label work, changed floor or new caution.
Keep input validity, declared estimands, full row alignment and sampling-design records. Preserve all existing unsupported-route refusals. The only new refusal text is in §2.5.

## 2. Rule and argument

### 2.1 Domain and the factor

N is stored row count. P is raw observation weight > 0, strictly, before normalization. Intersect P with the reader's existing risk, observation, ownership and training or validation mask. Never infer P from a zero score, outcome, propensity, clever covariate, derivative, policy difference or fitted residual.
Keep the all-positive path byte-for-byte where possible. For ordinary tilt weights w, target the existing functional at Q=wP0/E(w), where P0 denotes the original law. Consistency, exchangeability and positivity are needed under Q.
Conditioning P0 on w>0 divides both numerator and denominator by Pr(w>0), leaving Q unchanged. Differentiating the normalized contamination path gives w/E(w) times the ordinary Q influence curve.
Thus u_i=IC_i/N is unchanged by padding when nuisance predictions and assignments are fixed. The stored mean-one weights and IC retain their N scale.
No new nuisance or index. The original remainder and its restrictions survive, including existing withheld statuses. A binding trim still permits a term linear in outcome error and gets no interval. Exact identity adds no such term. No new DR guarantee.

For m iid contributions U with variance v, sum(U-mean U)^2 equals sum(U-EU)^2 minus m(mean U-EU)^2. Expectations are mv minus v. Thus the estimated variance of the sum is m/(m-1) times the centered sum of squares.
Apply this convention to independent retained contributions. It corrects estimating their mean from those same units. It does not prove exact unbiasedness with fitted nuisances or unequal random weights.
For m=sum(P), compute covariance as m/(m-1) times the cross-product of u[P] after subtracting each retained column mean. For nonzero means, recenter before squaring. Do not just multiply the old variance. Require two units by the existing too-few-units path.
Equivalently pass IC[P]*m/N to the existing independent formula at m. Positive constant rescaling changes nothing. Kish size stays a tuning quantity.
For ordinary baseline subgroup estimates embedded in a common sample use the same P for the whole vector, including positive rows outside the subgroup. Deleting observation zeros leaves those rows. A separately fitted subset has its own P. Keep existing within-stratum mass normalization. Do not assemble cross-covariances from different pairwise deletions.
On clusters remove wholly zero clusters first. With S_g=sum u_i in g and s_g the existing centring share, deletion changes the linearized ratio by -(S_g-s_g sum S)/(1-s_g), by subtracting the cluster numerator and denominator and dividing by remaining mass.
Use (G-1)/G times the sum of outer products of these terms over read clusters. At s_g=1/G this is G/(G-1) times the centered sum of squares. Keep the existing zero-mass and carrying-row rule within P and existing unequal-mass, single-holder and stacked-component handling. Combine different centring vectors by their saved scaled terms. Never use a nonzero-total test for membership.

An alternative for survey domains keeps every sampled PSU in the original design, even with zero domain contribution. With J_h PSUs per design stratum the within-stratum centring projection has rank J_h-1, so full design df=sum J_h-H for H strata. A subgroup indicator multiplies the contribution, leaving the design matrix unchanged.
Source for that full-design convention is docs/technical-reference/replicate-weights.md:197 (n-L, explicitly a convention). The subgroup application here follows by that rank argument. The underlying paper and an independent subgroup-specific publication were unavailable under the network rule.
Compare tests/unit/test_replicate_weights.py:610-623, full BRR df 4 versus 2 on its domain. A zero tilt weight here excludes a row from the analysis. It does not declare a sampled PSU in a probability design. Do not substitute full-design df for spread or change the library's replicate df convention.

### 2.2 Designs

- Frequency weights mean independent copies. Expansion gives m=sum counts, mean=sum c_i D_i/m and variance=sum c_i(D_i-mean)^2/[m(m-1)]. Zero copies contribute nothing. Retain public count-weight refusal (data/weighting.py:402-410,462). Integer probability weights are tilts.
- A bootstrap sample counts each retained occurrence, a redrawn cluster gets a fresh occurrence code. Compressed draws equal expansion. Across B finite draws use B-1 for spread. Keep the original drawing law, failed-draw handling and seed tree. A fixed padded draw need not equal a newly generated draw on fewer records.
- Survey replicate columns change the refit's P to base-positive AND replicate-positive. Keep full design, frozen folds and target levels. Linearized variance and refit variance remain scale times sum rscale_r times outer product of each departure from its declared centre. No extra Bessel factor. Use data/replicates.py:990-1053 and inference/replicate.py:407-432 for df. A column zero does not delete a base PSU.
- Two-phase pass weights C*w/pi exclude nonsampled rows from pass regressions. Use the cohort's positive user weights for augmented inference, sampling fits and phase-one terms. Case-control design and the augmented curve keep their native denominators. Never discard a phase-one contribution because C=0.
- Keep uncentered second moments uncentered. For fold-centered or fold-evaluated operators apply the existing formula on the positive view, scaling a globally normalized curve by m/N or a locally normalized one by m_v/N_v within fold v, never both. Retain fold mixing coefficients. Keep existing empty-fold and group-integrity guards.

### 2.3 Ratios

In longitudinal/sequential.py:3640-3695,3703-3749 use the observed cell factor exactly as at :2034-2043. For each owner and time inspect the resolved joint branches of that owner only.
A branch is certified identity if every component is absent or an explicit zero Shift or unit Scale per interventions/policy.py:2063-2066. Require every positive-probability branch to be certified, and at least one. Use the existing validated randomizer law.
On owned positive at-risk rows with valid observed cell, positive finite observed dose product and positive finite cell probability, overwrite the final numerator with that exact cell probability, after summing branches. Otherwise keep existing arithmetic and support guards.
This makes the treatment factor exactly one before censoring. Retain retention, prior products, categorical bounds and zero support. Never snap near-one values, infer identity from assigned equality on one row, or cancel a held component of a moving vector (interventions/joint_density.py:36-42).
Leave other maps including opaque callbacks on their ordinary density calculation. Keep X432's positive-row type-7 quantile, strict greater-than and precedence (longitudinal/ratio_trim.py:194-221,252-265, longitudinal/estimator.py:6284). Point joint ratios use interventions/joint_density.py:705-708 with no corresponding trim status.

### 2.4 Summaries and guards

A row share is a count over the intersected mask divided by its count. Keep probability averaging within a row. Weighted means and effective sizes retain weights. Use m/N times stored normalized weights for printed maxima in deletion units. Use the existing empty-input result of each reader, never a fabricated observation.
In the known-product guard intersect following with P before min, violation count and any. Keep strict < and >, so equality passes. Intersect the structural-zero check's own at-risk history too. Do not skip checking malformed declarations.
Keep mechanism_law required for genuinely ambiguous sample versus target laws, including selection by a zero indicator (data/known_mechanism.py:354-380,448). Renormalizing the selected rows does not establish randomization there.
In preparation check lengths, types, missingness declarations, finite input and weight validity on stored rows. Infer family, variation, treatment support, distinct-dose rules, duplicates, ranges and automatic scales on informative rows only. Apply the same column selection to all stored rows.
For inferred level dictionaries encode positive-support levels in deletion order. Fill excluded-only treatment codes with the first retained code solely in computation, retain raw input labels for provenance. Explicitly requested absent arms and zero-mass declared strata retain their existing refusals. Never substitute a different target. Preserve existing one-value exits.
Apply empirical rank and basis checks to the compact eligible design, including dimensions in tolerances. Use the same positive subset for paired arrays. Keep storage, memory pricing, input n, weight report totals, provenance and row index validation physical.

### 2.5 Sampled support

Use one shared check_sample(result, rows), changing both callers and internal tests. Read data from result. Preserve unit_count, draw_rows, child seed, whole clusters, sampling probability, no-op at limit and unknown-seed nominal preview. Never redraw, change the fitted result or fit a learner to discover support.
Compare full and sampled positive observed codes for ordinary scalar arms and encoded strata as before. For a vector or mixed node replace component tests by the following tuple check. Never join visits, include a continuous dose or cross unrelated strata.
Build F and S from complete finite categorical tuples on full and sampled P at that node, observed and event-free entering it. No categorical columns means no tuple check.
Build R from the original fit's resolved assignments on the sampled positive histories actually read by a policy. Include every policy refitted, all repeats, each applicable horizon through the node, each owned fold and positive-probability branch. Use the fit's pre-node eligibility, never require agreement at the current node. A natural branch needs only that history's observed tuple.
For point vectors read nuisance.policies.shifted indexed by component_rows and positive mixing entries (None means unrestricted). For panels use draw.replay_recipe.plans, fold owners, carry_targets(time) zipped with joint_branches and the same at-risk mask as the mechanism. Do not evaluate learned maps again. If a refit later learns a different map its own support checks still apply.
Reject exactly (F minus S) intersect R, in node then encoded lexicographic order. Decode component labels in declaration order. DataError text is “The sample lacks treatment combination (A=1, B=1) required by policy 'both' at node 2. Ask for a larger sample_limit.” Substitute names, values, policy and node, omit node suffix on point fits. First requesting policy wins ties.
Apply positive and present masks to both sides of _degenerate. Retain softer departures and existing verdict handling. A sample with no positive units uses the existing zero-total error before any learner. The joint rule is a project decision for challenge.

## 2a. Early challenge

1. Before drafting, probes/oracle.py compared a known identity and a masked bound check with physical deletion under the same bounds and trim. It reconstructed spread on retained curves and checked both stages, SDR targets and overlap indicators. Across 11 levels and contrasts the largest point discrepancy was 1.11e-16 and SE discrepancy 1.39e-17. Required gain was removal of the entire padding discrepancy. The oracle attained it. These are feasibility checks, not implementation tests. probes/joint.py independently changes only the unsupported outcome cell to .2 and .8 with identical sample likelihood. A sampled point cannot distinguish them.
2. Covered by probes/repro.py, oracle.py, joint.py, attack.py and audit.py are ordinary and excluded weights, clusters, fixed folds, three repeats, retargeting, serialization, contrasts, constant outcomes, missing support, order and weight units. The ledger below identifies refusals. Add replay, failed solves, bootstrap, replicate and empty-fold mutations in §4. No guarantee across changed nuisance fits.
3. Three hardest witnesses on BASE:
   - 15/600 jointly treated, 0/80 sampled, 12 and 9 marginal positives. Preview priced four refits. Baseline .886938, diagnostic SE .012629, generating conditional mean .666343. Gap 17.47 diagnostic SE. Both calls refused under the prototype. For H(c)=choose(600-c,80)/choose(600,80), H(15)-H(count A)-H(count B)+H(count A or B)=.113732.
   - Identity at .94, 58/960 trimmed versus none with padding, same .51458, interval absent versus [.470,.559]. Solver warnings here. In screen.py 9/20 ordinary .95 pairs flipped, 5 withheld before and 8 after. Seed 74360229 lost [.439,.528] without warning. Learner regularization can change fitted probabilities but cannot change the identity.
   - 80 excluded followers at .001 alone violated .01 and removed .49937 [.414,.584]. With estimated chances 243 followers became 323 and overlap 0 became 1/7 with warnings. Reversing the extreme moved SDR max 1.704 to 99.568.
4. Stop if the independent calculation fails at fixed nuisances, if a real moving branch is erased, or if refusal removes a supported sampled number outside the approved case. No epsilon fallback or label substitution.

## 3. Code and audit ledger

Add internal immutable observation mask to ParameterEstimate and make_estimate, None for all rows. Set at original construction (estimators/tmle.py:12165, longitudinal/estimator.py:6872,7063, inference/influence.py:5682), before omission, status and variance. Carry through replace, components, contrasts, transformed estimates, repeated draws and serialized objects. Assert matching row domains on joint operations. Pass explicitly into variance, covariance, acceleration and band helpers, never via global state.
For cluster terms reduce on active rows with contiguous recoding, then scatter zero terms for dropped groups into original group order before stacking. Keep full N divisors for full-scale terms. For multipliers draw on retained units in original order. Do not reapply the correction to an already corrected term.

probes/audit.py trace emits one TSV line per candidate with file:line, operation, source, reader group and route=max absolute point movement in original SE. None means no usable interval, unseen means no measured attribution. stderr also gives relative SE and raw movement. All 46,156 lines were searched, 9,297 executed. This overinclusive scan is not proof every predicate ran. Numbers below are paired fit effects, not causal attribution to a line. Rules apply also to unseen callers.

| BASE site | Decision, observed effect and disposition |
|---|---|
| data/validate.py:196,292,526,548,635 and data/causal_data.py:1066,1103-1118,1176 | Dictionary, family, duplicate and domain. Excluded 7 turned binary into Gaussian and refused a classifier. Excluded arm 2 replaced ate with multi-arm keys. Apply §2.4 before encoding. Constant binary refused both. |
| longitudinal/data.py:2087,2166,2241,2259,3028,4784,5055,5107 | Baseline, visit, family and level support. Repeat P over visits in the same flatten order. LTMLE <3e-15 SE. |
| data/validate.py:607-632, data/weighting.py:337,493,753, data/causal_data.py:1992-2021, longitudinal/data.py:2763,2813 | Keep raw counts and normalization on subset. Scaling by 7 or reversing changed ATE <5e-15 SE. Use positive_rows, treating None as all. |
| estimators/tmle.py:8710,8742,13836, longitudinal/estimator.py:13971, learners/crossfit.py:1263,1485 | Generate ordinary splits on P with same seed and stratification, scatter back, attach excluded members to their cluster, otherwise first fold. Preserve supplied partitions, validate positive training and held-out mass. Keep design PSU balance and cohort splits. Three repeats moved .0121 SE with a redraw, <6e-15 fixed. |
| learners/_fitting.py:811-818, estimators/_nuisance.py:1549, estimators/tmle.py:8094,9176 | Screen classes and learner inputs on positive training rows, retain predictions on aligned rows. Keep passed loss units. No promise for penalty or internal CV. |
| fluctuation/_score.py:160,659,695, fluctuation/_basis.py:181-204, fluctuation/iterative.py:911-919,1450, one_step.py:464 | X423 owns score units, fold share and joint directions. Keep weighted sums. Intersect separation, pinned fractions and extrema with P, including iterative.py:1101,1501,1607 and one_step.py:523-568. X423 report measured .0437 SE before its repair. |
| estimators/targeting.py:956,1061,3476, effect_modification.py:78-86, estimators/_projection_rank.py:138,441 | Gram, saturation and rank on positive informative rows. Keep existing positive fold check. Projection 4.81e-14 SE. |
| estimators/ctmle.py:4093,5471,5695,6292-6319, estimators/_ctmle_derivative.py:191-212 | Compact and rescale curve before streamed and direct covariance penalties, apply P to maxima, RMS and equality. Keep fold-risk averaging. Ordered raw 7.78e-16, survival raw 6.28e-15, neither supplies SE. |
| estimators/ep.py:1715-1725,2096 and estimators/dose_response.py:1137-1151 | EP sizes, rank and clipping use P. Prediction delta 1.84e-10 or less. Dose support already positive, keep, 2.74e-13 SE. |
| estimators/tmle.py:9934,9990,12244,12945 and estimators/base.py:2898 | Restrict overlap, missingness and observed codes, retain weighted stratum algebra. Point 2.01e-15 SE, multi-arm zero. No point cumulative-product refusal. |
| estimators/iptw.py:736,806 and estimators/targeting.py:245,3476 | Weighted means unchanged. Adaptive IPTW raw 4.45e-16. DR .0001341 SE on BASE, require X423 before assessing residual. Ranking ordinary/CT <2.1e-15, DR <7.7e-9 SE. |
| longitudinal/sequential.py:1181-1200,1734,2921,2974,2993,4434,5597 | Risk and support masks, bound refusal and constant target use P. See witness 3. Keep structural histories for prediction. |
| longitudinal/estimator.py:4555,6447,6556,13291,17274,17633 | Truncation maximum, admits-small, sparse curve, warnings, replay counts and guard use the same retained rows. Preserve the existing precedence. |
| validation/longitudinal.py:901,936,957,1009-1046,1158-1164,1201,1700,1752,1798,1895,2001 | Mask assignment, followers, ratio, extrema, SDR, tilt and nuisance reports, including effective size inputs. Trim share already masked. SDR <3e-15 SE, IPSI zero. |
| longitudinal/sdr.py:267,851-852,904 and longitudinal/ipsi.py:672 | Restrict both path totals at held-out aggregation. SDR bound share 0 to .15595. |
| longitudinal/hazard.py:3301,3485,4113,4466,4988,5125,5273 | Keep weighted scores and imported X423 positive metric, restrict pinned and finite-difference maxima. X423 report measured .18671 SE capped before repair. |
| longitudinal/baselines.py:591, gformula.py:498,1177,2382, structural.py:833,1213,3650, blip.py:1823 | Mask support and rank, leave weighted identities and simulation axis alone. G-computation, IPW, g-formula, SNMM and blip <1.6e-14 SE, analytic regimen <1.6e-12. |
| inference/cluster.py:478-495,597-625,839-860,1410-1425, inference/influence.py:1287,1411-1416,1876,5551,5890,6329 | Apply §2 before every status including withheld plugin and before repeat combination. Row .04766378 to .04765668, available cluster stable .04383386, trimmed cluster .02258966 to .02257611. |
| inference/results.py:915-990,1997, inference/multiplier.py:845,963, inference/cluster_jackknife.py:384,638 | Joint spread, median, bands and delete-one. Keep positive jackknife membership. Check diagonal equality. Matched cluster SE relative shift <4e-15. |
| validation/nuisance.py:1659-1687,1742,1928, validation/_weight_calibration.py:876,914, validation/_weight_longitudinal.py:479,501 | Intersect before inverse maximum, bins, ranks and clipped shares. Apply to observed and predicted arrays together. Diagnostic readers do not feed points. |
| validation/_sampled_refute.py:230-262,322-439, validation/refute.py:7029, validation/_planned_refits.py:865 | §2.5. Same seed on 360 vs 420 physical rows changed sample .30641 to .29418, .2675 full SE. Different random samples are expected. Keep drawn units for placebo, subset and checkpoint records, apply P inside checks and refits. |
| study.py:1178,1393, longitudinal/drift.py:1354, survival/engine.py:1038, survival/longitudinal.py:870 | Mediation, external-trial adaptive and survival DR refused weights. Continuous-time interfaces have no weight argument. Leave unchanged. |

## 4. Tests

Replace the predicted padding shift in tests/unit/test_estimator_invariances.py:941-981,1074 with deletion equality. Extend the existing parametrization at :1116, one paired test per kind using :809-891. Include clustered and multi-arm. Exercise refusals separately. Run every interpreter.
Use deterministic scale-invariant learners, fixed assignments and the existing 60 copies, plus an excluded extreme and an all-zero cluster. Compare keys and recursively compare every exported field, frames, warnings, diagnostics, cautions, plots' source tables, covariance, bounds, plugin fields, bootstrap and saved round trip. Exact discrete values, equal NaNs, numeric atol 1e-9 and rtol 1e-7. Align retained rows and IC/N, verify excluded contributions zero. Independently assert physical metadata and sample identities. Never silently skip new keys.
Measured paired construction and estimate export keys 19.42 CPU seconds, budget 30 seconds serial for this sweep, replacing existing pairs. Full export assertions and actual CI wall time unmeasured.
Add the §2a failures and opposite mutations. Keep genuine trim one representable step above threshold, mixed cap plus moved earlier dose, censoring .8 giving 1.25, owner-specific random branches, real positive out-of-bound follower and exact endpoints. Test replay and fixed-bound omission on both sides.
Use IC (0,1,2) versus (0,2,4,0,0,0), variances 1/3 and 7/15 today, both 1/3 after repair. Test a zero residual with weight, cancelling cluster, singleton, unequal masses, strata, split covariance, compressed bootstrap versus expansion and unconverged plugin. Retarget each repeat and reload.
In tests/unit/test_refute_sampled.py:426-492 test a lost required pair, unused pair, marginal loss, excluded-only code, zero-only copy, zero branch, fold owner, cluster and sampled covariate collapse. Assert zero refits and draw identity. Keep a positive condition showing the check runs.

## 5. Studies

probes/studies.py reads registered modules and committed CSV rows without a draw. 253 registrations, 4,260 summary and 421,129 property rows. 204 module sets mention weights, including numerical helpers. These are not 204 zero-weight studies. No ordinary zero-weight law identified. Five registrations use internal zeros in 12 subject summary and 32 property rows. Counts are design exposure, not changed verdicts.
260 absent property files including property-replicates.parquet and few-cluster property-moments, looks, lost and audit parquet files prevent per-draw verification. Static calls can miss indirect construction. No assertion that all 253 were dynamically replayed.

- Repair 1. Seven JointPolicy module sets, two ratio_trim sets, intersection zero. option-ratio-trim and option-ratio-trim-hazard have 15 and 57 property rows. No mixed identity trim gate. Moving maps unchanged.
- Repairs 2-4. In tests/studies/replicate_weight_designs.py:59-74 BRR drops half, Fay keeps positive mass. JKn drops one PSU. The refit operator reads finite values and eligibility, never the refit's numeric SE (inference/replicate.py:1054-1084). Preserve frozen folds and learner units at estimators/tmle.py:6490 and longitudinal/estimator.py:9074-9092. Thus pure SE and printed-count gate shifts are zero. No declared product on these longitudinal refits.
- replicate-weight-tmle properties.csv, BRR/JKn refits respectively, SE ratios and coverage. A15 .98190/.94708 and .97190/.94492, A31 .98737/.95033 and .98075/.94833, A31m .97971/.94379 and .95758/.94026, A63 .99703/.95089 and .99312/.95000. All zero withheld. Smallest lower SE endpoint .94136. Stand with note.
- replicate-weight-ltmle L31 BRR .99078/.92732 and JKn .98192/.94268. At n=2480 the automatic lower bound is .01 even at maximum effective n (utils/bounds.py:533-543,636), so admits-small cannot change. No declared probabilities (tests/studies/replicate_weight_ltmle.py:215-226,411). BRR withheld 95/5600, allowance 106, coverage lower .91793 vs .90. JKn withheld zero. Stand with note. Recheck any new failed refit, especially separation, before release.
- replicate-thin-projections refit_msm JK1, V and a_V each corrected and first_order, four reporting rows of 2000, no gate. Stand with note (tests/studies/replicate_thin_projections.py:209-210).
- two-phase-tmle and two-phase-tmle-small, case_cohort and shift times augmented declared, parametric and booster, six subject summary rows each. Larger study also has gated, noise_control and shrunken_se_control for each, 18 rows. estimators/two_phase.py:1767-1787,1837-1852 uses zeros inside passes only. Final cohort spread unchanged. Reweighted arms already subset (tests/studies/_two_phase_tmle_law.py:451-459). Stand, note any changed diagnostics.
- Repair 5. Only refuter-sampled, 143 property rows, binary treatment without weights (tests/studies/refuter_sampled.py:341,401,447). No tuple or zero loss change. Zero gate shift. All other results stand absent a demonstrated change.

Use docs/development/method-benchmarking.md:680-704. No targeted red or evidence of invalidation. Record moved studies in tests/canonical/recorded-before.md. If a changed status, point or refit failure can consume a margin, stop release and reassess the affected cell. Never count a withheld draw as covered.
No new functional, variance term, pairing, tuning default or threshold. This restores an existing finite-sample formula on its intended domain. No new study, comparator, ladder, power calculation or rerun, 0 CPU-hours requested. Screen 15.04 CPU seconds. No registered stream drawn.

## 6. Plots and assessment

No new class, engine, method, estimand, option, support key or KINDS entry. Keep the existing matrix. Draw current interval, overlap and stage plots from corrected exports. Sampled calls change as above. Nuisance, score, weight, calibration, interval checks and sensitivity readers use the same domain for empirical inputs and corrected estimates for SEs. Keep their existing capability decisions and resampling units.

## 7. Docs

Correct data/weighting.py:150-160 and data/validate.py:617. Update docs/technical-reference/{inference,replicate-weights,point-treatment-tmle,longitudinal-tmle,validation-methods}.md, docs/user-guide/refutation.md:571-588, docs/architecture-invariants.md and docs/development/releases.md.
Explain conditional counting, raw n, group df, sample law and support message. Users choose and validate learners. Penalties depending on total normalized mass, trees counting examples, boosting, internal CV and randomized learners may move. For exact deletion remove excluded rows before fitting and regenerate partitions. Do not promise learner invariance. No X436 entry found in docs/roadmap.md.

## 8. Independently readable commits

1. After X421, X422, X432 and codex/x423, add domain propagation, preparation and fixed-fold tests. Require X423 direct representer filtering, fold share and joint and hazard conversions (4776791c0,92f70dc40,bdb6e610e). Do not apply them twice.
2. Spread and covariance with design exceptions and docs. Reconcile X396 b825d47a0 shared follower variance and complete split medians. Correct each base variance before adding the existing allowance.
3. Identity, known-product and replay tests. Preserve X385 b3db01331 hazard cell ownership, constant outcomes, policy folds and protected contrasts.
4. Diagnostic counts and sweep. Feed X413 positive arms, events, followers, clusters, tail terms and clipped shares for thin_data, poor_overlap, limits_bind and not_solved inputs. Refresh after variance replacement (8a62c1d0f). No label-only edits.
5. Sample guard, preview, tests, assessment docs and evidence notes. Challenge before coding, independent review of finished change. Branch log integration above is not a merge test.

## 9. Open questions

Keep the approved required-only test on sampled histories. Do not refuse losing an unused tuple. Keep conditional spread distinct from full survey df. Keep external-learner differences documented. Require review of the design exceptions and unseen audit sites before implementation.
