# X445 | Hidden outcomes in linear contrasts
Rev 1, 2027-01-02

## 0. Sources read
Library c0932d07df49366159c14ce32351dbcba28a47f3. Paths R, H, I and M mean
src/cleverly/inference/{results,_hidden,influence,multiplier}.py respectively. T and B mean
src/cleverly/estimators/{tmle,base}.py. Trial means cc7c4f7e. R:1354-1451,1519-1551,1712-1740,1864-2054
give the delta stack and X441. H:65-140,194-236,296-374,458-505,1077-1279,1293-1593 give records, moves
and credits. T:12700-12817,13541-13720,13771-13980,14469-14528 give their producers.
I:3085-3151,3461-3478,3669-3718,3826-3829,5508-5570 give payment and interval shapes. CLAUDE.md:21-52,
docs/architecture-invariants.md:10-53 and docs/roadmap.md:229-246,368-398 set the evidence and
compatibility rules. Apply guide/{science,early-challenge,cautions,studies}.md. Evidence below uses
evidence/plan/probes, stream [1844529071,j+1,i,19], j=0,1,2,3 for laws 0,1,2,6 respectively. Run
trial.py against the trial, all others against BASE.

## 1. Scope
Repair every affine combination of compatible fitted binary point risks with missing outcomes,
including signed weights, a constant, natural mean mixed with fixed risks and more than two arms. No
option, support promotion, new refusal, restoration or change of point estimate. Respect every existing
status before payment. No recomposition of derived targets, different populations, tilts or missing
records. Keep existing flags there. No change to the size rule for fitted targets.

## 2. Derivation and exact rule
Under the fit's consistency, exchangeability, missing at random given A,W and positivity,
Q_a(W)=E[Y|A=a,W,R=1], mu_h=E sum_a h_a Q_a. For a fixed intervention the curve is sum_a h_a Q_a - mu_h
plus R h_A (Y-Q_A)/(p_A pi_A), with treatment p and response pi. For the observed mean use
Q_A-mu_obs+R(Y-Q_A)/pi_A. This follows by differentiating the marginal average and then the conditional
mean on responding rows. Thus for b+g'mu the curve and remainder are the same signed sums.
Conditionally on training, substitution plus the expected correction leaves E sum_a h_a
(Qhat_a-Q_a)(1-p_a pi_a/phat_joint_a) for a fixed risk, and E[(Qhat_A-Q_A)(1-pi_A/pihat_A)] for
natural, plus the fit's unsolved score. Use actual bounded denominators. No new estimated-index linear
remainder, no extra robustness claim for DR-TMLE. Keep its own restrictions and the fit's design
weights, centring and cluster assumptions. The allowance is a finite-sample safeguard, not a coverage
theorem under arbitrary missingness or simultaneous adverse shifts.

### Dispatch, per draw
* Keep R:1354-1551's status, stacks, policy calculation and leverage. Use the original reported
  gradient, discard exactly zero slopes for arithmetic, return unchanged if none. Require all active
  inputs to be levels on [0,1] with a record and surface, one discrete decision, no tilt or splits in
  the record, compatible with each other per H:130 and identical row order, weights, taken, active,
  outcomes (NaNs equal), raw and bounded chances, initial predictions, fold sizes and unit IDs. Require
  positive weight per fold. Compare arrays by value, never object identity. A natural record has
  response, others do not. Keep X441 on ineligible inputs, constant-cell recovery and adaptive pairs.
* Call R:1902 _is_linear once per eligible draw on the full callback vector before assigning any new
  allowance, range or components. Require the reviewed probe to support arbitrary dimension,
  intercepts, numerical and supplied gradients, single and joint movements halfway toward either
  endpoint, including interactions and named zero derivatives. Reject nonfinite or undefined probes as
  nonlinear. Do not infer linearity from a name, matching slopes or fitted value. The finite grid is a
  diagnostic. BASE enumerates 3^active points and skips inactive coordinates. Require the probe review
  to settle scaling and zero derivatives before build. No second detector or silent dimension cap.
* False keeps X441's first-order payments for a single or opposite pair, otherwise its current policy
  calculation. Never confer a fitted range or MOVER on a failed probe through R:1715 either. Keep a
  short-interval note on omitted variance. Where a tangent was paid, say only that finite nonlinear
  movement is unchecked. See section 3.
* True uses the following rules for all scales. Work on reported slopes then multiply gross by outer^2
  once (R:1430-1443). No borrowed shape on a transform, ratio scale or fraction. A later transform uses
  R:2226-2236 instead, including per-draw transforms. Leave the existing deferred pair_transform last.
  Never map a payment twice.
