# X444 · Count followers of mixed longitudinal plans
Rev 1, 2027-01-02

## 0. Sources read

BASE 283c6af01b0fb3f4743d9e4a44bac4f3d74c4980. Library citations below start at src/cleverly. No external theorem is invoked.
- longitudinal/regimen.py:1036,1152,1235 and data.py:2478,3373 give support, collapse and observation timing. sequential.py:1297,5950 distinguishes a branch weight from an observed-arm ratio.
- inference/cluster.py:429,1904,1927,2006,2065,2266,2518 defines the sandwich, arm gate, count, guard and reference. docs/technical-reference/inference.md:2688 calls the finite-sample choices conventions.
- tests/studies/few_cluster_longitudinal_designs.py:188,450,525,594,1121 gives plans, contrasts and saved rows. docs/development/method-benchmarking.md:745–779 governs reruns. Row evidence is in evidence/plan.
- Read the scope, planning, science, early challenge, study and caution rules. Branch logs identify X385 b3db01331, X396 b825d47a0 and X413 be5b42774. Their changed source blobs were unavailable in the lean checkout. Integration points below are BASE anchors.

## 1. Scope

Repair the cluster reference for longitudinal levels and regimen contrasts. Apply the existing three-effective-cluster guard, including loss of previously shown intervals. No new option, refusal, label, caution threshold or nuisance calculation. Retain existing unsupported-input messages. No change to point estimation, influence curves or variance formulas.

## 2. Rule and argument

For each contributing plan with a fixed assignment or rule through the reported horizon, supply one mask per visit containing the people still observed before that visit who have matched all fixed assignments and stayed on the plan's support through that visit. Concatenate those masks across plans, skipping fully drawn plans individually, and let the existing weighted effective-cluster calculation and all its downstream rules operate unchanged.

For first treatment A fixed at 1 and second B drawn with probability q, let m(L,B,W) be the conditional outcome mean under A=1, V its q average, H its average over L given W,A=1 and ψ=E H. Assume consistency, conditional exchangeability, positivity, independent sites and no interference. Iterated conditioning identifies ψ. Write g=P(A=1|W), p=P(B=1|W,A=1,L).
Varying baseline, intermediate and outcome laws gives the curve
H−ψ + A/g [V−H + q(B)/p(B) (Y−m) + T],
where q(B),p(B) denote observed-arm masses. T=0 for known q or declared p. For q=2p/(1+p) with estimated p, dq/dp=2/(1+p)², giving T=2(B−p)[m(1)−m(0)]/(1+p)² (longitudinal/ipsi.py:222).
Every site can contribute H−ψ. Only followers carry later innovations. A zero q(B) removes the outcome residual, not necessarily earlier information. Reversing the order restricts only the second prefix. Keep every site in the sandwich. The count is a design diagnostic, not the number of nonzero scores. No new linear remainder or interval theorem. Existing nuisance conditions and withholding stand.

Choose positive support at drawn visits, then the existing concentration correction on observation weights. Do not substitute Kish weights from q/p. They would change the meaning for fully drawn and fixed plans and ignore earlier terms. With eight eligible sites and observed levels cycling 0,1,2, policy (.4,0,.6) gives five sites and policy-mass Kish 4.8. At (.4,10⁻¹²,.6−10⁻¹²) support gives eight versus about 4.8. Accept this discontinuity. Extreme probabilities can still concentrate information.

## 2a. Early challenge

1. Can it help? On the scope law with 24 equal sites, eight treated and 30 people each, challenge.py used 3,000 paired fresh draws, root 44426271, truth 0.603712 by quadrature. IPSI hits rose 2730→2828 and declared-mechanism LTMLE 2731→2831 against 2850 nominal. Oracle one-step means with true regressions and identical site variance and references went 2867→2960 and 2876→2961. They already covered well. Width rose 18%. Fitted IPSI mean SE 0.05600 still trails SD 0.06106. No calibration claim.
2. Routes are specified in §§3–4. Refits recompute, saved results reuse, split aggregation retains its existing precedence. Keep empty-cell, failed-solve, constant and stronger withholding decisions. No direct baseline strata argument.
3. Hardest cases were four treated sites of relative sizes 5,1,1,1 among 20 further unit sites (16.333→2.286, interval lost), three equal treated sites (df 1, IPSI [−0.02109,1.19172]) and the tiny probability above (5→8). In grid.py, a separate saturated known-mechanism check at 4/24 widened 107.5% for 82.6%→96.9% coverage. At 12/24 and 20/24 width rose 7.4% and 1.3%, at 10/60, 30/60 and 50/60 it rose 17.7%, 4.5% and 0%, at 40/240, 120/240 and 200/240 it stayed fixed.
4. Stop if fixed controls move, all-drawn levels acquire arms, any fit's point or raw curve changes, the paired gain disappears or the reference bypasses the guard. Do not tune thresholds.

