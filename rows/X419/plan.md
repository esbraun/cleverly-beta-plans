# X419. Warn when a fitted arm probability is zero throughout a cell
Rev 2, 2027-01-01

## 0. Sources read

Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Paths below relative to src/cleverly, T = estimators/tmle.py.
Plans 281d74590, scope.md and evidence/zero_weight.py give the initial failure. independent-plan-review.md findings 1-5 and evidence-review/ extend it.
Guide cautions §§1-5, science and architecture invariants on nuisance validation, bounds and warnings govern the decision.
No external theorem needed. X412 review and changed sibling branch blobs unavailable offline. Coordination uses plans and logs only.

## 1. Scope

S3. Add one recorded PositivityWarning per affected point fit across all arms and repeats, for every target on the path in §3.
Keep numbers, intervals, warnings, statuses, labels and existing refusals. No new setting or caution.
The user validates treatment predictions. Silence cannot detect a useless constant positive probability or certify a learner.

## 2. Theory and exact rule

For complete data assume consistency, conditional exchangeability and overlap where the target needs it.
Write Q_j=E[Y|A=j,W], g_j=P(A=j|W), I_j=1(A=j), tau=Q_a-Q_r. Use signs +1 for a and -1 for r.
ATT conditions on c=a and ATC on c=r. The ratio E[I_c tau]/p, p=P(A=c)>0, has distribution term I_c(tau-psi)/p.
Differentiating each conditional mean integrates its residual against W in c, giving the remaining signed terms
I_j(g_c/g_j)(Y-Q_j)/p with own ratio one. The default uses observed members, so a fitted zero does not empty the group.
See inference/influence.py:8174-8198 and fluctuation/submodel.py:1131-1142,1181-1189.
For the mean of arm j use Q_j-psi plus I_j(Y-Q_j)/g_j by the same conditional derivative. Subtract means for ATE.
Substitute q for Q and fitted bounded ratios R for the residual multipliers before division by p.
At true psi conditioning on W gives signed errors E[(g_c-g_j R_j)(q_j-Q_j)]/p,
since the plug-in contributes g_c and the residual contributes -g_j R_j. For means replace g_c and p by one.
No reduced-index linear remainder. Persistent ratio error can leave first-order outcome bias. This concerns targeting, not calibrated variance.

For binary treatment, either arm identically zero makes bounded odds constant with common fixed bounds.
Arm means already solve the residual scores. Let W be fair binary, g1=.1,.3, Q0=.2,.8 and Q1=.5.
Shares of W=1 are .75 among treated and .4375 among controls. ATT is -.15, crude difference .0375.
Reverse Q0 and both signs reverse. No universal numerical correction follows from the zero. No missing variance term established.
In multiple arms other probabilities may vary. An unused arm can also be zero. Never assert every estimate uses constant weights.

Implement exactly as follows.

- Immediately after T:5471-5473 scan the entire nuisances sequence once, leaving the existing first-draw call intact.
  Skip the incremental axis (self._axis == "ipsi") and the first two-phase pass (§3).
  Skip each draw with not d.fits_treatment, d.treatment_mechanism == "known" or d.riesz is not None.
- In repeat order use validation test blocks in d.folds order iff not d.folds.is_single and
  (self._updates_by_fold or self.cv_evaluation). Otherwise use one block of all rows. Read the property without calling it.
  Partition each block by ascending data.strata code if present. Intersect with data.weights > 0 and, on two-phase data,
  data.two_phase.phase_two. Skip empty intersections. No cluster reduction, outcome mask or observed-arm test.
- In each cell scan every column k in d.propensity.arms order, regardless of requested targets.
  Append a hit iff np.all(d.propensity.values[rows,k] == 0). Use raw entries before bounds and calibration.
  No sums, complements or tolerance. On nonnegative probabilities this equals zero mass with positive weights.
- No hits means no new warning. Otherwise join all hit sentences in traversal order with single spaces, then append the advice once.
  Use _warn(message, PositivityWarning, stacklevel=3) from the helper. Preserve normal recording and suppression.
  Sentence: "The fitted probability of arm {label} is zero on all {n} positive-weight rows{place}."
  label = str(data.arm_label(d.propensity.arms[k])), n = selected row count. Place is the concatenation in order of
  ", repeat {i}" when multiple draws, ", fold {j}" when split, ", stratum {s}" when stratified.
  Use one-based i and j and str(data.stratum_label(code)) for s. Do not merge identical hits across repeats.
  Advice: "For estimates that use this arm, truncation cannot recover how its probability varies across people.
  The estimate can depend heavily on the outcome regression, be biased and have an interval that misses.
  Check the treatment predictions and refit." Join wrapped lines with spaces.

## 2a. Early challenge

1. Detection only. With identical safeguards probes/mass.py changed zero mass to oracle 108.659 and flags from 2/2 to 0/2.
   Truth .108480. ATT .243096 [.148834,.337358] to .162357 [.052447,.272267], ATC .027430 [-.065706,.120566] to .126651 [.018765,.234537].
   BASE zeros showed sparse_arm_plugin, experimental, PositivityWarning and OutcomeTailWarning.
   Rev 1 probes/check.py saw 1/526 shown tree ATT intervals at n=100 affected, 0/40 at n=500, logistic 0/73 and majority 73/73.
   These describe whole-group zeros on those designs only. Do not extrapolate to the broader rule.
   Serial evidence-review/mirror.py reproduced all 18 lines. In ATT, ATC, ATE order majority coverage was .683/.650/.650
   and .720/.660/.763 at shares .2 and .8. Rev 1 detected only two. Constant positive shares matched to three decimals.
   These 300-draw comparisons motivate diagnostic tests only. probes/rev2.py detected 6/6 directions and targets,
   zero on the logistic control, and identical estimates and limits in nine pairs.