* One nonzero c keeps the fitted level's gross times c^2 (zero if absent, including natural alone). In
  untransformed level/difference output preserve the level's range-logit when eligible even at zero
  gross. Map bounds v to psi+c(v-mu), sorted. Keep the free empty radius and logit movement inside the
  fitted level only.
* For opposite pairs use X441's exact supplied and relative 1e-9 numerical recognition and unit snap
  (R:1957-1966). Orient positive first, spacing c>0. Use the fixed difference kernel at unit spacing
  times c^2. For natural minus static or reverse, delegate instead to attributable with the static
  reference and natural solves, as in R:1864-1899, even iid. Use reference=sum(chances*fitted,axis=1),
  natural fitted[:,0], unchanged means and curves divided by surface row count. Pass iid=curves for iid,
  grouped=(units,curves) for repeated IDs, stamped, curve-t or replicate designs. For singleton IDs
  use T:13860-13891 delayed handling before stamping. Use difference mode at unit spacing regardless of output scale,
  map _PolicyInterval by c*outer once. Retain the fitted skew setting only on unmapped output. Use this
  adapter only for one solve block, no tilt and a static one-hot reference. Otherwise use the general
  kernel. Keep PAR's special empty-only movement with grouped data and observed_variance credit. Never add both payments.
  On mapped output use the adapter's gross through _mar instead of activating skew or keeping its
  _contrast.
* For a plain fixed difference retain X441's shifted bounds, spacing and with_components for eligible
  iid draws, including negative orientation. Shift=psi-c(mu_plus-mu_minus). Exception: for
  fold_evaluated MAR differences match T:14498-14528, no components, skew_interval=False, bounds shift
  +/- c, identity limits. Keep clustered differences component-free. For PAR use its fitted shape
  without MOVER. Do not let approximate curve matching at R:2048 or I:5508 promote other supplied
  slopes to a pair. All other slopes keep the contrast's own unconstrained interval construction.

### General kernel, including the fixed difference
Generalize H:_mar_bound's nonratio difference branch. Reuse its cut loop, floor, qualification,
compensated prefixes, blocking, _moved_means and _mar_nonratio_reach. Leave level, RR, OR, complement
and observed_variance callers and switches intact. For determinism process derived inputs in selected
key order sorted lexically, permuting slopes with them after differentiation. Row indices below are in
surface order.

1. Repeat fold index f by sizes n_f. K blocks. u_i=population.weights_i/fsum(weights in f), w_i=u_i/K.
   Dense unit codes from unique(surface.units). Baseline s is the square root of _cluster_credit(sum_j
   g_j surface_j.curve_i/(K n_f), units). Include rows outside cuts.
2. For each treatment column a take h_ij=record_j.chances[0][i,a]. Fixed entries use J=h,
   F=surface.fitted[i,a], l=w_i g_j h/node.bounded[i,a]. Natural uses J=1(taken=a),
   F=surface.fitted[i,0], l=w_i g_j/response[i,a]. Use stored denominators, including calibrated
   treatment limits and bounded missingness (default nuisance_bound .01, T:591,13630-13690). No
   re-clipping of products, raw order or new epsilon.
3. m_i=w_i abs(sum_j g_j h_ij). Use active rows with m>0. Skip empty use. Seen means active, taken=a,
   finite outcome and w>0. C_a=_cluster_credit of sum_j l_ij residuals_j[0][i] on ALL seen rows, zero
   elsewhere. Combine signed contributions before summing within unit and squaring. This credit is
   independent of cut and deducted once. Use compensated signed sums for cancellation.
4. Use U=initial predictions[0][:,a] of the common population. Stable descending orders abs(sum_j l),
   m/raw (+inf if raw<=0), -U and U with values None,None,0,1. Before sorting use H:1526's lexical rule
   extended to fold,u,all J,all h,bounded,U, taken,all F,all l,observed (NaN unless seen). Preserve
   _qualifying_cuts exactly: no break within adjacent relative 1e-9 ties, separate infinite from
   finite. Count distinct responding units on each prefix. Keep empty or unanimous prefixes, respecting
   the specified value. With r units, q=1-(BOUNDARY_ALPHA_SPLIT*alpha)^(1/r) or 1 if empty. Empty tries
   0 and 1, common zero tries q, common one tries 1-q.
5. Generalize _risk_moves' t=0 prefix columns to arrays indexed by input for the linear branch. Per
   block and fold accumulate uJ and uJF via _running_totals with carry across _CUT_BLOCK. At each
   prefix and endpoint t move each fold mean X_jf to clip(X_jf-sum_prefix,f uJF+t sum_prefix,f uJ,0,1)
   with H:351-374's compensated subtraction. Average moved minus old over K for each input, then take
   absolute signed sum d with g. Do not average absolute fold shifts.
