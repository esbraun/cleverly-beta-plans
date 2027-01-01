# X428 Clustered attributable intervals
Rev 1, 2027-01-01

## 0. Sources read
Library f53face3e2e2b3bfe2810f4562e5e466f2764da6, paths below relative to src/cleverly. CLAUDE.md
Scientific changes, docs/architecture-invariants.md Theory and comparators, docs/roadmap.md
Eligibility and Definition of done, docs/development/method-benchmarking.md:680–702. Plans
3248ddc67, X428 scope, X426 scope, X385 plan (constant outcomes), X413 plan §§2–3,
guide/{early-challenge,science,studies,cautions,step-prompts}. X396 b825d47a0 on BASE, no separate
plan present. X424 rev 2 only for ordering and guards. Clearance withdrawn. Use ac97cb6c X424
independent-plan-review-rev2-withdrawn.md:9–43 (B2, control) and
independent-plan-review/targeted.py:79–140 (separate solves, masks, sum check). Rev 3 pending. No
paper or external comparator relied on.

## 1. Scope
S1. Repair native binary point TMLE PAR and PAF with policy records, including multi-arm, complete
or MAR, strata, pooled cross-fitting, permitted fold evaluation, repeats, cluster, t and replicate
inference. Include estimators using the same two plug-in solves. Preserve every existing refusal,
eligibility test and withholding status. No new refusal, user option, label or guard that takes an
interval. Do not change estimators without these records, one-step estimators, tilted sensitivity
(X399), generic functions, other target families, bootstrap resampling or independent normal fits.
Explicitly document these limits. X424 ships independently first. Until then a supported interval
can miss badly. Publish the warning in §7 now.

## 2. Theory and exact rule
Independent sampled clusters, arbitrary dependence inside, no interference, consistency,
exchangeability for reference r given W, response D independent of Y given A,W, positivity, fixed
nonnegative weights. Target the weighted row population Ew X = E sum_cluster wX / E sum_cluster w,
allowing informative size. Write Q_a=E[Y|a,W,D=1], g_a=P(A=a|W), p_a=P(D=1|a,W) in that population.
Iterating expectations identifies B=Ew Q_r and O=Ew Q_A. Report O−B and 1−B/O for O>0
(targets/builtin.py:662–700). Complete O uses Y itself. Differentiate the normalized outer
expectation to get weighted centered predictions. The derivative of conditional Q is represented by
Y−Q on responders. To integrate it over W at r divide I(A=r)D by g_r p_r, and over A,W divide D by
p_A. Thus cluster curves sum w times Q_r−B+I(A=r)D(Y−Q_r)/(g_r p_r) or Q_A−O+D(Y−Q_A)/p_A, divided
by expected cluster weight. Complete O reduces to Y−O inside. Chain rule coefficients (b,c) are
(−1,1) or (−1/O,B/O²). Conditioning the fitted residual term gives h0(Q0−Q)/h for h=gp or p, hence
plug-in error plus mean fitted curve is Ew[(Q−Q0)(1−h0/h)]. For increments u,v from B,O the fraction
remainder is v(Ou−Bv)/(O²(O+v)). No estimated-index linear remainder. Require negligible score
errors, products and quadratic terms o_p(C^−1/2), consistent curves, empirical process control or
valid cluster splits, finite second moments, positive limiting mean weight, O bounded away from
zero, and the existing design CLT and variance consistency for C independent units. No new guarantee
for fixed few clusters or survey designs.