## 3. Implementation

Replace the early return at longitudinal/estimator.py:6363 with one shared per-fit prefix reader. Return no arms without clusters. Scan only 1…fit.horizon. Classify from the resolved fit, in this order.
- Held identity nodes (data.py:2396) require node_present and do not establish a fixed visit. At a modified or tilt node identified by DynamicRegimen.is_mtp/is_tilt (regimen.py:360,393), use node_present. The natural treatment enters the policy even when its residual ratio is zero. Never index branch weights by dose, compare to the shifted dose or multiply ratios. This includes continuous and joint policies. A Stochastic density at a continuous node still refuses (regimen.py:2162).
- Otherwise a non-None fit.policy[t−1] means require presence and strictly positive evaluated density at the observed code, indexing present rows only. No tolerance, clipping, product or callback. An empty tuple means no such entry. A collapsed one-hot policy uses its resolved assignment (regimen.py:1295).
- Otherwise compare observed treatment with assignment_matrix(fit.assignment,n,T)[:,t−1] exactly as data.py:3380. This is a fixed visit. Keep fixed-only masks byte-identical. Intersect cumulative matches with uncensored_through(t−1), never current retention. Later missing treatments exclude earlier events from later prefixes. Emit every prefix, including before the first fixed visit, only if a fixed visit exists through the horizon.
- Use the tilt declaration even if no density is attached. X440 must retain the (1, tilt) count of eight with or without attached probabilities (estimator.py:5365, gformula.py:2686). Fully drawn levels use design mass alone.

At estimator.py:7155,7221 pass all retained masks together, including duplicates, to _effective and the same tuple to _cluster_reference at :7284. Keep the joint heterogeneity gate (0.001), zero-weight exclusion, minimum over debiased prefix counts and design, curve cap and raw K<3 guard. Empty arm with zero corrected denominator gives infinity as today. Keep design-level status unchanged.
Separate the descriptive sampled_clusters test at :6417 from bool(_follow_arms). Preserve its old predicate (no non-None policy entry and no node_ratio) and :6434 event handling. It measures observed outcomes, not prefix support. MSM at :8668 uses the shared masks only for its existing floor checks. Keep :8762 coefficient reference and deciding units. Do not enable clustered policy_weighted (:744).
Use existing contributors (:6106), never parse names. Carry per-name scalar facts in _Reported and LongitudinalRepeat (:12831) only when the old reader discarded the arms and they lower design K. Record the binding plan and visit (minimum arm count after the joint gate, contributor then visit order on ties), K, R distinct positive-weight sites in that mask and B such sites using only fixed matches and observation through the same prefix. For repeats select minimum K, earliest tied split. Do not overwrite median df or synthesize a median K.
Keep median and refit precedence (:10701,13418,17270, inference/influence.py:6667), replicate design df, jackknife, post-fit delta contrasts and bands on their existing readers. Check X385's fitted-policy and hazard ownership before merging and X396's contrast variance path without modifying either.

### User text

Pass per-name reasons from longitudinal/_summary.py:1396 to _summary/_estimates.py:561. At :726 group by status and reason. For no_cluster_variance_plugin caused by design K≥3 and new K<3 replace the generic reason and count, retaining the diagnostic label.

“Plan {plan}, through visit {t}. People in {B} clusters followed the fixed treatment while still observed. {R} clusters contributed after the policy was applied. Their weights give {K} effective clusters. Fewer than three effective clusters carry this information, so no confidence interval is available. Report the estimate alone or collect data from more independent clusters that follow the plan.”

BASE prints no separate caution. Retain its shown status and label handling (:776). Supply X413's existing thin_data / few_clusters reader with the same facts at estimator.py:7502. Only when that reason fires on a shown interval use once

“Plan {plan}, through visit {t}. People in {B} clusters followed the fixed treatment while still observed. {R} clusters contributed after the policy was applied. Their weights give {K} effective clusters. The interval uses {df} degrees of freedom and is wider because so few clusters carry the information. It can still miss too often. Collect data from more independent clusters that follow the plan.”

If another cap already gave the final df, shorten the widening sentence to “The interval uses {df} degrees of freedom.” Use the final reported df. Compare to the same estimate with design-only arms for the widening sentence. Use two decimals stripped of trailing zeros, “just under 3” for a sub-three K rounding to 3, singular for one and “Split {s}. ” before repeated notes. Name each estimate once.

