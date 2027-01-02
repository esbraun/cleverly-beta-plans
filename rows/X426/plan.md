# X426 — Missing outcomes in point means, differences and ratios
Rev 2, 2027-01-01
## 0. Sources read
Library f53face3e2e2b3bfe2810f4562e5e466f2764da6. Code below relative to src/cleverly.
CLAUDE.md, docs/architecture-invariants.md and docs/development/{contributing,
testing-strategy,method-benchmarking}.md govern implementation and evidence.
Use six-point scope and plans 8a9c84e84 guide/{science,early-challenge,
cautions,studies,step-prompts}, X426 review M1–M3, minors, mar.py,
cautions.py, X424 review, X399 laws, X424 403e0f501576 and X428 520dbaed
§§2–3 shared contracts. No external theorem invoked.
## 1. Scope in decision order
1. Native rr and or bypass pair construction (targets/builtin.py:1050-1084).
   Later ratios check shared followers (inference/results.py:1185-1196,2584,
   inference/_hidden.py:110-135). Opposite arms share none. Both native
   additions zero on 450/450 thin fits. Natural comparator paid slope on
   106,147,101 of 150 in few, extrap, ref_p2 (_hidden.py:558-562,594-648).
2. Use exact movement and moved-gradient noise on log links, retaining
   BASE as minimum. Independent extrap RR hits 67→100/100, OR 67→100,
   ey0/ey_obs 81→100. No change to points or eligibility.
3. Include fixed discrete shared substitutions (Static vs known rule RR
   2.007321, old addition .475960). Leave longitudinal/estimator.py:3263,
   survival/result.py:1609, survival/longitudinal_result.py:728 and
   estimators/mediation.py:1453-1465 unchanged. Risk .15→.05 gives log
   movement 1.099 vs .667 linear, survival complement .111 vs .118.
   Neither supplies a sequential or cross-world joint move.
4. Include independent clusters. Grouped extrap hits per 100 RR and OR
   67→100, natural 64→100. PAR and PAF stay with X424/X428.
5. With saturated fits X413 repair flags every affected mean, ATE and
   all three ratios on 100 each few/extrap/ref_p2. Silent coverage undefined.
   Unaffected arm silent hits respectively 97,99,91. See §2a for failure.
6. Keep arm means and differences. Review few ATE 108→299 and ey1
   120→299/300 in rev 1, including 1→45/45 supported. All 300 marked.
