# X423 — Zero observation weights in DR-TMLE and Riesz TMLE
Rev 2, 2027-01-01

## 0. Sources read

Library 7d97554d4cc1d2748c5d7be7a75b3e758620530b. Updated after independent review.
Merged X372 changed hazard working-model checks and X379 the parametric learner. Neither edited the planned functions.
Unmerged X421 adds positive_rows and shifts targeting below build_submodel by five lines, TMLE._stop_context to 11881 and node_stop_context to 5254. No study registry change.
Battery at d03e08fc926fbccc60215741d5f009a46d741ba5 in scratch only. Code anchors start at src/cleverly.
CLAUDE.md, docs/architecture-invariants.md:33,887,1099 and data/weighting.py:138-153 give the independent checks, nested stages and tilt.
docs/technical-reference/dr-tmle/theorem.md:24-83,144,582-606 and targeting.md:192-205 give the corrections, conditions and exits.
docs/technical-reference/riesz-tmle.md:5-11 gives the moment identity. Use the algebra below, with no new literature claim.
Plans 87ca9e1f80b792e5a1107f621a97bfcad816bb55, X423 scope, row and progress, guide/early-challenge, science, studies §§ Red cells, Sizing, Design rules, cautions §§1-5 and step-prompts §1.
X421 plan §2, independent-plan-review-rev2 and independent-review/mask.patch give the mask and split exception.
X415 tests/unit/test_estimator_invariances.py at 448c5bcc1 gives the matched comparison. X396 plan absent at this pin. Use its log only.

## 1. Scope

S3. Keep the estimate and existing inference wherever the corrected fit supports them. No new option, status, caution, learner or label work. The empty-training error text is in §4.
Correct DR stopping and bounded tilt selection, direct representer training, and Riesz checks. Keep outer splitting, schema, user functions, variance and storage alignment.
No promise across different splits, weight-sensitive learner regularization or different bootstrap samples. Leave AdaptiveIPTW and X429 alone. AdaptiveIPTW carries no second array, so clipping only a zero-weight row cannot change a contributing prediction.

## 2. Rule and theory

Use X421 data/weighting.py positive_rows(weights, rows=None) after data/validate.py:607-632.
Return rows itself when all weights are positive. Otherwise return (weights > 0) intersected with rows, with None meaning all.
Use current normalized observation weights only. Both signed zeros fail, every positive passes. Preserve original order.
On all-positive input take the old branches and operations bit for bit. Never drop records from the data, predictions, design, stored curves or n.

DR. Let k count positive observations of this solve, including missing outcomes, across arms and strata.
Use 0.001/k at all four absolute tests. Leave relative tests, cap, closing iterations and missing-outcome relative exit intact.
For the stall comparison only multiply both joint likelihoods by k/n before applying the existing tolerance with its additive 1. Store raw likelihoods.
For bounded mechanism solves reached from DR, take the bounded branch iff a positive observation's plain tilt is strictly outside the bounds.
On the plain branch keep every carried prediction plain. On the bounded branch keep the existing full-array truncation and carry.
Use positive observations for the pinned fraction, retaining the existing scoring mask. Never use an arm-multiplied loss weight to infer eligibility.
For declared TMLE stops, including DR, collaborative and longitudinal solves, take the current n-row score contributions on positive rows times k/n, then the existing unit aggregation and thresholds.
Count a cluster once iff it has a positive row. Do this for joint ratios too. Keep the original score, span and whitening.
For the unit-weight arm exception test the positive weights times k/n with the existing tolerance. If it applies, center the arm prediction over those k rows and add its span-scaled deviation after rescaling the score part. Keep all other columns score-only.
Retain the existing scaled_var minimum of two units. Never use the positive unit count in reported variance.

Riesz. E is positive moment rows, all positive rows for point arms including MAR and policies, positive at-risk rows before each regimen node.
T is E intersected with that outer train. Classify history on E with declared flags retained. Use T for levels, knots, training indices, member size and moments.
The default uses max |T| across folds of that stage for capacity, J=max(4,floor(|T|^(1/5))) per fold and right ECDF count(x<=v)/|T| including ties.
Keep declared bases, evaluate declared schedules at |T| and predict all states on all rows. Do not recompute the dictionary inside CV.
Deal existing inner folds over distinct units of T with the same RNG and ordering. Use only T in both tuning paths including held-out loss and loadings.
For each training complement and final fit use its positive row count m in inflation and r=inflation(m) c1 Phi^-1(1-c2/(2p))/sqrt(m).
Keep cluster IDs for splitting and weight magnitudes for loss. Never count followers instead of at-risk rows.
Use positive residual rows for direction checks, tail summaries and observed/outcome clip shares, positive full rows for plugin clip shares.
Keep stored structural masks. Ignore zero-only test folds in maximum balance. Leave the score mean over all n.