## 4. Red tests

Add tests/unit/test_longitudinal_mixed_clusters.py in the appropriate tier. Use independent site sums on enumerated W,L,B,Y cells with 24 sites and 30 rows each, and reproduce the asymmetric comparisons in routes.py. Assert raw score, point and plug-in variance invariance, not just a printed status.
- Fixed (1,1) and (1, tilt) give K=8, df=6. G-formula known policy, IPSI, LTMLE, SDR and sequential IPW must lose the 24/22 fallback. Tilt factor 500 still gives eight. Reject a test of policy presence alone.
- Swap order with B=1 at ten sites, expect 10/8. Two drawn visits retain 24/22 even on the three-level control. Test zero versus tiny and one-hot collapse, catching assignment-only and tolerance errors. Shift .2 at visit two gives 8/6 despite ratios 0.397–1.877. Two shifts give 24/22.
- Remove two treated sites after visit one, expect 8 then 6, df 4. An event before visit two must still count at visit one. Zero one site's weight, expect 7/5. Double it instead, expect 81/11. Permute rows and map Y to 5+10Y, unchanged K. These catch current-node censoring, raw counts and scale dependence.
- Five folds, refit, three five-fold splits and serialization retain 8/6 per draw. Combined df 6. A constant Y=1 stays withheld. Unsupported strata raises TypeError. Two treated sites lose inference, three retain df 1. Check the unequal four-site reason and diagnostic SE. Mutate the guard to use raw sites.
- Plans with counts 8 and 16 give contrast 8/6. Fully drawn versus fixed gives 8/6. Catch whole-tuple fallback and last-plan wins. MSM control retains 24 and slope df 13.63269. Verify both summaries, reload, an existing unsolved fit, a bound replay and no duplicate caution after X413.

## 5. Studies

No registration or rerun, 0 CPU-hours. Same critical-value formula and guard, no new estimator, threshold or supported claim. Timed challenge and grid cost 0.052 CPU-hours. No new gate or power calculation. Never reuse these draws for registration.
Update tests/canonical/recorded-before.md:96 and the corresponding few-cluster-longitudinal-designs evidence note. The stochastic entries already license no sub-40 claim (_longitudinal_floors.py:246–273). Preserve historical reds and limits. Do not use historical passes for the corrected reference.
cells.py and cells.csv.gz name every stochastic stem and both published arms. For 15,684 contrasts D→min(D,F), F the fixed prefix bound. All 8,074 drawn means including 3,105 with zero middle probability retain D. Equal D=J, otherwise D=(Σn)²/Σn² for site sizes n. No new missing fits. Withheld draws miss coverage and leave shown ratios. Of the contrasts 7,457 joint passes are protected, 211 can only widen, 5,970 retain the coverage gate with ratio uncertainty and 2,046 remain exposed. The audit flags 213 possible coverage reversals, not confirmed failures. Exact numerical K is unavailable where site totals and masks were not saved. See study-reading.md.
The study primary compares a deterministic rule to never (tests/canonical/few_cluster_longitudinal_designs/regenerate.py:9). Clustered SDR is static (longitudinal_sdr_properties.py:629). Mixed LB6 has no clusters, clustered LBC is static (_inverse_weight_longitudinal_laws.py:155). Repeated clustered fits are static (longitudinal_repeated_crossfit.py:471). No mixed clustered IPSI, g-formula or IPW registration found. MSM's component plans are individually fixed or fully drawn. No other recorded-before edit.

## 6. Plots and assessment

No new class, method, engine, target, support key, plot kind or exemption. Existing plots, refutation, validation and sensitivity consumers inherit final availability and intervals. Test a shown forest row and a withheld row, plus a refit. No new capability.

## 7. Documentation and release

Update docs/user-guide/longitudinal.md:384, docs/technical-reference/inference.md:2695, longitudinal-tmle.md and method-evidence/few-cluster-longitudinal-designs.md:181. No X444 entry exists in docs/roadmap.md.
Release note — “Clustered longitudinal estimates now count the sites following fixed visits even when other visits use a policy or odds tilt. Intervals can widen. Below three effective sites the estimate remains available without an interval.”

## 8. Order

Independent plan challenge first. Reconcile X385, X396, X413 and X440, add failing tests, implement the reader and text, verify unchanged paths and evidence, then independent implementation review. No study launch.

## 9. Open questions

The guard is a working decision. The review may reopen it. Keep all-drawn levels unchanged, including structural zeros. Accept the positive-support discontinuity as a limitation of this design count. Reassess the historical contrasts before any future calibration claim.
