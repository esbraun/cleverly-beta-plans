# X428 Clustered attributable intervals
Rev 2, 2027-01-01

## 0. Sources read
Library f53face3e2e2b3bfe2810f4562e5e466f2764da6, paths below relative to src/cleverly. CLAUDE.md
Scientific changes, docs/architecture-invariants.md Theory and comparators, docs/roadmap.md
Eligibility and Definition of done, docs/development/method-benchmarking.md:680–702. Plans
3248ddc67, X428 scope, X426 scope, X385 plan (constant outcomes), X413 plan §§2–3,
guide/{early-challenge,science,studies,cautions,step-prompts}. X396 b825d47a0 on BASE, no separate
plan present. X424 rev 3 and clearance at plans main 7645563f, X428 review and clus.py at
6b189bbf. No external comparator relied on.

## 1. Scope
S1. Repair native binary point TMLE PAR and PAF with policy records, including multi-arm, complete
or MAR, strata, pooled cross-fitting, permitted fold evaluation, repeats, cluster, t and replicate
inference. Include estimators using the same two plug-in solves. Preserve every existing refusal,
eligibility test and withholding status. No new refusal, user option, label or guard that takes an
interval. Do not change estimators without these records, one-step estimators, tilted sensitivity
(X399), generic functions, other target families, bootstrap resampling or independent normal fits.
Explicitly document these limits. X424 ships independently first. Until then a supported interval
can miss badly. Publish the warning in §7 now.
User cost, 60 PAF fits each, 2000 rows, three Gaussian covariates and shared outcome effect
(amend.py). Clusters / reference rate / overlap: widened count vs BASE, median and p95 width
ratio, hits before→after. 500/10%/good 4 1.00 1.06 57→58, 200/10%/good 0 1.00 1.00 57→57,
50/10%/good 5 1.00 1.04 58→58, 500/2%/good 44 1.18 1.88 56→58, 200/5%/poor 50 1.26 2.13 58→59,
50/5%/poor 56 1.43 3.06 56→58. Count ratios >1+1e−9. Warn that some limits grow severalfold.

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

3. Movement. Use X424 rev 3 §2: pooled ranks, Neumaier sums, canonical ties, fold weights and
signed averaging. S_a=max q sum_cut M/W0 (zero default) follows by triangle inequality for a common
change <=q. PAR keeps S_a. PAF also tries T=q on zeros, 1−q on ones, both endpoints separately
on empty. For each fold u=w/sum_fold w, K=I(node.taken=a). Remove C_B=sum_cut uH F and
C_O=sum_cut uK D, insert A_B=T sum_cut uH and A_O=T sum_cut uK. F targeted reference over all,
D targeted natural on received arms including nonresponders. These substitute T in actual averages.
B'=clip(fsum(B,−C_B,A_B),0,1), O'=fsum(O,−C_O,A_O). Reject direction on any affected
O'<=8 ulp(max(O,C_O,A_O)), nonfinite change, mean or squared SE. Untouched fold unchanged.
d=|fsum_f(B/O−B'/O')/k| with k folds and one T. Each term equals
(b(B'−B)+c(O'−O)) O/O', showing amplification missed by slopes. Pooled targeting has k=1.