Eligible: point binary Y with declared missing outcomes, one discrete assignment
node and available policy-specific targeted substitutions. Include multi-arm,
known rules, fixed mixtures, strata and calibrated variants satisfying this
contract. Include either orientation against natural course for log ratios.
Exclude standalone natural course, adaptive or estimated policies, shifted doses,
nonzero tilts, continuous responses, multiple nodes, smooth custom transforms,
non-substitution estimates and complete data. No new option or refusal.
User impact: n=400 ordinary (5% subgroup), 26/150 unpaid RR slopes,
median log width 2.240→2.410 in rev 1. Rev 2 widens 3 of those 26,
median 2.240. Copied few (500 independent groups, four identical rows
each) RR 73→100/100, log width 1.814→5.289.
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
candidates. A rejected direction contributes nothing. If all directions of
an empty cut fail, skip that cut, retain other cuts and BASE. A finite interval
then omits a potentially unbounded case. No ratio slope fallback or refusal.
For stacked predictions one block. For validation folds w sums to one inside
each fold over all rows. For pooled scan, slope and credit divide w by K
and use block gradients. One order, m and T across folds. For native fold
functions take absolute mean signed F(new)-F(old), untouched folds zero.
For later functions of averaged means first average moved means then apply F,
using pooled gradients in scan. For range-logit mean also take the larger of
raw change and absolute change of logit of averaged mean times x(1-x) at
original pooled x when both interior and guard passes. All sums use fsum
or compensated prefixes. For means and differences squared reach is the larger
of squared exact movement and (q sum_cut M)². No ratio slope floor.
For log RR and log OR let D be absolute signed-aggregate change. Set
z=reference_quantile(alpha) even for t. Let s² be the raw curve second moment
of the reported link estimate and s'² the same with gradients at moved means.
Specifically form per-row contributions from original weighted component
influence curves divided by n (do not weight twice). Sum each within X428
units. Sum squares of their signed gradient combination. For validation
use fold-local curves divided by n_f K, fold gradients for native averages,
pooled gradients for functions of averages. Sum across folds inside unit.
Freeze curves, no node terms, df factors, corrections or additions. Cache
the Gram matrix of component contributions. Change only the gradients.
For m=0 use (D+z s')²−z² s². The endpoint displacement and remaining
noise must fit on the same side. For m>0 use D²+z² max(0,s'²−s²), allowing
extra noise only where the local linear variance grows. These are squared
reaches before credit. Maximize against zero over directions and cuts by
level. _mar_bound returns sum of positive parts of each level maximum
divided by z² minus sum_units (sum_followers in unit
[L residual_x + V residual_y])², within level. Combine before squaring.
Apply only if §8 switch passes. Store the raw firing bit as _mar_fired.
Test z=2,D=.3,s=.1,s'=.2 gives .45 empty vs .21 nonempty. Mutate
gradient, cross term, credit and threshold equality independently.
Use X428 grouping. Preserve old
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
give D=o_p(n^-1/2). With Gram norm O_p(1/n) and smooth gradients,
s'²−s²=o_p(1/n), s'=O_p(n^-1/2). Thus even the empty cross term
2Dz s' is o_p(1/n). Max, positive-part credit and gating preserve this order.
No general finite-sample coverage, independence after selection, or calibration
claim for rare-response sequences. This is an interval safeguard.
## 2a. Early challenge
1. Rev 1 oracle on extrap RR kept the fitted complement and moved only
   the selected risks to truth, 401/500 vs 305 BASE and 457 with floor.
   Endpoint movement can exceed truth. M1 recheck.py vs mar.py mix gross
   bounds within 1e-10 on ratios and ATE, first four draws per iid thin law.
   Five pooled folds extrap RR/OR/natural 100/100 each. Grouped RR median
   log length 5.56→28.60 even without floor. Do not claim short intervals.
2. §4 plus attack.py. BASE repeat RR 2.259, CV arm-only later RR 1.675,
   natural CV already refused, constant 0/1 DataError. Recheck all after join.
3. Attack §2a. Dropping only A×W in response fitting (few-main) leaves
   all 100 ATEs unmarked, 10 hits vs 85 ungated. Draw 0 interval
   [−.02971,.01112] misses .0425. All experimental. Extrap-main 7/100
   silent, all seven miss RR. Mixed draw 54 (rev 1 seeds) has no cut,
   RR lower .684645 misses .193548. No universal protection under MAR.
4. Stop for failed parity, missing required surfaces or a failed gated study.
   Saturated small12 ey1 130/150 hits, all four silent covered.
   Escalate silent misses now as S1 pending owner decision, no label patch.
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
  chance, omit missing rows or move one side only. Require agreement with recheck.py.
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
probes/count.py reads 253 registrations. Candidate summary/property rows:
- Gated stands: tmle_mar 22, tmle_mar_attributable 20, tmle_cde 46,
  drtmle_mar 17, in_sample_design_width 5.
- Reporting stands: ctmle_derivative 2, tmle_mar_arm_indexed_cvtmle 62,
  drtmle_mar_multi_arm 31, drtmle_composite 60, composite_tmle_targets 182,
  small_sample_wald 2, drtmle_one_wrong 3, drtmle_oat_per_arm_strata_missing
  48, default_bands 4. Other studies presumed unaffected, verify aliases.
- 2,211,000 replicate reads including controls/duplicates. Exact movement
  unknown without rows, replicates, property-replicates parquet and cut inputs.
  docs/development/method-benchmarking.md:680-712: no registered failure
  targeted or passing verdict shown invalid. Reporting shifts alone insufficient.
  levels.py missing_2k zero SE shifts/150, projected .984228 vs 1.07.
  Recheck and record stands in tests/canonical/recorded-before.md and StudyRecord.document.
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
slope or cluster bypass. Also gate all six outputs on five stacked folds
extrap (j=8). Report copied few (j=12), and separate count-gated RR with
slope retained alongside new reach on extrap (j=11, width control).
j=9,10 use independent standard normals W,V,T. Logits for treatment,
response and outcome respectively are −.3+bW−.3T, c+dV−.3A and
−3.2+.6W+.4V+.5A. Good (b,c,d)=(.4,1.6,.3), poor (.9,.9,.8).
Logistic main effects, truths by 40 vs 60 node Gaussian quadrature.
Report both. Require nonempty silent sets per good output and exact BASE
limits on every silent fit. Pair each fit with X426 disabled on same build.
Require off parity with pinned main on fixtures. Report width in working
units (log for ratios), paired relative width, coverage and silent subsets.
Fixed distinct keys, 16000 draws/group, 8 shards. Require lower exact
two-sided 99% coverage limit ≥.925 ordinary (14886 hits), ≥.92 thin
(14809), omission controls below thin. At .95,.94,.84 respectively
each pass probability and family lower bound exceed .99999999999,
assuming deterministic parity and available silent examples. At .92 thin
passes only ~.005. No gate on reporting widths.
Publish widths, bias, SE ratios, statuses and silent coverage too. Fail on
missing rows. Diagnose red first, confirm shortfall on ≥3000 independent
draws before narration. Fix defects under fresh declaration. No gate tuning
or conservative exception. Only defect-free finite-sample calibration misses
meeting guide/studies.md Red cells go to reporting with owner. Otherwise hold.
78 paired smoke draws 12.161 CPU s project 9.01 CPU h plus merge
before integrated overhead. Retime after build. Google only.
## 6. Plots and assessment
No new class, method, engine, target, estimand, support key or KINDS entry.
Plots and assessment retain capabilities and input types, limits update via readers.
## 7. Docs
Update docs/technical-reference/{inference,point-treatment-tmle,
policy-ratio-interval,evidence}.md and §5 notes.
Document poles (§2) and wide limits. “A group with both outcomes among
a few responders receives no extra allowance from that cut and can still miss.”
Remove X426 from docs/roadmap.md if added by delivery.
## 8. Order
Use X428 §3 _qualifying_cuts(...,units=ids) returning idx,end,v,q,m and
_cluster_credit on normalized residual amounts. IDs are rw.groups, else
cluster, else rows. In Move pass fold,u,H,J (received indicator for natural),
two targeted surfaces, two ones, zero tilt and actual means. Use X424
_risk_moves via X428's Move adapter and _moved_means before link-specific
guards (ignore O positivity for identity). Assert surface identity to 1e-12.
Compare singleton parity, signed folds, zero mass, ties and guard at merge.
X413 part3 4faa773c inference/_readings.py:216-274 fold_average and
refresh_inputs, _cautions.py:140 _Reading.evaluate and inference/influence.py:3075
_annotate_interval must use pre-addition divisors for poor_overlap also after
rebuild. Verify against joined branches. Require build and design review.
Coordinate X399 tilt boundary, X385 b3db01331/91b14ccb7 restoration and
X396 b825d47a0 split transport (plan absent at pin, read at 173132a90).
X413 repair d78172a3 estimators/tmle.py:14353-14525 _point_findings
must supply each mean's raw targeting record even if unreported. Keep
inference/_readings.py:119-211 read_record and :251-308 remeasure/finish.
Factor _cautions.py:194-199 comparisons into one reusable count result:
followers<12 OR shift/pre-X426 SE>1, strict, ignore missing tests. Include
old allowances and final design corrections. Freeze before changing any SE.
Pass to overlap_cautions and independently to inference/_hidden.py
_mar_mode() returning "count". Its sole eligibility switch selects any fired
own or inherited parent count (absent counts false), all eligible for "all",
none for "off". "floor" is study-only count plus max with squared slope
for RR. Never branch on text, labels, display or other caution codes.
Retain raw counts through folds, refits, later ratios, repeats and restores.
No propagation from a widened parent to a silent contrast. Assert byte-equal
silent limits, SE and tests. Recompute from the frozen baseline on restamp.
## 9. Open questions
Keep count per decision pending owner review of §2a. Mixed cuts stay excluded.
Review amendment once, then build on shared helpers. No stress claim before Google.
