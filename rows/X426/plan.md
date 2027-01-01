# X426 — Missing outcomes in point means, differences and ratios
Rev 1, 2027-01-01
## 0. Sources read
Library f53face3e2e2b3bfe2810f4562e5e466f2764da6. Code below relative to src/cleverly.
CLAUDE.md, docs/architecture-invariants.md and docs/development/{contributing,
testing-strategy,method-benchmarking}.md govern implementation and evidence.
No X426 entry found in docs/roadmap.md. Use the supplied six-point scope over
plans ceab2c3a2. Read guide/{science,early-challenge,cautions,studies,step-prompts}.
X424 independent-plan-review.md and its logratio.py explain the omission.
clustered.py read at cd868fe14. X424 amendment 46c263f84 plan §§2–3, report
and probes give the scan and guard. Its initial subtraction is withdrawn.
Use the supplied correction below. X424 rev 3 and X428 contracts unavailable.
X399 supplies the tilt boundary and review laws. No external theorem invoked.
## 1. Scope in decision order
1. Native rr and or bypass pair construction (targets/builtin.py:1050-1084).
   Later ratios check shared followers (inference/results.py:1185-1196,2584,
   inference/_hidden.py:110-135). Opposite arms share none. Both native
   additions zero on 450/450 thin fits. Natural comparator paid slope on
   106,147,101 of 150 in few, extrap, ref_p2 (_hidden.py:558-562,594-648).
2. Add exact log movement with slope floor. Independent extrap hits/500
   RR 305→457, OR 306→459, ey0/ey_obs 377→489. Keep every point and status.
3. Include fixed discrete shared policies with the same substitution structure.
   Static vs known rule RR 2.007321 [.496931,7.829184], old addition .475960.
   Leave longitudinal/estimator.py:3263, survival/result.py:1609,
   survival/longitudinal_result.py:728 and estimators/mediation.py:1453-1465,673
   unchanged. A .15→.05 risk gives 1.099 absolute log movement vs .667 slope
   for a simple ratio, including a relative mediation pair with fixed reference.
   Survival complement .85→.95 gives .111 vs .118. Neither calculation supplies
   the sequential joint move or cross-world regression. Zero such routes licensed.
4. Include independent clusters. Blocks of four iid rows, extrap hits/500
   RR 311→463, OR 311→464, natural ratio 284→460. PAR and PAF stay entirely
   with X424/X428, including later equivalent attributable calls.
5. S2. X413 be5b42774 thin_data/poor_overlap on each affected mean, ATE and
   three ratios, every few 150, extrap 500, ref_p2 150, separately iid and
   grouped. Silent coverage undefined in each (0 silent). Other arm silent hits
   iid 143/150, 471/494, 144/150. Ordinary silent ratios 142,141,143/150.
6. Include fixed arm means and differences. Review seeds few ATE 108→299,
   ey1 120→299 of 300. Each widened 206. Both 1→45 hits on 45 supported,
   all 45 and all 255 experimental carry poor_overlap on X413. Extrap ATE
   183→296, ey1 184→287. ref_p2 ATE 97→300, ey0 85→300. No label work.