1. Count. Use replicate groups if present, else original cluster IDs, else distinct row IDs. Retain
original IDs across folds. Set w to the policy record weights, W0=sum w. For each arm a, H=I(a=r),
G=fitted treatment chance, P=natural.response, U=initial arm prediction, L=wbH/node.bounded_a,
V=wc/P_a, M=w|bH+cG|. Use calibrated node columns wherever BASE supplies them. Use M>0 on positive weights only. Sort descending separately by |L+V|,
M/(node.raw_a if G>0 else 1), −U and U. Positive divided by zero gives infinity. Keep every whole
adjacent tie end (relative 1e−9, finite distinct from infinity). Followers have node.taken=a and
finite outcome. Empty prefixes of responders qualify in every order. Otherwise require all zeros or
all ones, zeros only for −U and ones only for U. A mixed cluster disqualifies that prefix too. Count
m distinct IDs among followers in the prefix. Maintain a set per order. q=1 if m=0 else
hazard_bound(m,alpha) (inference/node_variance.py:107). For a fixed cut conditional on design and
response, probability of agreement at a specified endpoint is the product of within-cluster
probabilities. With common opposite risk x per responder, each factor is at most 1−x by containment
in any one responder's agreement event. Equality is possible for copies. Inverting (1−x)^m=alpha/2
gives q. Counting rows would assume independence within clusters. With heterogeneous risks the same
argument bounds the product by the product of one minus each cluster maximum. It does not bound a
size-weighted mean by the unweighted limit. With mixed responses use observed variation, with no
added reach from this cut. This is a sensitivity allowance, not exact inference after cut selection.

2. Credit. For all positive-weight observed followers of a, even outside the cut, form d_i=(L
residual_arm + V residual_natural)/W0 from the separate solves. Credit K_a=sum_c (sum_{i in c}
d_i)^2. Expanding gives the within-cluster cross products lost by row squares. Cancel signed
contributions before squaring. This is a raw second moment allowance per arm, not an identity for
the whole sandwich. Keep cross-arm covariance, centring and design corrections in BASE. Do not
multiply K by df corrections or subtract it per prefix.

3. Movement. S_a=max q sum_cut M/W0 over all qualifying prefixes, default zero. This bounds the
slope calculation for a common opposite change of at most q by triangle inequality. PAR takes R_a=S_a. For PAF take
max(S_a, largest absolute signed replacement). For each cut take T=q for zeros, 1−q for ones, both 0
and 1 separately if empty. In each fold normalize u=w/sum_fold w over all rows. With
J=I(node.taken=a) compute on the cut Cb=sum uH B*, Ab=T sum uH, Co=sum uJ O*, Ao=T sum uJ. B* is the
targeted reference prediction, O* the targeted natural prediction on the received arm, including
nonresponders. Never use G or U for these sums. B'=clip(fsum(B,−Cb,Ab),0,1), O'=fsum(O,−Co,Ao).
Leave O' uncapped. These identities substitute T in the actual averages. The change B/O−B'/O' equals
(b(B'−B)+c(O'−O)) O/O', explaining amplification missed by slopes. For untouched folds use zero.
Reject the entire candidate if any affected O'<=8 ulp(max(O,Co,Ao)), or a change, its average or
squared SE is nonfinite. Keep every other direction and S. Pool ranks and m, use one T across folds,
average signed changes equally then take absolute value. A pooled solve is one fold. Use fold_record
weights for ranks, slope and credit and fold-specific b,c. Use compensated prefix sums and
deterministic secondary order on equal keys by fold,w,H,G,P,U,B*,O*,J,outcome (missing last). Never
split a tie.

4. Set z=reference_quantile(alpha) normal even for t, as in _hidden.py:606. The variance whose
normal half-width equals R is (R/z)^2. Add per-arm deficits D=sum_a max(0,(R_a/z)^2−K_a), then
A=max(0,D−node.node_variance), absent node zero. Use sqrt(Vbase+A) with the original reference and
df. Thus a t half-width is at least the normal one on that scale. A does not change the curve or the
estimate. This is an inflation rule, not an assertion of independent arm errors. For fixed arms and
folds, suppose fold mass is order C, bounded slopes, uniform cut mass O_p(m+log C) including empty
cuts, and on agreeing cuts sum_cut w[H|B*−v|+J|O*−v|]=o_p(sqrt C) for common value v. Since
q<=−log(alpha/2)/m for m>0, q times mass is O_p(log C). Triangle inequality bounds each numerator
movement by this plus the displayed deviation. Projection cannot enlarge it. O' stays away from zero
with probability tending to one, so R=o_p(C^−1/2), 0<=A<=sum(R/z)^2=o_p(1/C). These are sufficient
conditions, not implied by MAR. They preserve first-order validity. Outside them no finite-sample
coverage promise follows.