M1. Use z as below. Per arm maximize squared reach over S_a², every valid d², and, only for a
globally empty prefix, E=(d+z s')²−(z s)². Use its nonnegative maximum R_a². Holding the two
mean curves fixed, form I_cf=sum of reference curve rows in unit c, fold f divided by that
solve's row count n_f, likewise N_cf natural. Use the actual paired influence_curve arrays in
local solve order including weight normalization, before embedding or pooling. Missing unit in
a fold gives zero. s=norm2_c[sum_f(−I_cf/O_f+B_f N_cf/O_f²)/k], s' substitutes moved means.
Thus sum within unit across folds before squaring. This raw cluster SE proxy uses no df, node,
replicate deviations or hidden addition. Use replicate group IDs. Recompute per repeat before
existing split aggregation. Cache the Gram matrix of the 2k columns, clamp roundoff negative
quadratics to zero. Reject nonfinite E alone. No new reference, variance or curve for reporting.

At a boundary the unknown displacement and sampling error can point the same way. Solving
sqrt((zs)²+E)=d+zs' reserves their sum before credits. Increment over d² is
2dzs'+z²(s'²−s²) when positive, else zero. For s'>0 it grows iff d>z(s²−s'²)/(2s').
For s'=0 it never grows. Competing cuts, credit and node can absorb it. This is a sensitivity
calculation, not an interval guarantee. Never apply it to agreeing responders or PAR.

4. Set z=reference_quantile(alpha) normal even for t, as in _hidden.py:606. The variance whose
normal half-width equals R is (R/z)^2. Add per-arm deficits D=sum_a max(0,(R_a/z)^2−K_a), then
A=max(0,D−node.node_variance), absent node zero. Use sqrt(Vbase+A) with the original reference and
df. Thus a t half-width is at least the normal one on that scale. A does not change the curve or the
estimate. This is an inflation rule, not an assertion of independent arm errors. For fixed arms and
folds, suppose fold mass is order C, bounded slopes, uniform cut mass O_p(m+log C) including empty
cuts, and on agreeing cuts sum_cut w[H|F−v|+K|D−v|]=o_p(sqrt C) for common value v. Since
q<=−log(alpha/2)/m for m>0, q times mass is O_p(log C). Triangle inequality bounds each numerator
movement by this plus the displayed deviation. Projection cannot enlarge it. O' stays away from zero
with probability tending to one, so d and S are o_p(C^−1/2). With raw curve norms O_p(C^−1/2), smooth slopes give
|s'−s|=o_p(1/C), hence E=o_p(1/C) and R=o_p(C^−1/2). Thus 0<=A<=sum(R/z)^2=o_p(1/C). These are sufficient
conditions, not implied by MAR. They preserve first-order validity. Outside them no finite-sample
coverage promise follows.

## 2a. Early challenge
Fresh extrap, 5 pooled folds, 450 PAF: BASE 270, rev 1 406 (need 419), rev 2 and oracle 448.
Oracle substitutes truth B,O only in moved noise slopes. Empty 121→163 of 163, agreeing 284/285,
mixed 1/2 unchanged. Width grew vs rev 1 on 161. Draw 1 gross .293465→.415911, width 2.133→2.538.
On 60 each, rev 1 shared 46, unequal 45, twenty 59, additive Q 53, zero every 13th 52. Rev 2
and oracle 60 each. Review clus.py cuts/added match 24 paired fits. See probes/amend.py.
Comparison only, same extrap rows without IDs, X424 rev 3→empty sum. PAF 435→448/450, mean
width 7.144→7.294, median 8.053 both. Empty 150→163/163, median 2.286→2.698. Retain X424.
1. Before drafting, probes/base.py 60 on few gave 60/54 PAR/PAF hits without IDs, 16/15 with IDs.
All supported. With the eight-target request on 100 draws BASE 29/28 needs +61/+62 hits to reach 90.
Oracle 74/93 uses known opposite risk per row on agreeing cuts and actual conditional risks as
replacements, retaining empty worst-case slope, credit and guard. Truth alone is not a confidence
radius. Full q gives 100/97. With identical fours, row vs cluster slope 93/92 vs 100/94, full
100/99, oracle 90/96. No uniform claim.
2. Routes §§3–4. Draw 2 reload, refit, reversal agree within 1e−14. Zero every 13th weight
PAF −.230762 unchanged ×37. Five folds −.232714, three repeats −.237598, strata −.266055/−.186552.
Preserve missing fold evaluation refusal (tmle.py:7667), constant zero undefined, constant one
regression and pipeline JK1 refit refusals. Lambda misses like BASE.
3. Hardest inputs (witness.py). Five-fold extrap draw 3, 529 treated in 998 with no response among
them. Reset to zero gives O′ .098327 vs withdrawn .087935, signed change −1.16072. Reference draw
25, one response in 505, (B,O) (.290719,.210895) to (.046475,.062972), movement .640483 vs .549200.
Sparse draw 3 mixed, no cut, PAF [.28690,.74620] misses under every rule.
4. Stop on failed sum identity, ordinary interval loss, unresolved red or needed new theorem.
Owner dropped withholding after ordinary losses 50/50 and 1/50.

## 3. Code and X424 contract
X424 rev 3 §3 on BASE lines below. Keep untilted plug-in eligibility by sum identity including
CTMLE and DR. Preserve sensitivity/_tilt_targeting.py:817. Use results.py:1137 attributable
surfaces=(F,D) for PAF only. F=context.targeted.arms[context.reference] (influence.py:6687),
D=natural fluctuation.targeted.observed (tmle.py:10637–55, stratum :12931–37) or complete
context.scaled (targets/base.py:657). Require each weighted mean matches within 1e−12.
Use ratio=((len(F),B,O,F,D),) in _hidden.py:594 observed_variance, None for PAR.
At tmle.py:12460–86,13436–73 also pass grouped=(unit,I,N) aligned to population.rows,
I,N the two row curves divided by solve n for PAF, None for PAR. Include zero rows as in
the source curves. No second slicing. Concatenate tuples and arrays in fold_record order.
Dispatch grouped for repeated IDs, replicate, stamped_df or curve_t_reference including delayed
stamps. Keep unique IDs without design on X424. Bypass results.py:1149–55 only here.
_ratio_inputs(arm,natural,ratio,a) returns full J,K,F,D,PB,PO,t. J=H, K=received mask,
PB=PO=ones, t=0. Apply same M>0 mask to all row vectors, units, group (zero-based fold)
and u (normalized before masking). Share _qualifying_cuts(order,y,alpha,value,count_at_end=None)
with X426 at _hidden.py:222–58. Stable descending permutation on canonical ties
(fold,w,J,K,G,P,U,F,D,follower outcome missing last). Pass distinct finite follower counts
aligned to all sorted tie ends before qualification, via first occurrences and cumulative sum.
Return unchanged permutation, inclusive ends, endpoint (NaN empty), q. None uses rows.
Share _cluster_credit(amount,unit) summing squared fsum totals using same dense unit codes.
_ratio_reach(cuts,group,u,J,K,F,D,PB,PO,t,B,O,alpha) gains keyword noise=None, grouped
closure returning z times §2 norm for supplied fold means. Use _risk_moves(cuts,group,u,J,K,F,D,PB,PO,t)
and _moved_means(B,O,C_B,C_O,A_B,A_O) unchanged. Apply M1 only with noise and empty endpoint
before maximum. Return reach in target units. Keep both variance returns. O(n log n) fixed folds.
Add private grouped bool to _PolicyInterval :2400 and propagate
through mapped and pooled. Decide at caller before stamping. Keep X424 shape on independent normal fits. At inference/influence.py:3037–3051 take grouped
first, apply _apply_bound(:3100) only if supplies_inference. Never reset df, acceleration, reference
or skew for grouped. On replace recompute from raw variance and raw D. Neither alter variance nor
double-pay in _plugin_std_error :3665 or results.py:878. For strata retain the local bound on
embedding estimators/tmle.py:12729–12763. Never pool stratum cuts. For a mixture of independent strata sum
squared-weight net allowances :2430 and mark net to bypass node subtraction on that result. Extend
fold payload by ratio and grouped. Concatenate in fold_record order (_hidden.py:164,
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
audit.py *.bin and read.py *.bin in private scratch. Rev 1 PAR/PAF hits in few by focal group.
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

Fresh mixed law (300): BASE 89, both rules 279 PAF hits. None 184/184, equal 35/35, both
outcomes 60/81. All 21 misses survive. At .930 the study pass probability is only .4175.
The independent second reading changed the denominator before declaration.
Gate empty or agreeing focal groups only in cells 4 and 10. Report both outcomes and the whole.
Reference IDs none 14:3/3→14/14, equal 58:53/51→58/58, mixed 28:28/28. Median sparse PAR df 18 for
twenty, 38.78 JK1. With 20 identical-outcome clusters at ordinary response only 21/40 had usable
positive variance, 19/17→21/21. Do not generalize. Screen via width rescaling, no build claim.
Projected X413 silent ordinary hits (both versions) 93/94 IDs, 96/97 shared, 93/91 unequal of 100,
56/56 mixed, 55/56 shrinking of 60, 46/46 smooth of 50, 37/38 twenty, 38/37 JK1 of 40. Few and
reference all flagged except one unequal few mixed draw covering both. No silent denominator
elsewhere. Two fewG ordinary readings unknown. audit.py models §2.1 overlap using observed-arm
response for natural, limits, rows, events and clusters. It omits solver and setting checks. Require
actual per-fit X413 replay (§8). Missing caution metadata is unknown, never silent.
Mutation tests: drop E on extrap draw 1, require rev 1 width. Compare Gram with explicit
unit sums across unequal folds including cancellation, unchanged if relabelled. Test s'=0,
s'=s, unaffected folds and unchanged PAR. Require singleton X424 parity without design.

Build tests in tests/unit/test_cluster_attributable.py. Enumerate binary W,A,D,Y with nonconstant
weights, perturb Q,p,g separately, compare exact means, finite differences of cluster masses, signed
gradients and product remainder. Copy each row four times under one ID (q=.975 vs .602365 at alpha
.05), then change one outcome to disqualify, including a zero-weight contrary row that must do
nothing. Cluster loads (2,−1),(3) give 10 vs row 14. With D=.04,node=.01 require A=.03 after
repeated replace, zero below node. Use §2a witnesses plus shrink, unequal, all-one and empty,
nondefault r, G≠K, reversed ties, raw zero, no mass and boundaries at eight and nine ulps. Two fold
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
lack this addition (canonical_mar_attributable.py:471–478). probes/study.py with base.py and amend.py. Single
n=2000, W,A independent Bernoulli .25,.4, Y and response conditionally independent Bernoulli .05,.9
except W=A=1 .22,.65 ordinary or .22,.01 few. Reference uses Q0=(.05,.22), Q1=.10, response .007 at
control W=1, .9 elsewhere. (B,O)=(.05,.067) or (.0925,.0955). IDs in fours. Also few with 500 copied
fours, 500 fours redrawing Y alone, and JK1 deleting each of 40 groups of 50. Extrap IDs W,A fair,
Q0=(.01,.30), Q1=(.05,.01), response .9 except .002 at W=A=1, (.155,.0925). Expected responding
focal clusters about 118,2,2.1,.5,.5,1.95,1 respectively. Logistic C=1e6 with interactions for Q,p,
main effect g. In sample except five pooled folds extrap. Each thin cell gets separate seeds
disabling only _hidden._cluster_bound(D), the identity hook around gross D on grouped solves. Assert
patch reached and zero addition. Verify BASE parity. Cell 13 independent extrap also gates PAF
with only _hidden._empty_squared(d,zs,zsprime) returning zero instead of E (retain d²).
Require hook exercised and rev 1 parity. Truth PAR −.0625, PAF 1−.155/.0925. B2 stays in X424.
Cell 14 reports widths vs same fit without addition, coverage and cautions, no coverage gate.
Use amend.py ordinary 200_5_1, 200 clusters of ten, main effects, in sample. Independent Gaussian
cluster X,e and row W,V. Logits g=−.3+.9X−.3V, p=.9+.8W−.3A, Q=k+.6X+.4W+.5A+.6e.
48-point Gaussian quadrature integrates over e,W and V given X then X. k=−3.32273423135
sets B=.05, O=.06455823869. Report fraction widened, median and p95 by target.
4000 per cell, 15 cells. Both targets >=3724 hits (99% exact lower >=.92) in cells 0–3, 5 and 6,
<3724 in 7–9, 11 and 12 and PAF <3724 in 13. In cells 4 and 10 use fits with zero
focal responding clusters or at most one distinct focal outcome. On that realised denominator
require 99% exact lower >=.92 for each target in 4 and <.92 in 10. Report coverage and exact
intervals for all 4,000 and both outcomes on the evidence page. See rev 2 review and the
declaration for the post-screen choice (PAF 1,549/1,660 combined, 259/349 both in review). At .95 pass .999999932, at .90
control rejection .999999999996, M1 at .92 rejection .995097. Conditional joint >=.99506 at 2,974 selected per mixed cell under those assumptions only. Mixed screen challenges .95. No learner certification. All finite, complete.
Report lengths, tails, silent and response groups. Investigate every red, confirm misses on
>=3000 disjoint draws. No rescue or margin changes. Fix and redeclare. Red blocks release.
BASE 60 fits 8.273 CPU-s projects 2.30 CPU-h, reserve 4, retime after build. Google brief alongside.

## 6. Plots and assessment
No matrix change. Test plots, exports, refits and zero-shift against limits. Point readers unchanged.

## 7. Docs
Edit docs/technical-reference/{inference,policy-ratio-interval,evidence}.md and
method-evidence/missing-outcome-attributable-effects-tmle.md there. No X428 entry in
docs/roadmap.md. Before release print in the known-issues note: “Clustered PAR and PAF intervals can
be too narrow when few clusters respond in a group, even when marked supported. Check response
counts by treatment and covariate group before using the interval.” No runtime label work. After
release explain §2, wide limits, design assumptions and the remaining gap: “When responding clusters
show both outcomes, a small group can still cause a miss even though no cut triggers the extra
variance. Check poor_overlap even if few_events is absent. Neither caution guarantees detection.”

## 8. Order
Independent plan challenge now. Check merged helpers against rev 3. Build on merged X424.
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