Argument. Under consistency, exchangeability, observation at random where needed and positivity, iterated conditional means identify the intervention mean under the tilted law.
An arm has gradient Q_a-psi+I(A=a)Delta(Y-Q_a)/(g_a pi_a) by differentiating the marginal and conditional means.
For a fixed policy replace Q_a by its policy evaluation and the multiplier by the representer of that map.
At each nested stage differentiation of the mean map passes the regression perturbation to the next conditional mean by E[m(f)]=E[alpha f].
Iterating yields the outer plug-in minus psi plus the sum of successive residuals times products of observed factors through each node.
At one stage plug-in error plus expected residual correction equals E[(alpha0-alpha)(Q-Q0)] by conditioning. Iteration telescopes with preceding multipliers.
Thus existing approximation and product rates still matter. Fixed dictionary error can be linear, retaining riesz_fixed_dictionary_plugin.
For guarded DR retain the existing subtraction of mechanism and outcome drift corrections. Estimated-index conditioning can be linear in one error.
Keep the both-consistent rate and score conditions. No general one-wrong promise beyond proved cases such as H1, H2 or fully known mechanism.
Known treatment alone with estimated observation is insufficient. No new one-wrong interval or detectable withholding class. Follow X413.
With positive probability of positive mass k/n tends to a positive constant under iid sampling, hence sqrt(n)/k tends to zero. No new sparse-limit claim.
For any fixed f, sum(w f)/sum(w) equals its restriction to positives. Hence normalized moments, scores and losses agree, and scale-free training decisions agree at matched inputs.
Differentiating this ratio gives w/Ew times the centered gradient. Relative to deletion multiply curves by n/k, insert zeros and recenter for variance.
Sum by original cluster before covariance. Form differences within draw, ratios by existing transformations, then use actual design and repeat rules.

## 2a. Early challenge

1. The oracle knows original membership before adding 60 zeros. Keep all safeguards and matched folds.
Run probes/check.py, sample.py, limits.py, stops.py and routes.py with the X415 file as argument, then TRIAL=1 for the in-memory prototype.
For centered iid curves X415:936-973 maps SE by sqrt(n(k-1)/(k(n-1))) and rebuilds MOVER from both arms.
At 240 DR rows ATE .21106917 became .21107874. At 400 direct rows .14418303 became .14379113 with c1=.75 or .14321605 compensating the penalty.
Both padded fits report experimental with intervals [.02753277,.37382259] and [.04060934,.24263889]. DR stores one flexible-reduction UserWarning, direct none.
Over 20 fresh pairs per law 6 DR and 20 direct points moved above 1e-6 original SE, maxima .001533 and .061325 SE rounded up.
The prototype needed all 40 mapped comparisons within 1e-6 SE and got at most 2.21e-9 across points, SE and endpoints. No population frequency claim.

2. Clustered matched route runs, absolute point changes before and after. Saved points round-tripped.
- ATE .00083028, RR .00213813, OR .00538490, arm means .00022672/.00060356, all below 9e-10 after.
- Two shifts .00053535/.00008581, MAR .00062529, regimen difference .00028109 and regimen mean .00001896, all below 2e-15 after.
- Three repeats with CV .00002370 and appendix .000290 fell below 7e-11. Analytic unchanged at 1.48e-10.
- Refit and weight times eight gave zero, reversal 1.33e-10 after. Constant outcome refused for zero clusters in class 0.
- Fixed basis point .13990403 became .14000756, restored within 1e-15, interval withheld throughout.
- Declared sample_size .00416667 became .00333333 and first scaled_var .00825115 became .00792503. Both thresholds restored, point stable.
Other routes and untested guards are build gates in §4. The prototype tests the main numerical paths, not every production branch.