## 2a. Early challenge
1. Before drafting, probes/base.py 60 on few gave 60/54 PAR/PAF hits without IDs, 16/15 with IDs.
All supported. With the eight-target request on 100 draws BASE 29/28 needs +61/+62 hits to reach 90.
Oracle 74/93 uses known opposite risk per row on agreeing cuts and actual conditional risks as
replacements, retaining empty worst-case slope, credit and guard. Truth alone is not a confidence
radius. Full q gives 100/97. With identical fours, row vs cluster slope 93/92 vs 100/94, full
100/99, oracle 90/96. No uniform claim.
2. Routes and tests in §§3–4. Probes attack.py on few draw 2 has PAF −.239320, limits
[−.404797,−.073842]. Refit and reload identical, reverse within 1e−14. Zero every 13th weight gives
−.230762, unchanged at ×37. Five pooled folds −.232714, three repeats −.237598. Two strata
−.266055/−.186552, both corrected intervals cover .253731. Lambda ratio misses like BASE. Separate
fold evaluation with missing outcomes refused (estimators/tmle.py:7667), constant zero PAF
undefined, constant one regression refused, pipeline JK1 refit refused. Keep these.
3. Hardest inputs (witness.py). Five-fold extrap draw 3, 529 treated in 998 with no response among
them. Reset to zero gives O′ .098327 vs withdrawn .087935, signed change −1.16072. Reference draw
25, one response in 505, (B,O) (.290719,.210895) to (.046475,.062972), movement .640483 vs .549200.
Sparse draw 3 mixed, no cut, PAF [.28690,.74620] misses under every rule.
4. Stop without shipping on failure of the sum identity, any ordinary interval loss, unreconciled
coverage failure or a needed new theorem. No alternative withholding rule. Owner removed both after
ordinary continuous noise lost 50/50 with m<10 and 1/50 also requiring slope reach above one SE. On
draw 20 PAR .006612 reach exceeds .005439 SE but implied .00001138 variance is below .00001965
credit. Both guards would remove 71/100 sparse fits.

## 3. Code and X424 contract
Call grouped when data.cluster or data.replicates exists or stamped_df is set
or curve_t_reference is true. Singleton IDs give singleton counts. If all
IDs are unique and no t or replicate design applies, keep the X424 path.
Only consume the payload for untilted native plug-in targets. Preserve
sensitivity/_tilt_targeting.py:817 independently. Exclude one-step forms.
Check CTMLE and DR routes by the same mean identity, not by learner class.
Paths as §0. In inference/_hidden.py:222–258 use one shared function with X426
_qualifying_cuts(order,y,alpha,value,*,units=None,prediction_atol=0.) return (idx,end,v,q,m). Inputs
already restricted to eligible positive mass, y NaN for nonfollowers. idx sorts descending, end
inclusive sorted positions, v common outcome or NaN, m integer counts, q as §2. None units means row
count. Use stable sorted indices on canonical input order. Adapt X424 unpacking or wrap its return
once. Do not duplicate ranks. Add _cluster_credit(amount,units) returning sum of squared grouped
fsum totals for normalized amounts. Use identical unit keys across both helpers. Dense codes via
factorization once per solve. O(n log n) sort, O(n) scan per arm/order at fixed fold count.

