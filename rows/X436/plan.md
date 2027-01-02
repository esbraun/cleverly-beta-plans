# X436. Which observations decide a fit?
Rev 3, 2027-01-02. Repair BASE ce32594540c99a11e161130fe237d02cbb90d106.
The independent build review and the owner's answers supersede rev 2.

## 1. Scope
Keep X437 and the five original repairs. No new split, support label, caution, gate,
threshold, family, level, study or multiplier band. Retain all eligible learner rows.

## 2. Rule
Positive weights define the conditional population. For N stored rows the stored
curve is zero on excluded rows. Use the sum of cross products of IC/N less the
product of sums divided by m, times m/(m-1), with m the positive row count.
Keep the original all-positive arithmetic. This conditional convention differs from
random survey domains. West, Berglund and Heeringa (2008), Stata and R survey
retain design information for those domains. Keep full survey replicate variance.
A joint fit shares m including embedded strata. A separate subset, fold-local fit
or bootstrap refit counts its own positive occurrences. Retargeting and saving
preserve m. Across fits with different counts retain the stored-length fallback.
Keep the cluster rule, supplying mass on every weighted withheld longitudinal fit.
Retain exact declared identities and positive-weight follower and overlap counts.

## 3. Repairs
1. Check required cells for both ratio routes before nuisance fitting. Pool eligible
   holders at the node, require positive probability and weight for demand, honour
   prior plan support and fold ownership. One holder suffices. Check categorical
   values only. A lost required cell fails its resample under existing handling.
2. Pass weighted mass even for positive-only withheld estimates.
3. Propagate counts to calibration, plugin, tilt, model check, projection and the
   learned contrast reference. Keep gates fixed.
4. Encode categorical combinations as integers in declaration order. Compare
   unique codes at the fit and in sampled refutation. Preserve diagnostic labels.
5. Document the fallback for unrelated fits with different counts.

## 4. Verification
Point and mixed-node witnesses cover absence, zero-only, one holder, conditional
and randomized branches. Check learning order, folds, eligibility, strata, missing
outcomes, clusters, bootstrap, save, retarget and refutation. Compare BASE digests
and shown intervals with components. Test exact zero tilt and unequal cluster mass.
Time 200,000 rows. Run focused tests, static checks, lint, format and typing.

## 5. Registration
Static source and dependency audit only. No study or registered draw.

## 6. Assessment
No assessment or label change. Keep existing resample failure handling.

## 7. Documentation
Release note, data design, point and longitudinal references and refusal table.
Distinguish global categorical absence from local overlap and dose support.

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
