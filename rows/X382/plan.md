# X382 — Read a node on positive-weight fitted rows
Rev 1, 2026-12-30

## 0. Sources read

Library base fcae02df915bfdb07c1e94d8c87d6d709453331f (main including X345). Code paths below
start at src/cleverly/longitudinal unless qualified. The [call audit](routes.md) gives all
sites at this base.

- docs/technical-reference/longitudinal-tmle.md:52–84, 1585–1617, 3898–3906 give the
  recursion, endpoint policy and SDR transform. estimator.py:9059–9069 gives the tilted law.
  docs/technical-reference/inference.md:1813,1969–1973 and
  docs/architecture-invariants.md:319–369,440,952–958 cover propagation.
- sequential.py:4203–4260, 4904–4922, 5244–5350, 5407–5459 give the fitted set, equality,
  stored target and independent-unit count. estimator.py:6409–6438,7145–7187,12769–12821
  govern the supplement.
- X366, open PR 1370, 0a4e337e240c900744cf2e361f07414d3922598d,
  src/cleverly/estimators/tmle.py:6349–6374,8786–8798 by git show. Section 2a distinguishes
  its point-estimator checks.
- Plans guide/early-challenge.md, science.md, step-prompts.md §1 and studies.md §§ Red cells,
  When a study reruns, Sizing, Design rules. CLAUDE.md:39–48, docs/roadmap.md:227–241,366–379
  and docs/development/contributing.md:269–277, testing-strategy.md:311–323,
  method-benchmarking.md:680–696 set acceptance and rerun criteria.
- [First evidence](evidence.md), owner decision of 2026-12-30, and the scripts under probes/
  here. This is a finite-sample consistency repair. No external paper consulted or new
  theorem invoked.

## 1. Scope

Keep every point. In per-regimen iterated-mean LTMLE and SDR, a zero-weight exception can
currently hide a constant regression. On the ordinary exposed draws LTMLE should regain risk
and difference intervals with the existing supplement. SDR should withhold both as on
deletion. Keep the reference, current labels, precedence, warnings, bounds and variance
eligibility. A different point in the last digits is possible when a needless solve goes
away.

No new refusal. Keep the existing DataWarning and constant_node_plugin text
(../_inference_status.py:1979–1996), including “A longitudinal parameter reports no
confidence interval, no p-value and no standard error when a node reads a constant target”
outside reach. Keep the diagnostic plug-in SE. An empty fitted population still fails
support, e.g. “no unit of positive weight followed regimen 'a' through time 2 while remaining
in the study” (sequential.py:3891–3907). Preserve the complete existing messages.

**MSM exception.** In 14/200 ordinary samples the pooled LTMLE cell still misses a
positive-mass endpoint. Its fluctuation can move that endpoint inside the bounds. The
difference lacks visit-two variance and its interval remains unavailable. Naively changing
msm.py:718–731 would raise CapabilityError instead and lose 28 coefficients and 14 intercept
intervals. At seed 7 the intercept .340456 (SE .030445) reads only varying b. The difference
is −.137622 (separated_score_plugin). SDR shows 10 of 14 difference intervals. Four keep
sparse_arm_plugin. At seed 7 it shows an interval
for the difference −.137621 (SE .040605) whose curve lacks the variance of a at visit
two. Leave both projections untouched. Leave a follow-up decision to the owner.

No change to hazard recursion, IPSI, baselines, Riesz, point estimators, joint training loss,
propensity fitting, splitting, variance formulas, data validation, public options or
eligibility. No promise of exact numeric deletion equivalence, new calibration or a
rare-event limit.

## 2. The rule and its basis

1. Add a private required keyword `positive_nodes: bool` to the shared internal paths in §3.
   Resolve once per draw before any shared work. True exactly for concrete LTMLE or SDR,
   iterated_mean, no declared msm and no resolved MSM. Use exact class identity at entry,
   also in planning. Require a false value in the MSM branch before any cell is prepared,
   including SDR before projection. Exclude subclasses with their own recursions. In replay
   use the saved value with the same MSM veto. No inference from support keys, weights being
   supplied, cell labels or absence of a projection *so far*.
2. Keep constant_target(target, fitted_on) unchanged. Add a private rows function taking the
   existing Boolean mask F, observation vector w and explicit scope. Return F unchanged for
   false or all positive. Otherwise return a fresh F & (w > 0). No mutation, tolerance,
   rounding, reordering, slicing the panel, or change to prediction or learner rows. Use this
   mask M only at the opted-in tests in §3. Empty M never qualifies. Run all existing support
   checks first, even for one class.