2. Routes and tests below. Every repeat enters one warning before targeting. Even if targeting later fails, the prediction fact stands.
3. Hardest inputs:
   - 20/600 in stratum 1 have arm 1 at zero. The general 5% check stayed silent. evidence-review/fix.py found the cell.
   - In repeat 2, fold 1, stratum 0, predictions (0,0,.7) with weights (1,1,0) give two used zeros.
     Another .5 in that stratum makes the pooled check silent. Only the separate update flags it.
   - Only ey0 requested, arm 1 zero on 500 rows. ey0 stayed .522857. Warn by arm with conditional advice.
4. Stop if oracle controls fire, any number or status moves, a sweep adds a warning or the same diagnostic already exists at integration.
   Send a failed amendment back for decision. No withholding fallback.

## 3. Code and routes

Add a private helper beside T:9880 with self, data and nuisances. T:5386-5474 defines one fit per intermediate level.
Include shared draws and each subclass reaching that call, including CTMLE, DRTMLE and AdaptiveIPTW where admitted.
See estimators/iptw.py:2375-2384 and riesz/engine.py:623-640,741-748. Direct Riesz skips as above.
Use estimators/_nuisance.py:222-242,1079-1095 for raw columns and fitted state, T:9035-9038 for split updates.
T:8950-8987 retains fold refusals. A missing observed arm alone does not fire this diagnostic.
Longitudinal nodes use longitudinal/estimator.py:13338-13428 separately. Do not change their risk sets or warnings.

At T:2401 add private class default _first_sampling_pass = False. Set True only on first_engine at estimators/two_phase.py:1812
before its first fit. Its Python warning filter at :1729-1735 need not suppress stored records (_warnings.py:126-151).
Scan the reported second pass at :1854 and case-control at :2156. Do not infer pass from calibration.
Leave T:10111,10180,12986 and sensitivity/positivity.py:1770 alone. Retargets and bootstrap draws add nothing.
Fresh public fits recompute. Preserve internal suppression and fit_warnings (_warnings.py:1-20).

## 4. Tests

Add tests/unit/test_zero_arm_probability.py. Compare with the helper muted for identical values, curves, covariance, intervals and statuses.
Check category, arm, count, place and record multiplicity independently of the general bounds warning.

- Port both directions for each target, simultaneous requests, unused-arm and logistic controls in probes/rev2.py.
  Recreate §2 signed law with exact frequencies. Test positive constant, tiny 1e-300 with weight 1e-40, and exact ensemble zeros (evidence-review/sl.py).
  Permute three labelled columns and reverse reference. Only zero columns appear. Known, unfitted, incremental and direct Riesz skip.
- Port the 20/600 fixture and mixed split above. Exercise fold evaluation, zero-weight cells, phase-two fills and first-pass suppression.
  Check multiple hits in one message, row permutation, positive weight and outcome rescaling, clusters, empty-arm refusals and unconverged returns.
  probes/attack.py gave clustered ATT .000916 and DataError for constant binary Y. Keep those paths.
- evidence-review/sweep.py gave three fit and 21 extra warnings. Require one and zero with three repeats and the same seven limits.
  Check after estimators/serialize.py:322,347 round-trip, summary and stored contrast (estimators/base.py:1258).
  No reissue. A logistic refit clears the new warning. Keep previous warning tests unless the new record explains the difference.

## 5. Studies

probes/studies.py reads tests/studies/evidence/registry.py:652 and available committed CSV rows.
253 records, 1,298 file visits, 770,498 rows. 208 literal ATT/ATC rows across 13 studies, no warning field there.
The 16 declaration matches only screen conditional names. All 253 are assessed by the invariant below.
The helper only reads arrays and emits a warning. It consumes no randomness and writes no estimator fields. No fix or invalidation under docs/development/method-benchmarking.md:680-713.
Treat numerical studies as unaffected. No changed recorded statistic identified. If a warning log differs, record before for that study.
Absent tests/canonical/tmle3/replicates.parquet and peers prevent draw replay. Summaries lack the raw cell arrays.
No new threshold, formula, combination or claim. No registered study, screen, comparator, red cell or Google job. Zero study CPU-hours.
Serial mirror replay used 87.14 CPU seconds (.0242 hours). Frequency smoke took 15.54 CPU seconds (.00432 hours). No learner certification or coverage decision.

## 6. Plots and assessment

No new result, method, engine, target, estimand, support value, kind or matrix entry.
All plots, refutations, validation and sensitivity operations keep their inputs and availability. Recomputations follow §3.
Only warning records and their display change. No warning replay from stored contrasts or sweeps.

## 7. Docs

Update docs/technical-reference/point-treatment-tmle.md:95 beside the explanation of observed membership.
Explain that a zero column can affect either side, means and contrasts. A named arm may be unused.
Say explicitly that constant positive predictions can miss confounding without a warning.
Users choose and validate their learners. Point to held-out diagnostics and refits. No X419 roadmap entry at BASE.

## 8. Order

Second independent reading before code because the major changes the rule. Add failing tests, helper, first-pass guard, docs.
Reconcile T with X385 constant-level checks and X396 policy differences without changing their decisions.
X413 plan §§2.1,3.3 and mapping.md:89 keep truncation warnings separate. Meet at point-fit reporting and warning replay.
Leave thin_data/poor_overlap and fit_setting/limits_bind to X413. No label change, new caution or threshold.
Check persisted warnings and numerical equality, then independent finished-change review.

## 9. Questions

Withhold? No. A failed treatment prediction does not establish an empty population or missing variance.
Near zero? No. Leave graded overlap to X413. Unused arm? Report the fit fact with conditional advice.
