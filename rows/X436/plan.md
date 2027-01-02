# X436. Which observations decide a fit?
Rev 2, 2027-01-02. BASE 327146d171eed9694d2605e7eac592d2d1067ce6.
The independent review overrides rev 1. X437 already refuses an arm without weight.
Keep labels, gates, thresholds, law, partitions, learner inputs, outcome family, levels and multiplier bands.
No new caution under guide/cautions.md. Only the changes below are in scope.

## 1. Scope
Repair the five examples in scope.md. Point fits share the spread and sampled support repairs.
They have no longitudinal cumulative bound refusal, SDR recursion or mixed ratio trim decision.

## 2. Rule
N is stored row count. P is raw observation weight > 0, strictly, before normalization. Intersect P with the reader's existing risk, observation, ownership and training or validation mask. Never infer P from a zero score, outcome, propensity, clever covariate, derivative, policy difference or fitted residual.
Keep the all-positive path byte-for-byte where possible. For ordinary tilt weights w, target the existing functional at Q=wP0/E(w), where P0 denotes the original law. Consistency, exchangeability and positivity are needed under Q.
Conditioning P0 on w>0 divides both numerator and denominator by Pr(w>0), leaving Q unchanged. Differentiating the normalized contamination path gives w/E(w) times the ordinary Q influence curve.
Thus u_i=IC_i/N is unchanged by padding when nuisance predictions and assignments are fixed. The stored mean-one weights and IC retain their N scale.
No new nuisance or index. The original remainder and its restrictions survive, including existing withheld statuses. A binding trim still permits a term linear in outcome error and gets no interval. Exact identity adds no such term. No new DR guarantee.

For m iid contributions U with variance v, sum(U-mean U)^2 equals sum(U-EU)^2 minus m(mean U-EU)^2. Expectations are mv minus v. Thus the estimated variance of the sum is m/(m-1) times the centered sum of squares.
Apply this convention to independent retained contributions. It corrects estimating their mean from those same units. It does not prove exact unbiasedness with fitted nuisances or unequal random weights.
For m=sum(P), compute covariance as m/(m-1) times the cross-product of u[P] after subtracting each retained column mean. For nonzero means, recenter before squaring. Do not just multiply the old variance. Require two units by the existing too-few-units path.

Store one count m per estimate. Use the full sums of u=IC/N and v over aligned rows.
Covariance is (sum uv - sum u sum v/m) m/(m-1), since excluded terms are exactly zero.
Use the existing arithmetic at m=N. No masks on estimates, domain matching or compaction.
Within a fit the joint vector shares m, also outside an embedded subgroup. A separately fitted
subset counts its own positive rows. Preserve existing cross-fit combination conventions,
using each fit's own count for its own variance. Preserve m through transforms and saves.
Keep available clustered calculations. Supply the missing centring mass for withheld longitudinal spread.
For random survey domains West, Berglund and Heeringa (2008), Stata and R survey retain the design.
The conditional correction is larger for independent observations or unstratified clusters.
Dropping PSUs can change stratum centres. Use full-design replicate weights there.

### 2.2 Designs

- Frequency weights mean independent copies. Expansion gives m=sum counts, mean=sum c_i D_i/m and variance=sum c_i(D_i-mean)^2/[m(m-1)]. Zero copies contribute nothing. Retain public count-weight refusal (data/weighting.py:402-410,462). Integer probability weights are tilts.
- A bootstrap sample counts each retained occurrence, a redrawn cluster gets a fresh occurrence code. Compressed draws equal expansion. Across B finite draws use B-1 for spread. Keep the original drawing law, failed-draw handling and seed tree. A fixed padded draw need not equal a newly generated draw on fewer records.
- Survey replicate columns change the refit's P to base-positive AND replicate-positive. Keep full design, frozen folds and target levels. Linearized variance and refit variance remain scale times sum rscale_r times outer product of each departure from its declared centre. No extra Bessel factor. Use data/replicates.py:990-1053 and inference/replicate.py:407-432 for df. A column zero does not delete a base PSU.
- Two-phase pass weights C*w/pi exclude nonsampled rows from pass regressions. Use the cohort's positive user weights for augmented inference, sampling fits and phase-one terms. Case-control design and the augmented curve keep their native denominators. Never discard a phase-one contribution because C=0.
### 2.3 Ratios