3. Read the exact current target on M. Return c only if the nonempty unique set is {0.0} or
   {1.0}, else None. Retain each site's scale. Regression and planning use bound.scale where
   already applied. Ruled and ordinary shortcuts use their input scale, bounded solves the
   rescaled pair. Stored and fold tests keep their current target arrays. No tolerance for
   interior constants or SDR transforms outside [0,1]. Never infer a constant from the fitted
   predictions.
4. Training F is followers through that time intersected with this training complement,
   including per-arm restrictions. For a pooled test use that step's whole trained_on. For a
   fold-specific solve intersect its fitted_on with that fold's owner rows first. Pass
   observation mass separately through all fluctuation calls. Never substitute loss_weights,
   clever, propensity, an MSM weight or a unit total. Skip a solve iff c exists and every
   initial[M] equals c exactly. Return today's zero update on the full arrays. Otherwise pass
   the **original** solve arguments and mask through unchanged.
5. Full data use prepared.weights. Every refit uses its own data.weights, including
   normalized w times that column's multiplier at data.py:2839–2866. No union across folds,
   draws or replicates. Recompute on subset refits. Linearized variance has no new decision.
   For a saved step use its fit.obs_weights and regression_target if present, else
   pseudo_outcome. Keep the original trained_on for all other readers. A boundary cell uses
   the same M for its rows. Count distinct positive contributing units (clusters if declared)
   once per cell. Preserve n, df and scales.
6. Take all downstream statuses through existing consumers. Preserve X345's independent
   final-outcome tolerance and nonzero-clever test (sequential.py:5261–5280), priority of
   earlier refusals and statuses, support classification and the separation check for other
   nodes. No projection may inherit the new mask via a saved fit or diagnostic.

### Statistical basis

For fixed weights the population is dP_w = w dP / E[w], E[w] positive. Under consistency,
sequential exchangeability for treatment and censoring and positivity on this support, the
same backward conditional means identify the intervention mean or risk. Carry the final
outcome backward, composing with the event and all-cause survival at each survival step. For
a fixed regimen the curve is w/E[w] times the bracket
`[Q_first(W) − psi + sum_t H_t (Z_t − Q_t)]`, where H_t is the cumulative treatment
and observation ratio and Z_t the carried target for observed-branch regression Q_t. Keep existing additional terms for fitted interventions. Contrasts apply
their existing gradients.

On positive rows a correctly skipped intercept score has every residual zero. Rows outside M
either were outside the fit or contribute zero weighted loss and score. No such argument
covers a varying initial on M. A zero empirical term cannot establish zero population
variance. Keep the existing binary node bound inside reach. SDR averages a transformed
outcome with later weighted residuals (sdr.py:351–356,903–914), so that bound does not supply
its missing variance. No change to the usual ratio-error times regression-error remainder, to
SDR's sequential conditions or to assumptions for fitted policies. This comparison fits no
regression on an estimated index and creates no linear remainder of the kind in
guide/science.md. No learner tracking or certification.

## 2a. Early challenge

**Can it work?** The retained first trial in evidence.md used a structurally event-free
second visit under a, true risk .2. Needed two corrected risk decisions. Deletion with all
safeguards and the prototype each gave 2/2. LTMLE SE .0274485211 versus .0274538359 after
deletion, SDR diagnostic .0263388093 versus .0263443498. The differing n correction survives.
On this base probes/check.py tested the 14 exposed keys, with true risk .208. All 28
per-regimen fits matched deletion for every name's status, supplement presence and support
label. Maximum absolute point difference 3.929e−6. All 28 MSM results and 56 positive
controls (w = 1 + W) matched full protocol-5 pickle bytes with creation time fixed. This
prototype gates the actual draw and patches functions in memory for serial tests only.
Production must use explicit arguments.

**Reach.** Covered by check.py, edges.py, survey.py and witness.py and the implementation
tests in §4. Empty arm and node (233 and 276 positive rows) and empty training complement
(149 positives all in one fold) still raised LongitudinalError for both estimators. A pooled
split with one empty validation fold (302 positive, 110 positive followers) ran. A fold
average still needs each validation mass (estimator.py:9882,
../learners/crossfit.py:536–554). Two three-fold draws both flagged all three complements and
both reports used constant_node_plugin as on deletion. Repartitioning after deletion changes
points. Two empty clusters left 175 followers in 57 contributing clusters of 60, bound
.06266748, identical on deletion. Saved fits, units and contrasts are covered below.
Unsupported combinations stay refused. Other estimators are untouched. Unconverged solves
retain existing handling unless the zero score is exact.

