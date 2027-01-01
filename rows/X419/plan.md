# X419. Explain zero fitted group probability in conditional effects
Rev 1, 2027-01-01

## 0. Sources read

BASE ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Library anchors below are relative to src/cleverly, T means estimators/tmle.py.
Plans c0033762a, scope and evidence/zero_weight.py:1-19 give the example. Its 400-draw lines are leads only.
Guide cautions §§1,4,5 and science (nuisance standard) limit the claim. Architecture invariants (Weights, bounds, and sensitivity) separates targeting from calibration.
No outside theorem needed. The linked X412 review is outside the checkout. Open branch logs and plans inform coordination only. Changed branch blobs were unavailable offline.

## 1. Scope

Keep S3. Add a recorded PositivityWarning to point TMLE for an estimated conditioning probability identically zero in a relevant cell.
Keep estimates, inference, existing warnings, labels and refusals. No new option, status, learner check or cutoff.
The default averages over observed group members. The zero sum in scope is real but is not its denominator.
A mean or ATE has no such conditioning group. Keep its existing truncation warning, including for a completely zero arm.

## 2. Theory and rule

For arms a against r, c=a for ATT and r for ATC. Under consistency, conditional exchangeability and overlap on the conditioning population,
psi=E[tau(W)|A=c], tau=Q_a-Q_r, Q_j=E[Y|A=j,W]. Write p=P(A=c)>0, I_j=1(A=j), g_j=P(A=j|W).
For complete data the ratio derivative of E[I_c tau]/p gives I_c(tau-psi)/p.
Differentiating each conditional mean integrates its residual against the W law in c, hence adds
sum_j s_j I_j (g_c/g_j)(Y-Q_j)/p for j=a,r with signs +1,-1 and own ratio one.
See fluctuation/submodel.py:1131-1142,1181-1189 and inference/influence.py:8174-8198.
At the true p, substituting q and fitted ratios R in the estimating equation at psi gives, by conditioning on W,
sum_j s_j E[(g_c-g_j R_j)(q_j-Q_j)]/p. The plug-in term contributes g_c and the residual contributes -g_j R_j.
The empirical share is a common normalization. No reduced-index linear remainder. A persistent odds error can leave first-order outcome error.
This identity describes the targeting score, not the separately calibrated variance or a new coverage guarantee.

Even in a randomized population with constant risks and correct arm means, raw zeros can occur with an unsuitable learner.
With confounding, the same zeros give no direction or size of correction. For example let W be fair binary, g1=.1,.3,
Q0=.2,.8 and Q1=.5. Treated W=1 share .75, control share .4375. True ATT is -.15 but the crude difference is .0375.
Swapping Q0 values reverses both signs. Arm averages with constant bounded odds solve the population residual equation at those crude means.
Changing the bound cannot identify the correction. Neither replacing the estimate nor deleting its interval repairs that bias.
There is no newly missing variance term or general loss of the observed-arm formula. Warn about nuisance failure under guide/cautions §1.

Implement this exact diagnostic at T:10990 immediately before returning the completed draw.

- Skip if classification is None, treatment was not fitted, or nuisance.treatment_mechanism == "known".
  Intersect self._groups(requested, data) with att and atc. Exit if empty.
- For att visit every nonreference code in data.arm_codes order. For atc visit reference once, even with several comparisons.
  Use resolved reference (T:10286) and column nuisance.propensity.arms.index(c) of nuisance.propensity.values
  (estimators/_nuisance.py:222-242), before clipping or variance calibration. Never reconstruct a complement.
- Start with all rows. If cross_fit and not nuisance.folds.is_single and (self._updates_by_fold() or self.cv_evaluation),
  replace by validation test indices in draw order. Otherwise pool. Within each block partition by data.strata code if present.
  Use only data.weights > 0 and, for two-phase data, phase_two rows. Skip empty intersections.
- For each such cell report exactly when every selected entry equals 0. No products, tolerance, outcome filter or cluster reduction.
  For valid nonnegative probabilities and strictly positive selected weights this is equivalent to zero weighted mass.
  A marginal fit using separate stratum updates reports the affected stratum even if another stratum has positive mass.
- One _warn(message, PositivityWarning, stacklevel=3) per affected draw. Join entries with a space in att then atc, arm, fold and ascending stratum order.
  Entry text is "ATT for arm {label}{place}: the fitted probability of membership is zero on all {n} positive-weight rows."
  Use ATC for atc, str(data.arm_label(c)), selected row count n. Append to the label in order ", repeat {i}", ", fold {j}", ", stratum {s}"
  only where applicable, using one-based repeat and fold and str(data.stratum_label(code)).
  Append once "The estimate can be biased and its interval can miss. Check the treatment probabilities and refit before relying on either."
  Keep normal recording and suppression. No automatic refit.

## 2a. Early challenge

1. Required gain is detection of both known failures without flagging the paired oracle. No coverage gain claimed.
   probes/mass.py uses the true logistic probability with identical draws, outcome fit, limits and inference rules.
   Raw mass 0 to 108.659 in both, flags 2/2 to 0/2. Normal quadrature gives truth .108480 for both by reflection of assignment.
   ATT .243096 [.148834,.337358] to .162357 [.052447,.272267], ATC .027430 [-.065706,.120566] to .126651 [.018765,.234537].
   BASE zero fits show sparse_arm_plugin, experimental, PositivityWarning (100% outside) and OutcomeTailWarning.
   probes/check.py with five folds and default calibration found zero mass on 0/40 shown tree ATT intervals at n=500,
   1/526 at n=100 (600 tries, 26 errors, 48 withheld including one zero), logistic 0/73 and majority 73/73 across both designs.
   Tree draw 63 gave .136060 [-.881959,1.154078]. These are conditional frequencies on these designs only.