Use private frozen Move(group,u,H,J,mb,mo,pb,po,t,B,O) with all first eight arrays aligned to
eligible rows before sorting. group is zero-based fold index, u is already normalized within the
full fold, mb,mo are fitted contributions before weights, pb,po response probabilities under
reference and received arm, t scalar arm tilt (always zero here), B,O vectors in fold order.
_risk_moves(cuts,move) yields (end,T,Cb,Co,Ab,Ao) with four fold vectors.
_moved_means(B,O,Cb,Co,Ab,Ao) returns (Bprime,Oprime,valid) elementwise.
_ratio_reach(cuts,move,alpha) returns largest valid absolute averaged change or zero. Share X424
implementation via a private adapter if names differ. Compare against rev 3 before build: surface
capture and scale, J vs G, mask and zero handling, cuts return arity, ties, q, folds and weights,
signed averaging, empty directions, clipping, ulp guard, overflow, tilt dispatch, node and credit
order, payload propagation, complete data and one-step exclusions. Require paired singleton parity
and B2 mutation tests before integrating.

In inference/influence.py:6622–6649 carry natural prediction beside the residual through ArmMean as
a trailing optional field, auditing positional unpacking. At estimators/tmle.py:10637–10655 store
fluctuation.targeted.observed there. Stratum own slice :12931–12937. Complete O uses context.scaled
(targets/base.py:657–660). B uses context.targeted.arms[context.reference]
(inference/influence.py:6687–6690). At :12460–12486 of estimators/tmle.py pass aligned IDs indexed
by population.rows, and both surfaces through _with_arm_components :13436–13473. Use the local
targeted context, never slice twice. Assert weighted sums match B,O within 1e−12 absolute on binary
inputs. Missing surfaces on this route are an internal error, never a fallback. Use immutable
per-solve arrays, never the probe's global capture.

Add keyword payload=(units,mb,mo,B,O) to inference/results.py:1137 attributable and
inference/_hidden.py:594 observed_variance, default None. For this payload on grouped or t or
replicate routes bypass :1149–1155, not :1185 policy_contrast. Pass actual B,O, use D in both
returns, exact tilt field zero. Add private grouped bool to _PolicyInterval :2400 and propagate
through mapped and pooled. When a design will be stamped later decide at the caller using
data.replicates, data.cluster and the final reference. For a delayed t-only stamp on independent
rows use X424's identical row D, enable grouped at stamping, preserve the df. A bare normal
independent fit keeps X424, including its interval shape. At inference/influence.py:3037–3051 take grouped
first, apply _apply_bound(:3100) only if supplies_inference. Never reset df, acceleration, reference
or skew for grouped. On replace recompute from raw variance and raw D. Neither alter variance nor
double-pay in _plugin_std_error :3665 or results.py:878. For strata retain the local bound on
embedding estimators/tmle.py:12729–12763. Never pool stratum cuts. For a mixture of independent strata sum
squared-weight net allowances :2430 and mark net to bypass node subtraction on that result. Extend
fold payload by units,mb,mo,B,O,grouped. Concatenate in fold_record order (_hidden.py:164,
influence.py:2414, estimators/tmle.py:13998). Use original global IDs. Pooled cross-fitting is one
final solve. Preserve grouped D through restamp_cluster_reference :1347 and replicate.py:829,
942,1106. Never infer PSUs from count or columns. Use rw.groups. Refits use their own records. The
final replicate SE uses the full-sample D once. Use existing _split_variance and median_estimates
:2998,6454–6519 on each split's V+A, no new median addition. Transform via mapped slope squared
(results.py:1807). Preserve covariance diagonal addition, inherited caveats, band and bootstrap
restrictions :2845,3177. Do not infer native PAF from a lambda. Preserve flags and X385 eligibility
and X396 policy behavior. X426 owns ey_obs, ey1, ate, rr and or (29,75,77,84,84 hits per 100 few
IDs), ey0 (59/100 reference), both directions of derived ey0/ey_obs, shared-policy means and ratios.
Reuse _qualifying_cuts and _cluster_credit. The parallel exit at results.py:1185 and individual mean
paths need their own masks and scales. Do not send every target through attributable. AdaptiveIPTW
already exits before records (estimators/iptw.py:2130). Its one-step plug-in is not a sum identity.
No extension by analogy.