X366 is compatible. Its point jackknife freezes assignments on deletion. Longitudinal
preflight already checks each realized non-single fold for two positive clusters before any
deletion (estimator.py:9967–9981, ../inference/cluster_jackknife.py:397–439), then subsets
and freezes the split and seed (:8355–8377). Six folds with 11 live clusters and one
singleton refused F28, with 12 paired clusters passed the guard. Keep it. The point
fold-average checks in the open branch do not require refusing a pooled longitudinal fit with
an empty validation fold.

**Three hardest inputs.**

1. Only the initial differs. For w=(1,1,0), target=(0,0,0) and initial=(0,0,.4), main ran one
   unrooted step to 7.58e−13 on live rows. The trial took zero steps and retained (0,0,.4).
   Change the second initial to .2 with target (0,0,1) and it must still solve.
2. All 65 positive late events in one held fold, 175 positive followers. The complement has
   110 zeros plus variation of zero mass. Both estimators flagged fold 1 alone, kept pooled
   inference and returned .5288146 and .5284387 respectively. Pooling the flags would fail.
3. Two late events in one PSU. A 40-column JKn design left 598 rows in column one. Its risk
   changed from separated_score_plugin to unmeasured_estimand_plugin with a node, point
   .19699437. Outer risk and difference went from replicate_refit_plugin to influence_curve.
   With a whole zero stratum, 38 columns, df 19 instead of 20, 568 live rows in that column
   and risk .19626830, same decisions. No column dropped.

**Stop with no change** on any lost point, newly lost interval kept by deletion, leakage into
MSM, or unexplained positive-only change. Keep existing refusals distinct from newly
introduced losses. Report the input and counts before proceeding.

## 3. Code

The [18-site ledger](routes.md) is part of this specification. Paths below give the same
split for implementation.

- At estimator.py:11099,11257,11358 resolve §2 from self and the draw. Pass through
  _recursion, _run_recursion (:4494), _run_sdr (:5254) and the joint block. Carry it in fold
  jobs, not global state or a captured full-sample weight vector. Use a separate private
  mandatory scope argument in shared helpers. Explicitly pass false from every excluded
  caller. Reject an internal true plus MSM combination as a programming error, never a new
  public refusal. Do not modify the two-argument endpoint primitive or give it an implicit
  weighted mode.
- In sequential.py opt in :4260 (fit), :4904,5002,5148 (three shortcuts including paired
  equality), :5310,5347 (whole flags and cells), :6288 (horizon planning), :6357 (local
  training flag). Thread through prepare_node, _single_arm_predictions, untargeted_recursion,
  untargeted_fold_recursions, fit_regimen and pooled/fold targeting. Use the same scope in
  estimator.py:10717. Nominal survey planning (:10432–10458) stays an upper bound using the
  parent, since deleting rows cannot add variation to a constant horizon. Keep bootstrap
  frequency planning :10831 unchanged.
- In joint.py:636 and the recursive candidate :558, pass the same scope for training
  overrides. In sdr.py:324,397 propagate before slicing, including when false on projected
  fits. In ../validation/longitudinal.py:1835 change only the constant test, preserving masks
  of ordinary diagnostic reports.
- File the decision scope with each RegimenFit (sequential.py:1238) and replay recipe
  (estimator.py:1907,2026). Use a private trailing Boolean field default false for prior
  records. Set true only for opted-in fits with actual zero weights. Do not add an array.
  Keep excluded and positive-only records at default and omit a false field from persisted
  state to preserve old bytes. Read absent as false. Preserve it through replace, copies,
  pickling, per-draw results, medians and _refit_bound (:15776). A fresh fit, including a
  fresh replicate, always resolves anew. Retain the original flags on old results. Refit to
  apply the repair. Verify replay at fitted bounds.
- Keep msm.py:718 (pooled refusal), ipsi.py:442 (incremental transform),
  baselines.py:666,667,672 (IPW terms), frequency.py:545 (presence already tested),
  ../riesz/longitudinal.py:502 (separate targeting) unchanged. Guard their shared upstream
  regressions and downstream readers too. No changes to status tables, variance or unit
  grouping.

## 4. Tests

Add focused unit tests under tests/unit, with hard assertions and pinned seeds. Compare main
with implementation, without the prototype installed.