2. Routes and tests are in §§3-4. Every repeat is checked before combination. No pooled alert just for one held-out fold of a pooled fit.
3. Hardest inputs in probes/attack.py with weights (1,2,0,1).
   - (0,0,.7,0) has unweighted sum .7 but zero mass. Warn. The third row alone has no weight, skip it.
   - (0,0,.7,.2) has weighted sum .2. First two rows alone warn if independently targeted, pooled rows stay quiet.
   - A positive 1e-300 with weight 1e-40 multiplies to floating zero. Stay quiet on this exact diagnostic.
4. Stop if the same diagnostic is already recorded with cell and remedy at integration, if oracle controls fire,
   or if a number or existing status changes. No withholding fallback.

## 3. Code and routes

Only T needs production edits. Put the scan in a private helper beside T:9880. Pass data, nuisance, requested, reference and repeat from §2.
T:5471 checks only the first draw. T:5484-5499 reaches the common return per repeat, T:10111 on retarget,
sensitivity/_derived.py:54, omitted_variable.py:1537 and positivity.py:1770 via _retarget_draw.
T:12986 bootstrap has no classification. Respect _warnings.py:1-20,126-151 suppression, including internal refits.
Two-phase and case-control use the inner engine (estimators/two_phase.py:1953-1971,2154-2157). Check each classified pass on its actual rows.
T:8950-8987 retains empty-arm checks, T:11399-11431 fold shares, T:12658-12726 stratum updates.
CTMLE, DRTMLE and Riesz exclusions stay (estimators/ctmle.py:2317, drtmle.py:827, riesz/_refusals.py:120).
AdaptiveIPTW has its own return (estimators/iptw.py:1713). No changes outside point TMLE.

## 4. Tests

Add tests/unit/test_zero_group_probability.py. Compare against identical calls with the helper muted, including curves, covariance and all statuses.
Assert recorded category, cell and count, with the general warning still present. Use these controls.

- Recreate §2a paired fits and §2 signed law with exact cell frequencies. Reverse treatment and reference, permute three labelled arm columns,
  leave only the second nonreference column zero. ATT singles it out, ATC reads only the reference. Mean and ATE alone get no new record.
- Test all three masks above, reversed row order, weight rescaling, phase-two fill, clusters and two strata.
  The 500-row weighted clustered probe gave ATT .000916, all-zero outcome raised DataError. Preserve that refusal and any constant-outcome return.
- Inject one zero fold and then one bad second repeat. Check pooled silence, separate updates, fold evaluation where admitted,
  existing empty-fold refusals and repeat identity. A returned unconverged fit keeps both warnings. No bootstrap leakage.
- At bounds .001,.025,.15 three repeats gave .243346,.243421,.243592. Check each, vary outcome units on a bounded continuous fixture,
  refit with logistic probabilities to clear the message and retarget with changed bounds to keep it.
  Round-trip via estimators/serialize.py:322,347, inspect summary and double the stored ATT (estimators/base.py:1258).
  At .025 this gives .486843. Stored arithmetic never reissues the warning. The source fit retains it.

## 5. Studies

probes/studies.py reads tests/studies/evidence/registry.py:652 and available committed CSV rows.
253 records, 1,298 file visits, 770,498 rows. 208 literal ATT/ATC rows across 13 studies, no warning field there.
16 declaration matches including indirect names, listed by the script. This is a name scan, not exhaustive execution coverage.
No numerical row moves in any study by construction. No fix or invalidation under docs/development/method-benchmarking.md:680-713.
Treat numerical studies as unaffected. No changed recorded statistic identified. If a warning log differs, record before for that study.
Absent tests/canonical/tmle3/replicates.parquet and peers prevent draw replay. Summaries lack the raw cell arrays.
No new threshold, formula, combination or claim. No registered study, screen, comparator, red cell or Google job. Zero study CPU-hours.
Frequency smoke took 15.54 CPU seconds (.00432 hours). No learner certification or coverage decision.

## 6. Plots and assessment

No new result, method, engine, target, estimand, support value, kind or matrix entry.
All plots, refutations, validation and sensitivity operations keep their inputs and availability. Recomputations follow §3.
Only warning records and their display change. No warning replay from stored contrasts.

## 7. Docs

At docs/technical-reference/point-treatment-tmle.md:95 explain observed group averaging, bounded odds and the warning.
Tell users to validate treatment predictions with held-out diagnostics and compare refits. A positive prediction alone guarantees nothing.
No X419 entry in docs/roadmap.md at BASE.

## 8. Order

Independent challenge before implementation. Add failing tests, helper, docs, then check warning recording, persistence and numerical equality.
Reconcile T with X385 constant-level checks and X396 policy differences without touching their decisions.
X413 plan §§2.1,3.3 and mapping.md:89 keep truncation warnings separate. Coordinate at its point-fit poor_overlap count:
zero expected membership is relevant to thin_data/poor_overlap, but this warning adds no caution code or threshold.
Do not assume the half-weight count fires when total weight is zero. Preserve X413's own propagation and review any warning replay difference.
Independent finished-change review before release.

## 9. Questions

Withhold? No. The group exists, a fitted nuisance failed, and the rule would remove a shown tree interval.
Extend to near zero? No. Leave graded overlap and limit bias to X413. Do not use this check to declare adequate overlap.