In longitudinal/sequential.py:3640-3695,3703-3749 use the observed cell factor exactly as at :2034-2043. For each owner and time inspect the resolved joint branches of that owner only.
A branch is certified identity if every component is absent or an explicit zero Shift or unit Scale per interventions/policy.py:2063-2066. Require every positive-probability branch to be certified, and at least one. Use the existing validated randomizer law.
On owned positive at-risk rows with valid observed cell, positive finite observed dose product and positive finite cell probability, overwrite the final numerator with that exact cell probability, after summing branches. Otherwise keep existing arithmetic and support guards.
This makes the treatment factor exactly one before censoring. Retain retention, prior products, categorical bounds and zero support. Never snap near-one values, infer identity from assigned equality on one row, or cancel a held component of a moving vector (interventions/joint_density.py:36-42).
Leave other maps including opaque callbacks on their ordinary density calculation. Keep X432's positive-row type-7 quantile, strict greater-than and precedence (longitudinal/ratio_trim.py:194-221,252-265, longitudinal/estimator.py:6284). Point joint ratios use interventions/joint_density.py:705-708 with no corresponding trim status.


### 2.4 Counts
Intersect declared-chance followers with positive rows. Count followers, overlap shares and SDR
targets on positive rows, retaining existing denominators within each row and strict bounds.
### 2.5 Sampled support

Use one shared check_sample(result, rows), changing both callers and internal tests. Read data from result. Preserve unit_count, draw_rows, child seed, whole clusters, sampling probability, no-op at limit and unknown-seed nominal preview. Never redraw, change the fitted result or fit a learner to discover support.
Compare full and sampled positive observed codes for ordinary scalar arms and encoded strata as before. For a vector or mixed node replace component tests by the following tuple check. Never join visits, include a continuous dose or cross unrelated strata.
Build F and S from complete finite categorical tuples on full and sampled P at that node, observed and event-free entering it. No categorical columns means no tuple check.
Build R from the original fit's resolved assignments on the sampled positive histories actually read by a policy. Include every policy refitted, all repeats, each applicable horizon through the node, each owned fold and positive-probability branch. Use the fit's pre-node eligibility, never require agreement at the current node. A natural branch needs only that history's observed tuple.
For point vectors read nuisance.policies.shifted indexed by component_rows and positive mixing entries (None means unrestricted). For panels use draw.replay_recipe.plans, fold owners, carry_targets(time) zipped with joint_branches and the same at-risk mask as the mechanism. Do not evaluate learned maps again. If a refit later learns a different map its own support checks still apply.
Reject exactly (F minus S) intersect R, in node then encoded lexicographic order. Decode component labels in declaration order. DataError text is “The sample lacks treatment combination (A=1, B=1) required by policy 'both' at node 2. Ask for a larger sample_limit.” Substitute names, values, policy and node, omit node suffix on point fits. First requesting policy wins ties.
Apply positive and present masks to both sides of _degenerate. Retain softer departures and existing verdict handling. A sample with no positive units uses the existing zero-total error before any learner. The joint rule is a project decision for challenge.


## 3. Code in order
1. inference/cluster.py:429,1374, influence.py:2448,5682 and results.py:842,1997.
   Pass counts at estimate creation through transformations and repeated splits.
2. longitudinal/estimator.py:7068. Supply centring for withheld curves.
3. longitudinal/sequential.py:3640-3749. Certify identities as in §2.3.
4. sequential.py:2974. Restrict the bound check.
5. sequential.py:1181, estimator.py:6447 and validation/longitudinal.py:1009,1158. Correct counts.
6. validation/_sampled_refute.py:394 and both callers. Apply §2.5.