- Exact law with equal population mass per arm, first event probability 1/5, conditional
  second event probabilities 0 for a and 1/5 for b. Use replicated rows in each of two
  balanced baseline groups, 25 per arm per group (5 first events, 0 or 4 later). Add
  zero-weight opposite outcomes. With saturated cell fits check .20, .36, difference −.16,
  mean of the weighted curve zero and zero live residual at a's second node. Require positive
  added variance there and on the difference, none for b. SDR must retain all points,
  withhold a and difference only. Reverse the reference to catch a dropped sign. Verify
  nonzero contrast gradient and independent unit sums against hand aggregation.
- Mutate each mask separately. Zero exceptions on either side of equality, flipped endpoint
  1, tiny positive exception, constant .4, one-ulp interior, zero clever on a positive row
  and empty M. Exercise default, bounded and ruled paths including bounded delegation. Verify
  zero updates preserve off-mask predictions. With a nonzero live residual require an actual
  solve. Leave an unrelated separated or iteration-limited score in place and check
  precedence and warnings. Pin continuous original-unit X345 status under affine rescaling,
  bound.scale at a node and interior carried predictions separately.
- Use §2a fixtures. Assert warning classes, all names, status, interval access, p-values,
  support, node records, counts, constant learners, preflight and planning. Check clinical
  risk, saved components and derived differences in both directions, covariance and band
  membership. Keep the original support error for a missing policy arm with other followers
  present. Exercise cause-specific, repeated-outcome and per-arm masks. Keep every hazard and
  excluded-engine output fixed.
- Test fold flags before slicing, stitched target differing from pooled pseudo_outcome, joint
  overrides and both stack candidates, repeats with just one affected draw and one zero
  validation fold. Compare deletion on the same split where possible. Verify retained split
  and refit failures, including a replicate with no positive follower. Compare linearized and
  refit diagnostics with w and 1000w.
- Pin masked MSM samples, cross-fitted and refitted cells, actual all-row MSM refusal text,
  positive-only controls, unweighted fits and positive replicate columns byte for byte with
  time fixed. Compare statuses of old saved objects before and after reading. Test new
  round-trips, validation omissions, summaries and truncation replay. Restoring the old
  global mask must fail the endpoint cases. Forcing the new rule through the MSM path must
  fail its preservation tests. For numerical oracle checks use absolute floor 1e−10 on exact
  cell means, 1e−12 for zero residuals. Compare deletion statuses exactly.

## 5. Studies

**Disposition.** No new estimator, interval construction, evidence upgrade, comparator claim
or calibration study. No registered verdict targeted or shown invalid. Zero registered
reruns, 0 CPU-h queued. No new ladder, power gate, comparator version or replication size.
Use the deterministic controls in §4. No pass probability is inferred from the 14 selected
draws.

- probes/inventory.py on tests/studies/evidence/registry.py:610 reads 429,528 committed table
  rows across 249 registrations. inventory.txt indexes all directories, including 130 with
  longitudinal mentions in study modules. This is a conservative source search, not a
  measured exposure count. Two refit declarations are point routes
  (replicate_thin_projections_law.py:215–218 and replicate_weight_tmle.py:319–323). The third
  is L31 below.
- Unaffected by construction where inputs are unweighted or strictly positive, including
  ordinary boundary_node_ltmle, physically subset jackknives such as few_cluster_floor_ltmle
  and count bootstrap on present rows. Excluded engines and projections are unaffected.
  weighted_ltmle, weighted_lmtp_ltmle and longitudinal_sdr use positive inverse selection
  where weighted (weighted_longitudinal_common.py:80,128,
  weighted_longitudinal_properties_common.py:173,255,
  longitudinal_sdr_properties.py:611–620). known_sample_weights uses exp at
  known_sample_weights_law.py:635–639. point_survival and point_survival_curve use 1 + W1/2
  at point_survival_properties.py:104 and point_survival_curve_properties.py:312. Selection
  weights range from 1.1111 to 3.3333. probes/laws.py found zero nonpositive masses in 34,080
  option_markov_order, 9,360 option_ratio_trim and 80 survival_node_bounds quadrature or
  exact records.
- For the 248 directories with sparse files, no claim of direct replicate replay. See
  probes/inventory.txt for every name. In particular raw rows of the above non-L31 studies,
  long_horizon_ltmle, long_horizon_categorical_ltmle and long_horizon_sdr are unavailable.
  Treat any unresolved path as stands for lack of contrary evidence. Check on a complete
  checkout at build. If movement alone is found, add Recorded before in
  tests/canonical/recorded-before.md and the evidence page. If a verdict is invalidated, stop
  for a fresh declaration in this row, retaining registered sizes.