3. Hardest inputs.
- Three folds, 240+60. Count alone left .00145173 SE of .00160769. Initial nuisance gaps under 2.3e-15, but a zero row selected bounded carry. Masking that branch restored 13 rounds from 22 and left 1.72e-15 SE.
- 3124 to 3125 training rows, two continuous columns, one cell. J jumps 4 to 5, p 17 to 26 and r .03987723 to .04184391 at c1=.75, c2=.1. A penalty rescale cannot restore the basis.
- 100 equal positive loads and 901 zero-weight copies. Kish share .0999001 triggers a warning instead of 1 with leverage .01. A direction nonzero only on a signed zero also passes falsely.

4. Stop on any all-positive bit change, lost ordinary interval or point, mismatch to the matched oracle, or wrong support decision. Return the case for owner choice.

## 3. Code

- estimators/tmle.py:11701-11763 dispatches estimators/targeting.py:2222,2819,2911,3229. Scale stall at :2843. Preserve :3188 and :3758.
- Add private optional observation mask to fluctuation/mechanism.py:644,814 and pass through :851. None keeps old behavior including estimators/iptw.py:1668.
  Pass from estimators/targeting.py:1961,1964,2044,3397,3400,3473 using observation weights before arm restriction. Apply at mechanism.py:732,792.
- Attach positive_rows(data.weights) in estimators/tmle.py:11891. DR and collaborative inherit this.
  Add the same mask in longitudinal/sequential.py:5274 (retain at :5098), msm.py:790 (tile like subject), estimator.py:4953.
  Extend fluctuation/_score.py:633,655 to carry and subset it. Share the rescaled unit calculation at :741,822. Handle arm centering at fluctuation/iterative.py:892-902.
  Keep _basis.py:182-202,238-258 on full score arrays until aggregation. Restrict pinned diagnostics at iterative.py:839,1072,1463,1558 where positive rows are available locally. Do not thread extra arguments solely for failure diagnostics.
- Add optional positive mask to riesz/direct.py:226 from riesz/engine.py:354,428,619. Align :298 and direct.py:265-283,663-674,732.
  Use identical ordered T for lazy support :443-465 and solver source. Keep digest protection and full evaluation :470. dictionary.py:145,213,550-579 consumes the corrected masks.
- riesz/longitudinal.py:426,481 pass E to :260,296, preserving structural at_risk for :486. At :1030 restrict the existing pooled support description to positives, retaining per-node E for actual fitting.
  Planning :1176 and _memory.py:275,340 use corrected widths and train sizes. Keep full n at engine.py:444,452,775, direct.py:162,197,660 and longitudinal.py:308,952,963.
- No penalty formula edits. Filter upstream of min_distance.py:969-984 so _moments.py:445-446,504 and min_distance.py:593,654,1048-1058 agree. Inner IDs align with train_rows.
  fit_direct at :773 has no engine caller. Keep its low-level matrix contract.
- riesz/targeting.py:156-185 intersect rows before finiteness, direction, constant, disjoint and endpoint checks, including nested.py:304.
  diagnostics.py:102-113,219-226,429-440 and engine.py:163-166, longitudinal.py:772-775 implement §2. Slice plugin separately before clipping.
  Preserve engine.py:707-739, longitudinal.py:1328-1344 and persistence.py:266-290. No serialization migration.
- Leave estimators/reduced.py:668,733 dimensions, targeting.py:507-570 allocation and tmle.py:8758 split choice intact. Bounds already read Kish at tmle.py:9734.

## 4. Tests

In a scratch copy remove only X415:359-360 and the corresponding signature branch :1120-1130. Keep both cells including Zdefault. Remove :568 penalty compensation for both dictionaries, use .75 on both sides.
Run pytest -q tests/unit/test_estimator_invariances.py (about 90 seconds). Preserve :1001 tolerance.
Reproduce the three longitudinal errors on BASE and test all three, plus ordinary one-step TMLE under both declared rules. Add the following to test_reduction_alternation, test_drtmle_missing, test_stopping_rule, test_riesz_direct, test_riesz_longitudinal and test_riesz_persistence in tests/unit.
- Compare positive fits to BASE bytewise including curves, ordered warnings and statuses. Run §2a, assert discrete decisions exactly. For matched clustered points require absolute gap <=1e-8 on these fixtures.
  Recompute intervals from mapped full arrays with existing design rules. Test folds, repeats, bootstrap refits, cached retarget, saved reload and aligned contrasts. Never demand deletion equality across redrawn folds.