6. Take the maximum per arm over zero, (q sum_prefix m)^2 and d^2 + 1(empty) 2zsd,
   z=reference_quantile(alpha). The latter expands (d+zs)^2-(zs)^2 for unchanged slopes. Call the
   existing reach helper, with responder=d, moved=s and existing finite guards. Sum
   max(0,best/z^2-C_a). Respect _mar_mode and _mar_floor. At I:3085-3090 pay max(legacy addition,
   mapped gross minus node.node_variance,0) once, only with inference. Never multiply this by leverage
   or sum it with the policy allowance.

Combine inside B:1353-1384 before removing draw leverage. I:6549-6557,6889-6899 takes median of
variance+addition+squared displacement from median point, averaging two central values for even counts.
Restore leverage once. Keep the median curve, point, _split_base and _split_added machinery. Never
replay on median inputs.

## 2a. Early challenge
1. Feasibility first, from replay.py and pilot.py. Small12 mean draw 0 needs .0000246245 in the
   known-law replay. Marginal triangle gives .0000181065, combined .0000302933. On 400 draws
   BASE/triangle/combined/oracle hit 336/368/382/376. Combined exact 95% MC interval [.9298,.9731],
   width .02670 vs .02561 oracle. On ordinary 77/80 all four, width .02626. Enough for the large
   defect, insufficient to claim calibration. Net credits are differences of squares and empty noise
   includes 2zsd even when another level has zero addition. See plan-report.md for the counterexamples.
2. Routes and tests in sections 3-4. No inference recovery for an empty arm, withheld level,
   unconverged fit or constant outcome. Existing authorized recovery of the particular stored
   difference remains at R:1565-1710. Retarget, refit, serialization, clusters, folds, repetitions and
   transformed output use draw records.
3. Hardest inputs. (i) Law 2 CV iid draw 0 has equal SE .245379 but hand MOVER [-.588429,.373438] vs
   fitted [-.738261,.523271]. Removing components fixes it. (ii) Small12 weighted clusters give
   .00013762505 for (1,-1,.4), separate credits .00016557549. Three unweighted splits of the mean
   change the deciding draw 3 to 2, .0000293454 to .0000598034 before leverage. Two give .0000293460 to
   .0000597058. (iii) Named remainder: finite movement of nonlinear functions. Law 2 log RR draw 2 has
   0/504 responses, tangent shift -.91455 vs actual -2.60835. Tangent replay hits 48/80 vs fitted
   79/80. Out of scope by a working decision, open to the review.
4. Stop for owner if affine replay fails independent enumeration, loses a fitted interval or needs a
   new interpretation of missing support. Do not promote a failing coverage cell or change a fitted
   safeguard to make the test pass.

## 3. Implementation and trial merge
* R:1712-1730,1864-2054 separate eligibility, shape and payment. Retain the level and pair shape
  branches. Pass chosen keys, inputs, slopes, outer and probe result into _missing_contrast after both
  branches at R:1712. For eligible plain lines bypass _difference_of_means unless an actual opposite
  pair. Keep restoration first. Replace the clustered-only PAR fallback with the adapter above. Delete
  the general early returns for length!=2 and unequal magnitudes on eligible lines. Share the
  difference kernel with _Mar.make, no second scan. Add a frozen private gross-only record for derived
  linear replay to I:2911's _mar union. It supports replace(gross=...), never _Mar.folds. No new saved
  arrays. H:65-89 and T:13771-13810 already hold fits, unit IDs and solve sizes, plus records with
  follower information. Example saved fit 59736 bytes. No compatibility layer.
* R:1122-1139,1729,2404-2428 and I:552,3031,3096-3116. Track successful checking separately from
  positive gross. Return a checked boolean with the estimate. Replace the blanket clear at R:1730 for
  these calls. Clear only the corresponding missing-outcome _DROPPED_REASON, including a checked zero.
  For nonlinear MAR callbacks retain X441's omission reason when applicable. Add a separate private
  nonlinear note bit on a failed probe, propagated by transforms and any split, rendered once from
  ordinary support after replacement. Say "A nonlinear contrast can miss the effect of hidden outcomes.
  For risk or odds ratios use ratio() with kind='rr' or 'or'. For attributable risk or fraction request
  par or paf at fit time." Conditional guidance for point MAR risks only. No guessing target identity
  from a callback.