**replicate_weight_ltmle (unaffected).** L31 has 31 two-PSU strata, 40 sampled rows per PSU,
n=2480, two decisions, static always/never, positive inverse selection weights. See
tests/studies/replicate_weight_laws.py:280–282,337–376 and
replicate_weight_ltmle.py:102–110,161–225,369–411,581–588,1039–1065. Primary and linearized
fits never train on multipliers. The original probes/refits.py screen on 5,600 paired
property keys found both outcomes in every retained final arm, minima 32 BRR and 90 JKn,
including 116 failed refits. No final-node change in 526,400 columns.

For node one probes/earlier.py counts the 32 possible binary tuples (A1,W,V,S,L1) by PSU for
every key. At fixed A1 the carried targeted prediction under assigned A2 is a function of
that history, with one common intercept update per regimen. No survival composition here.
When each represented tuple survives, removing zero rows cannot change the set of carried
values, even for a constant or rounded prediction. If the earlier regression itself is
constant, it predicts the endpoint everywhere so its equality cannot change alone. Earlier
fitted rows are A1 followers. No refitting on a shorter panel is assumed.

For every column losing a tuple, recreate that column's actual data and fit with the declared
seed, single fold and learners. Compare both versions of every reached sequential constant
test before returning the old answer. An exception before the next test leaves no decision
there. A mismatch aborts. No new failures are imputed.

Property result, 0/526,400 moved at either node. Support covered
509,657 columns. The other 16,743 (16,573 BRR, 170 JKn) produced
599,239 comparisons without a difference. The 103 replay exceptions
fit within the 116 committed failures when checked draw by draw.
Elapsed process CPU 948.22 s (.2634 CPU-h). No movement detected
in the registered studies screened. Only this study has a complete
column-level count.

Pilot extension checked separately, 800 paired keys, 75,200 columns, 2,382 replays, 85,410
comparisons and 10 exceptions within 12 recorded failures. No decision moved. No coverage inference from the
screen.

**Sizing.** probes/smoke.py timed the registered arms on keys 0,1,48 (one numerical thread).
BRR took 5.000 CPU s and JKn 9.359375 CPU s for three each. Replaying all refit arms once
projects 2.593 + 4.853 = 7.446 CPU-h. For a verification replay use four
consecutive 1,400-key shards per arm, .65 and 1.22 CPU-h each, double for margin, serial
workers, at most two concurrent on 4 cores and 14 GB. The targeted audit costs much less.
First 100 property keys 17.5312 CPU s project .273 CPU-h. Pilot actual .0383 CPU-h. No
regeneration scheduled.

Diagnose every red first. Preserve margins, seeds, laws and gates. For a real defect fix and
redeclare. Only with no defect, 99% SE-ratio interval containing 1 and coverage upper limit
at least .95 may a finite-sample red go to reporting with a roadmap owner. Otherwise treat as
suspect. No conservative exception or extra draws to pass. Any new declaration must compute
per-cell and joint pass at least .90, control power and distinct fixed-length seed keys
before launch.

## 6. Plots and assessment

No new class, method, engine, target family, estimand, support key, option, KINDS entry or
plot matrix row. Existing consumers receive the corrected estimates. Test the current curve
plot with an omitted SDR interval and restored LTMLE limits, and existing band exclusions.
Run validate(), nuisance diagnostics, summary and saved replay. No new refutation,
sensitivity or validation operation. Existing refits inherit the scoped rule. Keep all
capability refusals.

## 7. Documentation

Edit docs/technical-reference/longitudinal-tmle.md at “A node with no event” and “The
sequentially doubly robust estimator” with the weighted example, MSM limitation and fold
distinction. Align the status table in docs/technical-reference/inference.md:1813 and the
boundary invariant in docs/architecture-invariants.md:325–332. Update affected docstrings
including sequential.py:5283,5445. No X382 entry found in docs/roadmap.md. Remove one on
delivery if added meanwhile. No validation-grid promotion.

## 8. Order and dependencies

Independent plan challenge first. Repeat if its fix changes the rule. X345 is merged. No
dependency on merging X366. Pin preservation fixtures, wire explicit scopes including saved
consumers, implement positive masks, then run focused tests, study checks, docs and normal
handoff gates. Independent finished-change review before any launch. No library change in
this planning step.

## 9. Open questions

- Apply the rule to projections now? No. Preserve every coefficient and interval and
  commission the separate projection analysis.
- Physically delete rows or change df? No. That changes folds and finite-sample scaling
  outside this decision.
- Recalibrate SDR or extend the supplement? No. Require separate theory and evidence for
  transformed outcomes. Keep the current safeguard.