### Audit retained from rev 1
Unseen sites stay outside the build without a differing pair. Original locations for follow-up only.
- data/validate.py:196,292,526,548,635 and data/causal_data.py:1066,1103-1118,1176
- longitudinal/data.py:2087,2166,2241,2259,3028,4784,5055,5107
- data/validate.py:607-632, data/weighting.py:337,493,753, data/causal_data.py:1992-2021, longitudinal/data.py:2763,2813
- estimators/tmle.py:8710,8742,13836, longitudinal/estimator.py:13971, learners/crossfit.py:1263,1485
- learners/_fitting.py:811-818, estimators/_nuisance.py:1549, estimators/tmle.py:8094,9176
- fluctuation/_score.py:160,659,695, fluctuation/_basis.py:181-204, fluctuation/iterative.py:911-919,1450, one_step.py:464
- estimators/targeting.py:956,1061,3476, effect_modification.py:78-86, estimators/_projection_rank.py:138,441
- estimators/ctmle.py:4093,5471,5695,6292-6319, estimators/_ctmle_derivative.py:191-212
- estimators/ep.py:1715-1725,2096 and estimators/dose_response.py:1137-1151
- estimators/tmle.py:9934,9990,12244,12945 and estimators/base.py:2898
- estimators/iptw.py:736,806 and estimators/targeting.py:245,3476
- longitudinal/sequential.py:1181-1200,1734,2921,2974,2993,4434,5597
- longitudinal/estimator.py:4555,6447,6556,13291,17274,17633
- validation/longitudinal.py:901,936,957,1009-1046,1158-1164,1201,1700,1752,1798,1895,2001
- longitudinal/sdr.py:267,851-852,904 and longitudinal/ipsi.py:672
- longitudinal/hazard.py:3301,3485,4113,4466,4988,5125,5273
- longitudinal/baselines.py:591, gformula.py:498,1177,2382, structural.py:833,1213,3650, blip.py:1823
- inference/cluster.py:478-495,597-625,839-860,1410-1425, inference/influence.py:1287,1411-1416,1876,5551,5890,6329
- inference/results.py:915-990,1997, inference/multiplier.py:845,963, inference/cluster_jackknife.py:384,638
- validation/nuisance.py:1659-1687,1742,1928, validation/_weight_calibration.py:876,914, validation/_weight_longitudinal.py:479,501
- validation/_sampled_refute.py:230-262,322-439, validation/refute.py:7029, validation/_planned_refits.py:865
- study.py:1178,1393, longitudinal/drift.py:1354, survival/engine.py:1038, survival/longitudinal.py:870

## 4. Tests
Replace the predicted padding shift in test_estimator_invariances with deletion equality on fixed folds.
Compare estimates, IC/N, exact excluded zeros, SE, covariance, intervals and statuses, including clusters.
Use atol 1e-9 and rtol 1e-7 for rounding. Compare unaffected routes with BASE exactly.
Add the scope failures and opposite mutations. Keep genuine trim one representable step above threshold, mixed cap plus moved earlier dose, censoring .8 giving 1.25, owner-specific random branches, real positive out-of-bound follower and exact endpoints. Test replay and fixed-bound omission on both sides.
Use IC (0,1,2) versus (0,2,4,0,0,0), variances 1/3 and 7/15 today, both 1/3 after repair. Test a zero residual with weight, cancelling cluster, singleton, unequal masses, strata, split covariance, compressed bootstrap versus expansion and unconverged plugin. Retarget each repeat and reload.
In tests/unit/test_refute_sampled.py:426-492 test a lost required pair, unused pair, marginal loss, excluded-only code, zero-only copy, zero branch, fold owner, cluster and sampled covariate collapse. Assert zero refits and draw identity. Keep a positive condition showing the check runs.


A required tuple held only at zero weight must fail in the original fit.
Mutate the count, excluded curve, centring, identity certification, follower filter, count masks and tuple guard.

## 5. Studies
Static audit of registrations and replicate readers only. No new study, draw or rerun.
The three replicate designs consume refit points. Both two-phase studies retain cohort inference.
Check joint trim exposure and sampled refutations separately.

## 6. Assessment
Keep existing capabilities and plot sources. Check corrected exports.

## 7. Docs

Correct data/weighting.py:150-160 and data/validate.py:617. Update docs/technical-reference/{inference,replicate-weights,point-treatment-tmle,longitudinal-tmle,validation-methods}.md, docs/user-guide/refutation.md:571-588, docs/architecture-invariants.md and docs/development/releases.md.
Explain conditional counting, raw n, group df, sample law and support message. Users choose and validate learners. Penalties depending on total normalized mass, trees counting examples, boosting, internal CV and randomized learners may move. For exact deletion remove excluded rows before fitting and regenerate partitions. Do not promise learner invariance. No X436 entry found in docs/roadmap.md.