* Trial R:1154-1179,1575-1579,1605-1609,1790-1795,2443-2485 and I:3206-3226,3381-3394. Preserve
  _policy_input and the trial's active-slope reason mask. On a complete MAR check clear the MAR flag
  and reset _missing_drop=False in the same replace. Preserve a real dropped policy reason, _UNCHECKED,
  _DERIVED_REASON, existing policy payments and all unrelated findings. Keep the trial's missing marker
  on PAR. No new hidden-variance caution. Check before and after aggregation. Trial law 2 mean SE
  .007034 to .122672 keeps four findings, zero about hidden variance. (0,1) inherits four arm-1
  findings vs zero naming ey0 alone, SE .0107003. For verified affine calls only, findings should
  follow nonzero slopes. Give this cross-route change its own X413 decision and tests (events, pooled
  rows, bootstrap and notes too). X445 preserves current findings. A zero derivative alone does not
  establish that a nonlinear function ignores an input.

## 4. Tests and mutation controls
Extend tests/unit/test_policy_ratio_interval.py:2174-2269,2400-2472. Use its _lr (logistic_regression)
and _ix. Replace omission expectations for eligible lines, including supplied gap 1e-10. Never snap
supplied unequal slopes. Test negative scaling, intercept, all zero, unused inputs, numeric gradients
and nonlinear squares and interactions. No text assertions. Use abs 1e-11, rel 1e-8 for arithmetic,
1e-7 relative for refits. Enumerate small binary W,A,R,Y tables independently: sum p(W)Q_a for truth,
perturb each atom and compare the derivative to the centered signed curve (use law 0, score
1(atom)/P(atom)-1 on each positive atom), then enumerate whole prefixes directly with unit sets and
explicit endpoint replacement. Include unequal folds, raw zero, ties, block boundaries, node variance
.01 against gross .04 and legacy .02 (pay .03), one responder, opposing movements, row reversal and
positive rescaling of weights.

* check.py compares largest absolute SE/limit gap over j=2,3 draw 0, iid/IDs of four, unit/zero
  weights, in sample, five-fold pooled and fold evaluation with one/three draws (40 fits). Zero every
  13th row, whole clusters for clustered CV. Fitted level vs X441 <=8e-14, plain combined loses up to
  .605217 in endpoints. Fixed difference replay <=8e-14 except single-draw iid fold evaluation, up to
  .149959. shape.py fixes all four exceptions to <=3e-16. PAR in 24 allowed fits <=6e-15 with combined,
  BASE iid misses by .00509239, clustered agrees. CV PAR refuses. Assert shape, component eligibility,
  bounds, SE and limits against fitted values including ordinary zero gross. Keep exact fitted PAR
  since observed_variance has different qualifying moves, despite agreement on these draws.
* Small12 mean BASE .00542101 to .00772533, near difference .01079083 to .01539288. Width .060424 vs
  .060551 at -1, .048133 at +.01 vs .046858 at zero (range link). Three arms from attack.py draw 0,
  (1,-.5,-.5) missing .00012208884 variance. mutate.py clustered weighted (ey1,ey0,ey_obs), (1,-1,.4),
  BASE lacks the MAR term. Check it separately. Correct .0001376250501, square before grouping .0001360812864,
  absolute slopes .0001755014763, omit empty 0, separate credit .0001655754864. Reverse input and slope
  order gap <1e-18. Also swap only slopes to catch positional reuse. Compare inversion, test and
  interval readers, log transform and ratio-scale payments on a positive mean (divide gross by mean
  squared).
* routes.py retarget, four bootstrap draws and load all give mean SE .005421 to .007725. Bootstrap
  diagnostic and hidden bits stay true (R:3352-3365,3375-3403). No new bootstrap for medians. Constant
  zero and no response among 1022 treated both DataError. Bounded Gaussian SE .005444, addition zero,
  no binary records. shape.py one-step .005421 to .007725 and DR-TMLE .005528 to .007865 use T's path.
  Longitudinal restored difference .015563 and point rule .015644 keep their .000009720 policy payment,
  means withheld. Use the deterministic table of tests/unit/test_constant_level.py:2504-2546 with
  logistic_regression. Continuous survival mean .007508, zero MAR records. Longitudinal
  estimator.py:3106,3129 and survival/result.py:1506 under src/cleverly keep existing policy checks and
  omission sentences where due, as do mediation, blip, structural and adaptive callers without point
  surfaces.
* R:849-881,2431-2457 and M:1542-1564,1834 stay. Mean plus ey0 identity band critical 2.169175
  unchanged, [.043139,.066657] to [.038141,.071656]. Covariance diagonal .000029387 to .000059681,
  cross .000026045 unchanged. Fitted simultaneous family unchanged. No matrix gives every allowance:
  A(1,1)+A(1,-1)=.000242303 vs 2(A(1,0)+A(0,1))=.000144852. Keep diagonal documentation and median
  operator-norm selection. Test explicit bands and covariance.