- Flip each absolute test separately with relative .5 and absolute 4e-6 at 240 versus 300. Exercise both orders, projection, strata, MAR, multiple arms, cap and closing.
  Mutate carry selection, stall scaling, pinned shares, arm restriction and cluster counts independently. Test equality at bounds, a positive violation and a zero-only violation.
  Check both declared thresholds by hand including constant positive weights, joint columns and zero-only clusters. Preserve single-unit scaled_var error.
- On finite cells compare unpenalized alpha to cell mass divided by observed follower mass, including MAR and nested products. Perturb each factor separately.
  Check tied ranks [1,1,3] at 1 give 2/3 despite excluded 0. Mutate pooled third value, level set, fifth power, declared schedule, training digest and each inner count. Check inflation at 1000/1001.
  Keep preview and memory refusals synchronized. Exercise zero-only validation, zero-only support, tail, clipping and direction mutations. Use exact zeros and tiny positive values.
- Preserve data/validate.py:630 all-zero error. Before fitting an empty T raise DataError with “No positive-weight moment rows in outer training fold F at stage S.” Use zero-based fold and stored stage.
  Four eligible units for five inner folds retain min_distance.py:479-484 error. Preserve R-D4, unbounded and no-direction errors and riesz_score_unsolved. Search-only failure warns. No fallback.
- Recompute masks on every actual refit (estimators/tmle.py:4467, longitudinal/estimator.py:13009). Keep linearized replicates and resampling units untouched. Test zero replicate weights where refits ship.

## 5. Studies

probes/studies.py reads tests/studies/evidence/registry.py:645,652, declared test modules and committed summary.csv and properties.csv.
253 studies, 4260 summary and 421129 property rows. 37 method matches (542 and 120770), nine also with weight syntax (262 and 373).
Zero demonstrated movers. No cell fitted or gate verified afresh. Missing replicates.parquet and 260 declared property files including property-replicates.parquet prevent exact changed-draw counts. Dynamic calls can evade the scan.
- Flag 2 adaptive-iptw, its pairing, regime-missing-crossfit and repeats are comparator matches (tests/studies/canonical_adaptive_iptw.py:59-67,503). No shared tilt edit on that path.
- clustered-arm-reference uses positive exponential weights (clustered_arm_reference.py:312-315,452).
- default-simultaneous-bands and the three band-t-reference registrations separate weighted sources from DR (default_band_properties.py:199-217, band_t_reference.py:527-550).
- Flag 1 includes all four Riesz studies. No observation weight match. Quadrature weights in _riesz_regimen_law.py:175 do not count.
Treat these paths as unaffected on the inspected designs. Flag 0 has no identified route. At build check full inputs, aliases and any changed registrations before classifying disjoint paths unaffected.
Under docs/development/method-benchmarking.md:680-713 and testing-strategy.md:315-333 any unresolved or movable study stands with tests/canonical/recorded-before.md and method evidence note.
No targeted red, comparator failure, missing variance term or invalidated margin. If found, stop for a fresh declaration and diagnose reds without weakening gates.
No new quantity, formula, pairing, default or caution threshold. No new study or rerun, 0 CPU-hours. Inventory 45.688 CPU seconds, paired BASE smoke 40.678 and trial 36.782 (.02152 CPU-hours together).

## 6. Plots and assessment

No new result class, method, engine, target, estimand, support key, KINDS or plot matrix entry.
All existing dispatch and refusals stay. Plot, validate, refute and run sensitivity on corrected records or refits. Check representer_frame, tails and loaded scores. Preserve direct propensity refusal (riesz/assessment.py:128).

## 7. Docs

Update docs/technical-reference/dr-tmle/targeting.md, point-treatment-tmle.md:1086-1114, riesz-tmle.md and changed function docstrings with §2, including the split and design distinction. No X423 entry in docs/roadmap.md to remove.

## 8. Order and dependencies

Independent challenge first. Wait for X421 positive_rows and X415 battery, then DR, Riesz, tests, evidence audit, docs and independent build review. Rechallenge a changed rule.
Reconcile X385 b3db01331 positive node ownership and X396 b825d47a0 within-draw variance without touching either correction.
X413 be5b42774 receives corrected convergence for not_solved and effective rows for thin_data/few_rows. Keep same_rows and limits_bind inputs distinct and Riesz tail warnings separate (X413 mapping.md:14,32,54,90). No floor or label edits.

## 9. Open questions

Change outer folds or use weighted ranks? No. Both change the comparison beyond zero exclusion.
Use the shared declared stopping context on all listed routes. Return any ordinary loss of inference for owner decision.