## 4. Tests and screens
BASE probes/sample.py 100 ids shared unequal, 60 mixed shrink, 50 smooth, 40 twenty jk fewG, then
audit.py *.bin and read.py *.bin in private scratch. PAR/PAF hits in few by realized focal group.
Each entry is n:BASE→full. Mixed means both outcomes anywhere, including within one cluster.

| design | none | equal | mixed |
|---|---|---|---|
| IDs |10:0/0→10/10|61:0/2→61/61|29:29/26 unchanged|
| shared |64:29/32→64/64|31:3/12→31/31|5:5/4 unchanged|
| unequal 1,7 |64:30/37→64/64|31:6/14→31/31|5:5/5 unchanged|
| shared A,W,D only |42:0/5→42/42|4:0/0→4/4|14:12/12 unchanged|
| shrinking C=.1 |5:0/0→5/5|39:0/1→39/39|16:16/14 unchanged|
| 20 IDs |4:0/0→4/4|23:0/2→23/23|13:13/12 unchanged|
| JK1 40 groups |4:0/0→4/4|23:1/1→23/23|13:13/12 unchanged|

Reference IDs none 14:3/3→14/14, equal 58:53/51→58/58, mixed 28:28/28. Median sparse PAR df 18 for
twenty, 38.78 JK1. With 20 identical-outcome clusters at ordinary response only 21/40 had usable
positive variance, 19/17→21/21. Do not generalize. Screen via width rescaling, no build claim.
Projected X413 silent ordinary hits (both versions) 93/94 IDs, 96/97 shared, 93/91 unequal of 100,
56/56 mixed, 55/56 shrinking of 60, 46/46 smooth of 50, 37/38 twenty, 38/37 JK1 of 40. Few and
reference all flagged except one unequal few mixed draw covering both. No silent denominator
elsewhere. Two fewG ordinary readings unknown. audit.py models §2.1 overlap using observed-arm
response for natural, limits, rows, events and clusters. It omits solver and setting checks. Require
actual per-fit X413 replay (§8). Missing caution metadata is unknown, never silent.
On 40 additional extrap smoke indices 4–43 in control cell 12, BASE 26/27,
prototype 40/38, including 12/10 of 12 with no responders. Exploratory only.

Build tests in tests/unit/test_cluster_attributable.py. Enumerate binary W,A,D,Y with nonconstant
weights, perturb Q,p,g separately, compare exact means, finite differences of cluster masses, signed
gradients and product remainder. Copy each row four times under one ID (q=.975 vs .602365 at alpha
.05), then change one outcome to disqualify, including a zero-weight contrary row that must do
nothing. Cluster loads (2,−1),(3) give 10 vs row 14. With D=.04,node=.01 require A=.03 after
repeated replace, zero below node. Use §2a witnesses plus shrink, unequal, all-one and empty,
nondefault r, G≠J, reversed ties, raw zero, no mass and boundaries at eight and nine ulps. Two fold
changes .4,−.2 give .1, not .3. Invalid fold discards direction. Check stratum normalization, folds,
refit, reload, mapped slopes, median, null inversion, covariance diagonal, t-only stamp, JK1
linearized and approved refit, unchanged bootstrap eligibility, separation and unconverged statuses.

## 5. Studies
count.py on manifest-backed canonical summary.csv finds 32 named readings in 8 studies. One explicit
clustered scenario, tmle_mar_attributable, 800 draws, PAR .95375 PAF .955. No rerun under
method-benchmarking.md:680. Record before. Not a targeted red or threatened pass. In
canonical_mar_attributable.py:22–27,448–461 W shared in 100 independent groups of 20, table
nuisances. If both Y values occur per W,arm among responders, no whole-tie cut qualifies. Union
bound sum over W,a,y of (1−pw+pw(1−ga pa P(y|a,W))^20)^100 from tests/discrete_law_mar.py:56–68 is
below .00000728 per draw, under .00582 for 800. Verify tie premise on build. Missing
replicates.parquet and absent cut records prevent actual movement counts. Check nonstandard
summaries, bands and aliases before release. Rerun only if a verdict is invalidated or targeted.
Tilt and continuous routes unchanged.

