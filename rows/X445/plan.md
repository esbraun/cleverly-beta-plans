# X445 | Hidden outcomes in linear contrasts
Rev 2, 2027-01-02

## 0. Sources read
Library 53895661d80292e14f96c88f66a76e2ec4507fc7. Paths R, H, I and M mean
src/cleverly/inference/{results,_hidden,influence,multiplier}.py respectively. T and B mean
src/cleverly/estimators/{tmle,base}.py. Trial means cc7c4f7e. R:1385-1483,1557-1595,1743-1766,1899-2115
give the delta stack and X441. H:65-140,194-236,296-374,458-505,1077-1279,1293-1593 give records, moves
and credits. T:12700-12817,13541-13720,13771-13980,14469-14528 give their producers.
I:3085-3151,3461-3478,3669-3718,3826-3829,5508-5570 give payment and interval shapes. CLAUDE.md:21-52,
docs/architecture-invariants.md:10-53 and docs/roadmap.md:229-246,368-398 set the evidence and
compatibility rules. Apply guide/cautions.md. Only X441 moved inference since c0932d07.
At BASE _is_linear tests endpoints too. _attributable_difference covers iid and grouped data.
The review and these working decisions remain open to build review.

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
* Pay every gradient, including nonlinear callbacks and lines rejected by the probe. Keep the
  existing wide secant verification and numeric pair tolerance max(relative 1e-9, noise), with
  noise=2e6 eps abs(value) unless verified or supplied. Use remaining slopes as computed, without
  snapping small entries to zero. Never reduce a BASE allowance. Probe the full callback once,
  reusing verification. The probe controls only fitted shape versus symmetry and the note about
  unchecked nonlinear movement. Preserve findings even on zero slopes.
* Multiply gross by outer squared once (R:1464-1475). No borrowed shape on mapped output.
  Later maps use R:2289-2295. Keep deferred pair_transform last.
* One nonzero c keeps the fitted level's gross times c^2 (zero if absent, including natural alone). In
  untransformed level/difference output preserve the level's range-logit when eligible even at zero
  gross. Map bounds v to psi+c(v-mu), sorted. Keep the free empty radius and logit movement on this single level.
* For opposite pairs use X441's exact supplied and relative 1e-9 numerical recognition and unit snap
  (R:2006-2012). Orient positive first, spacing c>0. Use the fixed difference kernel at unit spacing
  times c^2. For natural minus static or reverse, delegate instead to attributable with the static
  reference and natural solves, as in R:1899-1939, even iid. Use reference=sum(chances*fitted,axis=1),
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

### General kernel, except single levels and fitted opposite pairs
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
   max(free,best/z^2-C_a), where free is the largest nonnegative
   (_empty_radius(d,s,z,alpha)/z)^2-s^2 over empty prefixes with combined d and s.
   Keep _mar_mode and _mar_floor. At I:3085-3091 pay max(legacy addition,
   mapped gross minus node.node_variance,0) once, only with inference. Never multiply this by leverage
   or sum it with the policy allowance.

Combine inside B:1353-1384 before removing draw leverage. I:6549-6557,6889-6899 takes median of
variance+addition+squared displacement from median point, averaging two central values for even counts.
Restore leverage once. Keep the median curve, point, _split_base and _split_added machinery. Never
replay on median inputs.

## 3. Implementation and trial merge
* R:1743-1766,1899-2046 separate eligibility, payment and shape. Keep restoration first and
  _missing_contrast as the only plain difference component route. Preserve _PolicyInterval.symmetric.
  Reuse the fitted difference scan unchanged. Generalize blocked prefix arithmetic for other slopes.
  Add a frozen gross-only record to I:2912, never passed to _Mar.folds. No saved arrays.
* R:1125-1141,1765,2289-2295,2468-2489 and I:2931,3104-3115. Track a completed check even
  at zero. Clear only a resolved MAR omission. Preserve policy flags. Carry a separate nonlinear
  note through transforms and any split. From ordinary support explain once that hidden outcomes
  may move a nonlinear contrast further and point to ratio(kind="rr" or "or") and fitted par/paf.
* Trial R:1154-1179,1575-1579,1605-1609,1790-1795,2443-2485 and I:3206-3226,3381-3394. Preserve
  _policy_input and the trial's active-slope reason mask. On a complete MAR check clear the MAR flag
  and reset _missing_drop=False in the same replace. Preserve a real dropped policy reason, _UNCHECKED,
  _DERIVED_REASON, existing policy payments and all unrelated findings. Keep the trial's missing marker
  on PAR. Leave all findings and labels alone.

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

* Compare within each run, including DR-TMLE. Reproduce check.py's 40 fits and 24 PAR routes,
  shape.py, routes.py, covariance and explicit bands. Compare fitted levels, ATE and PAR, CV shape,
  mapped payments, split medians and refusals. Include a restricted-domain line with several slopes.
  On weighted clustered (1,-1,.4) mutate grouping, signs, empty cuts, free and joint credit.
  Reverse key order, swap slopes alone and check a three-arm split by covariate as well as parity.

## 5. Studies
audit.py on committed rows found 253 registrations, 4260 summary and 421129 property rows, zero
explicit callback labels. Cross-check all 11 call sites: four law/gate helpers, seven learned-rule,
longitudinal or working-parameter calls without eligible point surfaces. No registered cell identified
that moves. X426 scores fitted outputs. Under docs/development/method-benchmarking.md:745-775 no fix or
invalidated verdict, no rerun or Recorded before row. Repeat audit at build, inspect aliases and
indirect calls on merged tree. Record newly affected numerical rows and apply both tests again.

Google after build and independent design review. One new gated coverage study, mar_linear, n=2000,
4000 draws per law, registered root 1844529787. Streams [root,law+1,i,1] for i=0..3999, laws 0,2,6
of tests/studies/mar_hidden.py:146-200. Draw W,A,R,Y as show.py with corresponding j=0,2,3. Add small8 as index 7, small12 with prevalence .008. Use
check.py fit in sample, ordinary production targeting, _ix outcome and response, _lr treatment. No
oracle nuisances. On the same frame call public contrast with analytic gradients for (.5,.5),(1,-.99),(1,.1)
on ey1,ey0. Split controls at even zero-based indices to A=2, refit ey, evaluate (1,-.5,-.5) in order
1,0,2. Both controls have risk b, treated u from Q@[1-p,p]. Truth (u+b)/2,u-.99b,u+.1b,u-b. Separate negative
control stream [root,7,i,2] on law 6, disable only the general replay for the mean. It must miss the
coverage gate. Compare widths and paired no-addition diagnostics descriptively.

Require >=3724 inclusive hits per positive cell. Test binomial operating probabilities at .92,
.94 and .95. Report (1,.1) without free descriptively only. Reserve 1.5 CPU hours.

Freeze tests.studies.evidence.shards.Plan in law,role,i order, one key per frame with both fits and
four children (one fit/child for control), 100 consecutive keys per shard, 200 shards. Use shared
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