## 5. Studies
audit.py on committed rows found 253 registrations, 4260 summary and 421129 property rows, zero
explicit callback labels. Cross-check all 11 call sites: four law/gate helpers, seven learned-rule,
longitudinal or working-parameter calls without eligible point surfaces. No registered cell identified
that moves. X426 scores fitted outputs. Under docs/development/method-benchmarking.md:745-775 no fix or
invalidated verdict, no rerun or Recorded before row. Repeat audit at build, inspect aliases and
indirect calls on merged tree. Record newly affected numerical rows and apply both tests again.

Google after build and independent design review. One new gated coverage study, mar_linear, n=2000,
1800 draws per law, fresh undrawn root 1844529787. Streams [root,law+1,i,1] for i=0..1799, laws 0,2,6
of tests/studies/mar_hidden.py:146-200. Draw W,A,R,Y as show.py with corresponding j=0,2,3. Use
check.py fit in sample, ordinary production targeting, _ix outcome and response, _lr treatment. No
oracle nuisances. On the same frame call public contrast with analytic gradients for (.5,.5),(1,-.99)
on ey1,ey0. Split controls at even zero-based indices to A=2, refit ey, evaluate (1,-.5,-.5) in order
1,0,2. Both controls have risk b, treated u from Q@[1-p,p]. Truth (u+b)/2,u-.99b,u-b. Separate negative
control stream [root,7,i,2] on law 6, disable only the general replay for the mean. It must miss the
coverage gate. Compare widths and paired no-addition diagnostics descriptively.

Require >=1686 delivered inclusive hits per positive cell. Exact binomial upper tail at .92 is .004169,
pass at .95 is .994806, fail at .90 is .999999977. Union lower bound .95325 over nine at .95, still
above .9532 with control at .90. At .94 individual pass .74332. Recompute all probabilities in a design test
with binom.sf/cdf. No matching external comparator identified. Coverage only, no calibration or learner
claim. smoke.py 30/law 11.746 CPU seconds, 30/29/29, 30/30/30, 29/29/29 hits. Control proxy 24/30.
Budget 705 s plus <=247 s at full pair cost for control, .265 CPU-h, reserve .6 including reads. No
larger exploration needed. No registered draw before declaration.

Freeze tests.studies.evidence.shards.Plan in law,role,i order, one key per frame with both fits and
three children (one fit/child for control), 100 consecutive keys per shard, 72 shards. Use shared
runner and reading.read, resume and bad-merge tests, one attempt, no replacement. Lost, withheld or
nonfinite intervals count as misses, preserve would_cover separately. Require complete accounting and
zero unexpected failures. Report bias, spread, SE, width, caution counts and exact 99% intervals. Any
red blocks shipment pending diagnosis. Check implementation and truth first, then paired fresh
exploration. No margin changes or buying draws. Confirm apparent undercoverage separately on >=3000
disjoint draws before narrating. A defective run requires correction and fresh declaration. A failed
control blocks the claim.

## 6. Plots and assessment
No new public kind, class, engine, estimand, option, support key or sweep entry. All plots, refutations,
validation and sensitivity operations retain their input types and fit routes. Consumers of the changed
interval must see its new limits. Run the existing plot matrix, capability sweep and bootstrap/refit
checks. No new exemption.

## 7. Docs
Update B:1292-1326, R:849-856,1271-1346 and docs/technical-reference/inference.md:158-170,
1322-1338,3776-3803. Explain credited replay, shape exceptions, matrix limits and nonlinear remainder.
Link results in docs/technical-reference/evidence.md and its sibling
method-evidence/validation-grid.md. No X445 entry in docs/roadmap.md at BASE. Run docs impact and
update any further readers.

## 8. Order and limits
Independent challenge first. Resolve X441 probe review and X413 trial integration. Write failing tests,
factor shared arithmetic with fitted equivalence checks, route callbacks, check flags and readers,
review build, declare and review study, run Google, publish evidence. Estimate 180-260 production lines
changed, 250-350 test lines, 300-450 study/design lines plus docs. Do not change fitted estimators,
nuisance bounds, cut thresholds, calibration, leverage, multiplier law, registered seeds, old study
outputs, general status precedence or caution thresholds. No wording or module-hash gates.

## 9. Open questions
Accept a finite diagnostic as the definition of linear here? Yes, conditional on the independent probe
review. Extend to arbitrary nonlinear movements? No, retain the named remainder. Filter inactive
findings now? No, settle across readers with X413.