Register x428 coverage only, no SE calibration or external comparator. R tmle 2.1.1 composed means
lack this addition (canonical_mar_attributable.py:471–478). probes/study.py with base.py. Single
n=2000, W,A independent Bernoulli .25,.4, Y and response conditionally independent Bernoulli .05,.9
except W=A=1 .22,.65 ordinary or .22,.01 few. Reference uses Q0=(.05,.22), Q1=.10, response .007 at
control W=1, .9 elsewhere. (B,O)=(.05,.067) or (.0925,.0955). IDs in fours. Also few with 500 copied
fours, 500 fours redrawing Y alone, and JK1 deleting each of 40 groups of 50. Extrap IDs W,A fair,
Q0=(.01,.30), Q1=(.05,.01), response .9 except .002 at W=A=1, (.155,.0925). Expected responding
focal clusters about 118,2,2.1,.5,.5,1.95,1 respectively. Logistic C=1e6 with interactions for Q,p,
main effect g. In sample except five pooled folds extrap. Each thin cell gets separate seeds
disabling only _hidden._cluster_bound(D), the identity hook around gross D on grouped solves. Assert
patch reached and zero addition. Verify BASE parity. B2 isolated by §4 and X424’s requested rev 3
control. No learner certification. 4000 per cell, 13 cells. Each target must have >=3724 hits (99%
exact lower >=.92) in production and fewer in each control. At .95 pass .999999932, at .90 control
power .999999999996. Union bound all 26 >=.999999044. Conditional design assumptions, no promise
about actual rates. Require all finite, complete. Report lengths, tails, caution-free and response
groups. Investigate every red, including mixed and empty, confirm misses on >=3000 disjoint draws.
No rescue sampling or margin changes. Fix defects and redeclare. Unresolved red blocks release. BASE
smoke 52 fits 6.809 CPU-s projects 1.89 CPU-h plus overhead, reserve 3, retime after build. Google
brief alongside.

## 6. Plots and assessment
No class, method, engine, target, option, support key, kind, exemption or matrix entry added.
Exercise interval plots, summaries, exports, validation refits and zero-shift baseline against the
reported limits. Preserve existing exclusions. Point-only diagnostic and refutation readers see
identical estimates and curves.

## 7. Docs
Edit docs/technical-reference/{inference,policy-ratio-interval,evidence}.md and
method-evidence/missing-outcome-attributable-effects-tmle.md there. No X428 entry in
docs/roadmap.md. Before release print in the known-issues note: “Clustered PAR and PAF intervals can
be too narrow when few clusters respond in a group, even when marked supported. Check response
counts by treatment and covariate group before using the interval.” No runtime label work. After
release explain §2, wide limits, design assumptions and the remaining gap: “When responding clusters
show both outcomes, a small group can still cause a miss even though no cut triggers the extra
variance.” Link nuisance validation.

## 8. Order
Independent plan challenge now. Reconcile rev 3 and challenge any rule change. Build on merged X424.
Rebase X385 eligibility and X396 policy changes. Meet X413 at its plan:103–106,175. Keep
poor_overlap, few_events, few_rows, few_clusters, limits_bind and not_solved on their own counts.
Never add a caution from A alone. Verify both means and contrast inheritance per draw, including
zero responders. Compare all projected and actual silent sets. Escalate missed existing counts to
X413. Report silent thin coverage below .90 as urgent, empty sets inconclusive. Independent code and
declaration reviews before Google, then red-cell review, docs, CI and merge. Allow 2–4 working days
after X424 with prompt reviews, longer on red or conflicts.

## 9. Open questions
Ship either interim guard? No, owner declined. Wait for X413? No for arithmetic, require a replay on
the integrated build before claiming silent coverage. Extend to mixed cuts? No evidence for a rule
yet. Keep the stated limitation.