Eligible: point binary Y with declared missing outcomes, one discrete assignment
node and available policy-specific targeted substitutions. Include multi-arm,
known rules, fixed mixtures, strata and calibrated variants satisfying this
contract. Include either orientation against natural course for log ratios.
Exclude standalone natural course, adaptive or estimated policies, shifted doses,
nonzero tilts, continuous responses, multiple nodes, smooth custom transforms,
non-substitution estimates and complete data. No new option or refusal.
Keep existing unsupported, unconverged and undefined cases exactly as on BASE.
## 2. Theory and implementation rule
For consistency, conditional exchangeability for intervention, MAR given W,A,
and positive treatment and observation probabilities g_a,p_a on support,
Q_a=E[Y|W,A=a,R=1] identifies B=E sum h_a Q_a for fixed policy h and
O=E Q_A. Differentiate the W law to get sum hQ-B and the conditional outcome
law to get h_A R(Y-Q_A)/(g_A p_A) by conditioning on W,A,R. Their sum is
the curve D_B. For O differentiate the joint W,A law to get Q_A-O and add
R(Y-Q_A)/p_A. Both residuals integrate to zero, orthogonal to response scores.
Plugging hats into B plus expected curve minus B_true leaves exactly
E sum h(1-gp/(g_hat p_hat))(Q_hat-Q), by averaging RY first. For O replace
sum h by averaging over A and gp by p. Thus product remainder. No estimated
index linear remainder. Require negligible score error, product o_p(n^-1/2),
consistent curves with empirical process control or valid cross-fitting, finite
variance, bounded weights and denominators away from zero. Sum curves within
independent bounded clusters. Existing engine-specific conditions still apply.
For means x,y use F=x, x-y, log x-log y, or logit x-logit y. Curve sD_x+tD_y,
(s,t)=(1,0),(1,-1),(1/x,-1/y) or (1/[x(1-x)],-1/[y(1-y)]).
On interior compact sets bounded second derivatives give quadratic remainder.
Use original gradients and reporting scale, never reconstruct means from slopes.
Pass this context to X424's helpers. At level a take H,J from the two policy
chance columns (zero for absent operand), fitted g for natural. w normalized
over the evaluation population. Use actual fold shares below. U is the initial
per-level prediction from the fixed arm record (first fixed operand).
Use positive M=w|sH+tJ| only. Let L=wsH/node.bounded[a], V=wtJ/node.bounded[a].
For natural replace its term by w times its slope divided by response[a].
Retain calibrated variance factors and existing raw vs bounded distinction.
Followers are taken==a with finite outcome on positive-weight active rows.
Use all followers for credit, only those inside prefixes for counts.
_qualifying_cuts scans descending |L+V|, M/node.raw[a], -U, U, separately.
Positive divided by zero sorts first. Keep whole adjacent relative 1e-9 ties,
infinities separate from finite. First two allow homogeneous zeros or ones,
third zeros only, fourth ones only. Empty always qualifies, mixed never.
m counts distinct responding units per prefix, a cluster counted once even
with several responses, disagreement still mixed. q=1 if empty else
1-(alpha/2)^(1/m) via node_variance.py:107. This inverts the probability
of m identical misses at common risk for a fixed independent sample only.
_risk_moves tries T=q for zeros, 1-q for ones, both 0 and 1 for empty.
For each operand in each evaluation block use u=w times its policy chance,
replacing chance by I(A=a) for natural, including missing outcomes. On the
cut in that block return C=sum u Q* and A'=T sum u, Q* the actual targeted
level surface for that operand or targeted observed surface for natural.
_moved_means returns fsum(start,-C,A') per operand. Check the full weighted
surface reproduces its reported mean. Never substitute U for Q*. Use shared
compensated prefixes with deterministic tie order including block, weight,
chances, response, U, taken, both surfaces, coefficients and outcome (NA last).
Clip roundoff to [0,1]. For log require each moved risk >8 ulp(max(start,C,A')).
For logit also require each complement >8 ulp(1). Reject direction before
division on failure in any affected block. Skip nonfinite or squared-overflow
candidates. Keep slope at poles. No fixed risk floor or finite boundary promise.
For stacked predictions one block. For validation folds w sums to one inside
each fold over all rows. For pooled scan, slope and credit divide w by K
and use block gradients. One order, m and T across folds. For native fold
functions take absolute mean signed F(new)-F(old), untouched folds zero.
For later functions of averaged means first average moved means then apply F,
using pooled gradients in scan. For range-logit mean also take the larger of
raw change and absolute change of logit of averaged mean times x(1-x) at
original pooled x when both interior and guard passes. All sums use fsum
or compensated prefixes. Keep maxima over all directions and cuts per level.
Slope floor is max q sum_cut M. Call larger reach D (default zero).
_mar_bound returns sum over levels of positive parts of
(D/reference_quantile(alpha))² minus sum_units (sum_followers in unit
[L residual_x + V residual_y])², within level. Combine before squaring.
Use X428 grouping, one row per independent unit by default. Preserve old
bound separately. Set _added=max(old_added,_mar_bound-node_variance,0)
with absent node zero. No second credit or extra parent variance. Apply only
to supplied analytic inference. Freeze addition at fit alpha as BASE does.
For MOVER differences with increased addition union original limits with
psi ± (reference_quantile(requested alpha)*plugin_std_error + margin),
before ordinary range/allowance operations. Invert identical limits for tests.
Keep existing interval readers elsewhere. Preserve original limits by union
if recalculating parent or skew inputs could narrow either end.
Sufficient negligibility check for fixed arms and folds with bounded clusters,
bounded unnormalized weights and block totals of order n: uniformly over
qualifying cuts assume mass before normalization O_p(m+log n) and weighted
sum |Q*-v| on nonempty cuts o_p(sqrt n) per surface for common outcome v.
Since m q <= -log(alpha/2), replacing v costs O_p(log n/n), also on empty
cuts by mass alone. Removing Q* instead adds o_p(1/sqrt n). Bounded gradients
give the same order after composition, so squared supplement o_p(1/n).
No general finite-sample coverage, independence after selection, or calibration
claim for rare-response sequences. This is an interval safeguard.
## 2a. Early challenge
1. Before design completion require 90% overall as a feasibility screen.
   Original extrap RR 99/150 needed 36 more. Initial removal gave 126.
   Corrected 140, truth replacement 122 with floor. Extended 305→457/500,
   needed 145 more, truth 401. Oracle keeps fitted remainder and safeguards,
   moves to conditional truth only inside selected cuts. It cannot certify
   coverage or bound endpoint reach. Without slope grouped natural reaches
   455 vs 460, truth 385 vs 422. Keep floor. See probes/oracle.py.
2. probes/attack.py plus §4 cover routes. Draw 4 reload/refit/reverse lower
   .210610, every 13th weight zero then ×37 .220207 both, five stacked folds
   .210287, grouped .210468. BASE three repeats 2.258646 [1.849680,2.758034].
   Natural fold evaluation already refused (estimators/tmle.py:7669), arm-only
   later RR 1.675369 [1.448476,1.937803] zero addition. Constant 0/1 DataError.
3. Hardest inputs, extrap:
   - Empty draw 4 RR 2.327422 [2.021811,2.679228] needs log 2.486989.
     Initial 2.344654, corrected 2.391993. Lower .210610, oracle .241915,
     truth .193548. Remaining .033844/.159012 alone exceeds truth.
   - Same draw natural upper 1.637347→1.709577, oracle 1.665769 misses
     1.675676. Using received mass changes both parts of the move.
   - Draw 54 one of five 1+1 cuts in 500, no eligible cut. RR lower .684645,
     natural upper 1.042368. All five miss both iid, all warned. Of 43 iid
     RR misses 37 empty and six mixed. Grouped RR covers all five.
4. Stop on loss of estimates, unexplained narrowing, missing targeted identity,
   failed feasibility on integration or unresolved second challenge. Park for
   owner decision. No withdrawal of ordinary intervals.

## 3. Code at BASE

- targets/base.py:631-660,715-769 and inference/influence.py:6625-6698,
  7247-7306 supply substitution inputs. Retain immutable per-policy targeted
  matrices, natural observed vector and reported block means in X424 records.
  estimators/tmle.py:10643,12931 separate solves, :12465-12486 request
  records also for ratios alone using ordered native codes, :13206-13386
  preserve masks, calibration and :13436-13508 attach to all eligible outputs.
  Embed strata at :12734-12777, retain fold semantics :13945-14005.
- inference/_hidden.py:64,154-204,222-268,416-488,542-648 add _mar_bound
  independent of legacy follower gate. inference/results.py:1175-1212,1449,
  1592,2371-2584 carry context for later named ratios and differences before
  shared checks. Preserve incompatible, identical and attributable handling.
- inference/influence.py:2397-2440,3019-3104 finalize once after legacy
  checks including early returns, independent of skew or cluster gate. Keep
  baseline components for MOVER. :3273-3346,3432-3474,3537-3558,3590,
  3655,3756,3918 use same scalar/grid limits and inversion. :4119,4316,
  5390-5460,6432-6520 propagate through copies, splits and scale transport.
  Scale variance by squared map slope. results.py:842-880,1764,1997 keep
  curve covariance distinct from diagonal supplements and leverage.
- estimators/base.py:1525,1557 recompute per retained split before existing
  median pooling, no second pooled scan. estimators/tmle.py:4467,10003
  regenerate on refit and retarget. No fabricated payload on legacy loads.
  Leave bootstrap results.py:2845 and joint inference/multiplier.py:1553
  resampling laws unchanged. Test any downstream reads of revised SE.
- No dispatch from estimators/iptw.py:2058-2175, inference/influence.py:7127-7220,
  7308 or sensitivity/_tilt_targeting.py:817 without eligible substitution.

## 4. Tests

Extend tests/unit/test_policy_ratio_interval.py:59,113,236,253,477,538.
Use slow direct enumeration against shared scans, tolerance 1e-11 absolute
and relative, exact unchanged controls. Require each mutation to fail.
- W binary laws §5 and §2a fixtures. Swap arms, reverse ratios, complement
  OR, compare native alone/joint/later. Replace Q* by U, received by fitted
  chance, omit missing rows or move one side only. Verify draw 4 numbers.
- Empty both directions, single zero/one, mixed, nonendpoint, tied prefixes
  and raw zero. At x=.25 subtract .25 then add 0, 4 and 16 ulps of .25,
  reject first two log candidates, keep third. Test upper OR pole, tiny
  positive starts and overflow. No zero-weight follower. Check mask under
  missing treatment and inactive strata. Constant outcomes retain refusals.
- Shared and disjoint policies, mixture, multi-arm, calibrated vs raw, CDE
  if single eligible node, reciprocal cancellation and opposite residuals
  .03,-.02 in one cluster give .0001 vs .0013 separately. Duplicate follower
  leaves m=1. Check node .01 against gross .04 and old .02 gives .03.
- Signed fold changes +.3,-.1 give .1. Compare log of averages to average
  logs, invalid one fold, stacked, one/three repeats, X396 median and X385
  restored copies. Refit, retarget, serialization, row shuffle, weight ×37,
  unit map ×10 gives variance ×100. Unconverged status, no interval revival.
  Check MOVER union, p inversion, bands, joint covariance, bootstrap, tilt
  zero parity, nonzero unchanged. Repeat §1 caution table at integration.
- Run tests/unit/test_estimator_invariances.py (X415, 90s), focused suites,
  capability sweep, plotting matrix, serialization and full required checks.

## 5. Studies

probes/count.py reads 253 registrations and committed summary/properties.
Candidate rows/replicate reads, including related controls and duplicates:
- Gated stands: tmle_mar 22/34000, tmle_mar_attributable 20/32000,
  tmle_cde 46/169600, drtmle_mar 17/26000, in_sample_design_width 5/100000.
- Reporting stands: ctmle_derivative 2/3600, tmle_mar_arm_indexed_cvtmle
  62/91200, drtmle_mar_multi_arm 31/41200, drtmle_composite 60/70800,
  composite_tmle_targets 182/1584400, small_sample_wald 2/4000,
  drtmle_one_wrong 3/3000, drtmle_oat_per_arm_strata_missing 48/41600,
  default_bands 4/9600.
- 2,211,000 reads in candidate families, no exact moved-fit count. Selectors
  can miss dynamic aliases. Lean checkout lacks rows.parquet, replicates.parquet,
  property-replicates.parquet and saved cut inputs. Other registrations presumed
  unaffected subject to build audit. policy_ratio_interval missing attributable
  checks belong elsewhere, ovb_limit_coverage.py:347 uses its own curve.
- docs/development/method-benchmarking.md:680-712. Zero established reruns.
  No targeted registered failure or evidence invalidating these verdicts.
  Reporting changes alone do not trigger. Well-populated discrete groups
  suppress homogeneous prefixes. For width (_design_width_law.py:149,244-280,
  317-351) probes/levels.py 150 fresh missing_2k fits zero ATE SE shifts,
  projected .984228 vs 1.07. Recheck on build. Record stands in
  tests/canonical/recorded-before.md and each StudyRecord.document.

New mar_hidden gated stress coverage only, no SE calibration claim. See
probes/study.py and runner-brief-mar.md. One n=2000. Binary W and independent
A with probabilities .25,.4, Q rows (.05,.05),(.05,.22), response .9 except
treated W=1 .65 ordinary, .01 few. extrap .5,.5, Q (.01,.30),(.05,.01),
exception .002. ref_p2 ordinary assignment, Q (.05,.22),(.10,.10), exception
untreated W=1 .007. Expected focal counts 130,2,1,2.1. Add grouped extrap.
Saturated logistic Q,p and logistic g, no splitting. Truth by summation.
Compare RR, natural ratio, OR, both means, ATE. Separate disabled-addition
controls at declared build retaining old safeguards (BASE f53face3e reference):
few RR/OR/ey1/ATE catch omission, both extrap natural cells catch insufficient
slope or cluster bypass. Fixed distinct keys, 16000 draws/group, 8 shards.
Require lower exact two-sided 99% coverage limit ≥.925 ordinary (14886 hits)
and ≥.90 thin (14498), controls below thin threshold. At .95,.914,.84
respectively pass probabilities ~1,.999787,~1. Union lower .994884.
At .90 thin passes only ~.005. These design alternatives are assumptions.
Publish widths, bias, SE ratios, statuses and silent coverage too. Fail on
missing rows. Diagnose red first, confirm shortfall on ≥3000 independent
draws before narration. Fix defects under fresh declaration. No gate tuning
or conservative exception. Only defect-free finite-sample calibration misses
meeting guide/studies.md Red cells go to reporting with owner. Otherwise hold.
48-fit smoke 3.841 CPU s projects 2.845 CPU h plus merge. Google only.

## 6. Plots and assessment

No new class, fitted method, engine, target, estimand, support key or KINDS
entry. Every plot and refutation, validation and sensitivity operation keeps
its capability because inputs and result types persist. Existing interval
readers show revised limits. Exercise current matrix and sweep, no exemption.

## 7. Docs

Update docs/technical-reference/{inference,point-treatment-tmle,
policy-ratio-interval,evidence}.md and §5 notes.
Explain empty and mixed cuts, poles, possible wide intervals and cautions.
Remove X426 from docs/roadmap.md if added by delivery.

## 8. Order

Independent challenge first. Require X424 rev 3 to supply §2 shared scans,
separate targeted surfaces and received mass, guards and signed folds.
Require X428 to expose distinct-unit counts and grouped residual sums.
Verify per-level grouping, tie handling and one-credit arithmetic against
both before build. Resolve differences by review, never fork helpers.
Coordinate X399 tilt boundary, X385 b3db01331/91b14ccb7 restoration and
X396 b825d47a0 split transport (plan absent at pin, read at 173132a90).
X413 plan §2.1 and build-review-2.md: inherit parent cautions using targeting
probabilities and final SE, expose increased _added to few_events, preserve
limits_bind and not_solved. Raw replay iid agrees on poor_overlap. Cluster
replay pending. Recheck after integration. Review build and study design
before declaration run, then register and document.

## 9. Open questions

Keep S2 pending final caution replay, raise to S1 on silent supported failures.
Keep slope given grouped gains. Leave mixed responses for separate evidence.
Treat passing screen as permission for review only. Require Google result
before claiming the stress floor.
