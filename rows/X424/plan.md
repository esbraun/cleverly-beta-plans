# X424 Use both targeted surfaces in the attributable fraction
Rev 3, 2027-01-01

## 0. Sources read
Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Paths omit src/cleverly/.
CLAUDE.md:24,39 and docs/architecture-invariants.md:33,1099 give compatibility,
independent evidence and weights. docs/technical-reference/inference.md:190
gives current cuts and credit. Plans ac97cb6c7702df19196ac0386babf276c96b0c90,
scope, reviews through withdrawn B2, targeted.py, X399 rev 3 reading and
fix.py give the fault and prototype. Apply early-challenge, science, studies,
cautions and step-prompts §1. No new theorem or external citation needed.

## 1. Scope
S1. Change only independent-row binary PAF interval variance at zero tilt.
Keep points, curves, PAR, nonzero tilts, eligibility, warnings, labels and
all refusals and text. No option. SE, limits, tests and variance readers
can change. X424 ships first. X399, X426 and X428 are separate.
Extrap 6, truth -.675676. BASE .271734 [-.576260,1.090122], supported,
influence_curve, PositivityWarning and OutcomeTailWarning. New limits
[-.797267,1.303413] with unchanged point and label.

## 2. Rule and derivation
For fixed reference r let Q_a=E[Y|W,A=a,D=1], D response, p_a=P(D=1|W,A=a)
and g_a=P(A=a|W). Assume consistency, reference exchangeability, MAR, positivity,
fixed weights defining the expectation and independent units. B=E Q_r, O=E Q_A>0,
F=1-B/O. Differentiating the outer laws gives Q_r-B and Q_A-O. Differentiating
the conditional risks gives I(A=r)D(Y-Q_r)/(g_r p_r) and D(Y-Q_A)/p_A by
conditional centering. Multiply each sum by weight over mean weight. Combine
with b=-1/O,c=B/O² (targets/builtin.py:681-700). Keep separate fitted solves.
Plug-in minus truth plus true expectation of each fitted curve equals
E[(Q-Q0)(1-h0/h)] for h=gp at r or h=p at A, by conditioning. For fitted B,O
and truth increments u,v the ratio expansion beyond bu+cv is
v(Ou-Bv)/(O²(O+v)). Thus products plus quadratic error, no estimated-index
linear remainder. Require negligible score error, those errors o_p(n^-1/2),
consistent curves with empirical process control or valid cross-fitting, finite
variance and denominators bounded away from zero. No extra robustness claim.

In each reported component f normalize u=w/sum_f w. Let F_i be the targeted
reference prediction and D_i hereafter the natural solve prediction at A_i
(or Y_i for complete outcomes). For regression means B=sum u F and O=sum u D
by construction. For arm a take J=1[a=r], K_i=1[A_i=a]. For any partition
of rows into cuts, summing u J F and u K D over cuts and arms recovers B
and O since both indicators sum to one across arms. Include unselected rows
in the complement. Actual overlapping prefixes are alternatives, never
summed. Rev 2 instead removed initial U with fitted G in O. That leaves
targeting error inside the supposed complement even at a known replacement.

For each qualifying cut and direction replace its risk by T=q for zeros,
1-q for ones, both 0 and 1 separately for empty. Remove C_B=sum_cut u J F,
C_O=sum_cut u K D. Insert A_B=T sum_cut u J, A_O=T sum_cut u K.
B'=clip(fsum(B,-C_B,A_B),0,1), O'=fsum(O,-C_O,A_O) uncapped. Use actual
reported B,O. For regression averages this leaves only nonnegative terms
in O', zero iff both remaining and inserted mass-weighted risks vanish.
Before projection d=B/O-B'/O'=[b(A_B-C_B)+c(A_O-C_O)]O/O'.
No initial regression or fitted g in either subtraction. See §3 for HT forms.

U remains the initial arm prediction, G the fitted treatment chance and P
the recorded response chance. Keep original pooled weights below.
Keep inference/_hidden.py:526-558. Restrict to w|bJ+cG|>0. Order descending
by |L+V|, raw, -U and U separately, L=wbJ/node.bounded[:,a], V=wc/P,
raw=w|bJ+cG|/(node.raw[:,a] if G>0 else 1). Count finite outcomes among
node.taken==a only. Keep whole adjacent ties (relative 1e-9, infinity
distinct from finite) as :234-251. First two orders allow all zeros or
all ones, third zeros only, fourth ones only. Empty qualifies everywhere.
Mixed and nonendpoint responses get no ratio reach. For m responders
q=hazard_bound(m,alpha), solving (1-q)^m=alpha/2 at common opposite risk
(node_variance.py:107), q=1 for no responders.

Binary64 Neumaier prefix sums. Break exact ties by fold,w,J,K,G,P,U,F,D,
follower outcome (missing last). Normalize replacement weights in each fold.
Normalize by fsum of weights. For an untouched fold use d=0. If an affected
O'<=8*ulp(max(O,C_O,A_O)), including 0/0, reject that candidate before
division. This treats cancellation within eight representable steps as zero,
without a fixed risk floor. Also reject nonfinite changes, nonfinite mean
or overflow of the squared SE contribution. Retain all other candidates
and the slope. No new withholding. For B'>0 the ratio diverges at zero.
A finite displayed interval makes no guarantee at that boundary.

For fold evaluation use pooled orders, one m and T and the same direction
across all folds. Reject the whole direction on one invalid fold. Otherwise
take |fsum(d_f)/k| with k folds, a single fit counting as one fold.
Take the maximum R across orders, prefixes and directions per arm, default 0.
At :571-573 use max(small/sum(w),R) in both returns when context present.
For this arm add max(0,(max(small/sum(w),R)/z)^2-credit),
z=reference_quantile(alpha), credit=sum[(L residual_arm+V residual_natural)²]
over all observed followers divided by sum(w)², including those outside the cut.
Preserve calibrated coefficients. Cancel before squaring. Subtract once.

For fixed arms and folds with total weights of order n, suppose O bounded
below, B in [0,1], uniformly cut weight O_p(m+log n), and on nonempty
cuts of common outcome v, sum w(J|F-v|+K|D-v|)=o_p(sqrt(n)).
Each removed-to-inserted difference before normalization is bounded by
this sum plus q times cut weight. Since q<=-log(alpha/2)/m for m>0 the
second term is O_p(log n), also for empty by weight alone. Thus changes
are o_p(n^-1/2), clipping is nonexpansive, O' stays positive with probability
tending to one and R²=o_p(1/n). The increase after credit is nonnegative
and at most R²/z² per arm. Sufficient only. No simultaneous confidence
claim over selected cuts or uniform protection near zero.

## 2a. Early challenge
1. probes/paths.py with oracle.py. Keep slope and credit. Substitute true
opposite risk .78 for q only on verified all-one W=1 ratio cuts. Few draw
5 (one success, 523 rows) needs lower .349373 to reach .253731. Oracle
.140592, candidate -.254623. Reference draw 8 (two successes, 532 rows)
needs upper -.065897 to reach .031414. Oracle .157487, candidate .247371.
2. paths.py asserts reconstruction to 1e-10 on regression routes. Complete
fold report SE .073433. Few 5 stacked SE .132934 to .386941, three repeats
.132694 to .388053, stratum fit marginal .148220 to .415604. Reversal
unchanged, zeros every 13th .432032 even at 37x weights. Reload agrees.
Map slope 2 takes .178072 variance bound to .712290. Cluster groups of
four bypass, SE .040548. Replicate, stamped df and curve-t bypass :1133.
Complete CTMLE/DRTMLE and missing per-arm OAT reached the call. Missing
selector, DR and fold reports retain refusals (tmle.py:7634-7674), including
X50/X51/X53. Preserve constant cells, undefined O and unsolved statuses
(tmle.py:12445, targets/builtin.py:685). Keep plugin-only status where set.
AdaptiveIPTW one_step fitted-minus-point gaps +.00009550/-.00001703,
targeted +.00009550/-.00001595. Neither form is a regression average.
3. Hardest inputs:
- B2 targeted.py extrap:0 500 cf via serial one. 298/420/481 hits on
  BASE/rev 2/rev 3. Empty 14/136/196 of 213, median lengths 1.141/2.310/
  2.299. Maximum gap 1.67e-16, no pole. Stacked cross-fit, not fold evaluation.
- Additive outcome fit, opposite risk pattern across arms. Mixed 3/9
  including 0/6 with one of each. No unanimous cut protects that pair.
- Unequal weights including zeros, empty 39/46 despite 192/200 overall.
  With ten folds even a gain over rev 2 is not assured (197 versus 198).
4. Stop unchanged on lost limits, changed point, failed reconstruction,
oracle or gates, unresolved defect or another blocker. Escalate to owner.
No new withholding. Revisit interim withholding if still open after Jan 3.

### Stress screens
Run probes/stress.py with law:N arguments in scratch on BASE and with
d78172a38 src first, then without arguments. Add probes and both reviews
to PYTHONPATH. Prototype uses extended prefix precision, existing guard,
one solve for paired limits. Require matching points, hits and widths
across trees. Entries are hits/median length then rev 3 hits/count by
focal group none, unanimous, mixed, number with few_events and hits/count
without any caution. Zero denominators give no evidence.
Use N=200 for fold10, fold7, shrink, additive, weights, strata, rare,
response, three, complete and mixed. Use 500 for extrap5, 300 each
regular, rareRef and partial, 150 each ordinary, few, ref_p2 and extrap.
Quiet readings were complete 194/200, regular 284/299, partial 2/2
and ordinary 143/150. All other quiet subsets empty. On response with
P=.0005, hits 175/190/191, median lengths 1.498/1.505/1.505. On few
140/147/147, reference 144/150/150, extrap 90/141/141.
rareRef excludes 20 of 300 constant-arm fits with no finite plugin limits.
See stress.py for exact designs. New laws use independent review keys.
The last four replay pole.py laws. Counts are screens, not validation.

## 3. Code
At inference/influence.py:6523 add trailing ArmMean.surface (array, default
None). Populate with prediction in natural_course_mean :6567-71. Use
ctx.observed_mean.surface for D when missing, else ctx.scaled, the row's
own Y (targets/base.py:630-660). Use ctx.targeted.arms[ctx.reference]
for F (base.py:745, influence.py:6610). Keep separate natural solve in
estimators/tmle.py:10643. Store these local vectors before stratum embedding
(:12733), natural surface sliced at :12931. Honor even a fully observed
stratum's empirical branch. In stacked cross-fitting use the stacked solve.
Eligible CTMLE and DRTMLE inherit this path (ctmle.py:2201, drtmle.py:627).
Aligned scores and DR corrections leave these points alone (:6600).
Keep initial predictions for ordering only (tmle.py:13287-97,13354-85).

AdaptiveIPTW (estimators/iptw.py:755-68,793-824,2058-2119) averages x=IY/g
in targeted form, x-d in one_step, d=Q(I-g)/g. Thus x-d=Q+I(Y-Q)/g.
Use the plug-in Q in both, keeping the correction fixed. Specifically use
updated[:,ref] and natural_key.regression[index], regression_initial for
both in one_step, own Y when no natural key (:732). Do not assert the
sum identity for HT points. Their remainders can be negative. Keep the
guard, estimated-mechanism withholding and plugin diagnostics as today.

Add keyword surfaces=None to inference/results.py:1121 attributable.
Pass (F,D) from tmle.py:13466 and iptw.py:2117 for fraction only. Build
ratio=((len(F),B,O,F,D),) using actual means. Require this payload for
eligible native untilted fractions, update synthetic callers. Preserve
:1133 exits and leave sensitivity/_tilt_targeting.py:817 without context.
For fold evaluation append that component to each _PolicyInterval.fold
tuple (None for PAR) at influence.py:2401. In pooled :2410-19 concatenate
in fold_record order (_hidden.py:164), same order as gradients, requiring
all or none. Report is an average of fractions (tmle.py:13948-98).
Preserve mixture squared weights, split variance and median :6386, node
subtraction once :3050 and skew limits :3440. Recompute per repeat.
Mapped estimates (results.py:1764) inherit slope² times bound via
influence.py:2434, no surface refit. PAF is a mean-group target
(targets/builtin.py:1243), not the mapped policy comparison at
tmle.py:13311. Generic derived ratios keep _hidden.py:485-87 unchanged.

In inference/_hidden.py:519 add keyword ratio=None to observed_variance.
Only with context use _ratio_inputs(arm,natural,ratio,a) returning full
vectors J,K,F,D,PB,PO and scalar t. J=arm.chances[0][:,a], K=node.taken==a,
F,D concatenated, PB=PO=ones, t=0. Keep both variance returns.
Factor _qualifying_cuts(order,y,alpha,value) out of :222-251, same masks,
return permutation, end indices, endpoint (NaN empty), q. Share with _reach.
After masking, _risk_moves(cuts,group,u,J,K,F,D,PB,PO,t) yields end,
direction,C_B,C_O,A_B,A_O arrays by fold. One pass storing mass, mass
times response and mass times fitted value per side per fold. For t=0
use §2 directly. Otherwise F,D already hold tilted values. Insert on each
side T times response mass plus expit(logit(T)+t) times missing mass,
exact endpoints. X399 later supplies its two solves' own response chances
and fitted tilted values, separately (sensitivity/_tilt_targeting.py:780).
_moved_means(B,O,C_B,C_O,A_B,A_O) returns projected B', raw O' and
validity mask. _ratio_reach(cuts,group,u,J,K,F,D,PB,PO,t,B,O,alpha)
returns §2 maximum for this order. X426 may take moves before projection
for its own link and policy masses. Allow caller-supplied counts in
_qualifying_cuts via optional count_at_end array for X428, which owns
cluster counting and credit. No cluster behavior or new ratio route now.
Keep X426 separate for static rr and or, policy and mediation ratios and
longitudinal or survival contrasts. E-values read the existing limits
(sensitivity/evalue.py:1196-1239). No native PAF path there.

## 4. Tests
Extend tests/unit/test_policy_ratio_interval.py:114,1023,1054,1121.
Replace universal proportionality to RR by direct whole-tie enumeration.
Reproduce §2a. Shrink draw 150 width .668323 to 1.434621 from rev 2.
extrap5 draw 12 width 2.027943 to 2.229943, miss to hit. Assert both weighted sums
before masking in every single solve, stratum, repeat, fold and DR/CTMLE
regression path. Test HT decompositions instead on both AdaptiveIPTW forms.
Force failures with initial F or D, G replacing K, fitted D for complete Y,
wrong reference, reversed direction, lost empty end, wrong normalization,
split ties, doubled credit, square before cancellation or absolute before
fold average. Test zero weights, weights times 37, alpha .1/.05, mixed,
zero raw chance, 0/0 and positive over zero, 8 and 9 ulps, clipping,
overflow, retaining another valid direction and opposite folds. Check
tilts ±2 against direct odds with distinct response solves. Check skew ends,
tests, covariance, refits, serialization, mapped bound, even/odd medians,
bypasses and unaffected contrasts. Exact branches, atol 1e-10, rtol 1e-9.

## 5. Studies
probes/count.py counts candidate reads in committed CSVs, including shared
draws. 13 directories, 154600 reads. All stand under docs/development/
method-benchmarking.md:680-712. Record each in tests/canonical/recorded-before.md
and its evidence notes. No historical scorer edits or reruns for labels.
- policy_ratio_interval 20000 direct. Larger single-fit limits favor coverage
  and tail gates. No PAF width ceiling. Legacy controls separate (tests/studies/
  policy_ratio_interval.py:642-670,803-850). Check medians separately on
  integration. No evidence a verdict changes.
- tmle3 1600, tmle3_cvtmle 1600, five_fold_cvtmle 4000, repeated_crossfit 800,
  tmle_mar_attributable 13200, adaptive_iptw 1200 and adaptive_iptw_pairing 3000,
  drtmle_oat_per_arm 800, drtmle_oat_per_arm_strata_missing 4800,
  ctmle_oat_per_arm_parametric_extensions 59600. Bias unchanged. No evidence
  of margin-sized calibration shifts on their laws.
- default_bands 4800 and band_t_reference 39200 ordinary binary joint reads
  (default_band_properties.py:197, band_t_reference_properties.py:165).
  Check downstream bands, no projected failure. Cluster-only routes bypass.
Missing rows.parquet, replicates.parquet and property-replicates.parquet limit
individual counts. Old endpoints alone lack cut arrays.

Register probes/study.py after review per runner-brief-paf.md. Coverage only,
n=2000, independent W,A with probabilities .25,.4. Independent response and
Y conditional on W,A. Ordinary and few risks .05 except treated W=1 .22,
response .9 except there .65 and .01 respectively. Reference control risks
.05/.22, treated .10, response .9 except control W=1 .007. In extrap W,A
probabilities .5,.5, control risks .01/.30, treated .05/.01, response .9
except treated W=1 .002. Expected focal responders 130,2,2.1,1. Truth by
enumeration, (B,O)=(.05,.067),(.05,.067),(.0925,.0955),(.155,.0925).
Locked in-sample logistic interactions for Q,p and main effect g. No external
comparator identified. Separate few_slope and extrap_slope disable only
_ratio_reach, verifying the patch and BASE equivalence in tests.

Add fold5 and initial, independent copies of extrap with five stacked
folds. Initial patches _ratio_inputs only, substituting G for K and U for
both surfaces, keeping everything else fixed. Before registering compare
both controls against paired prototypes and BASE, verify patch calls.
Eight independent cells at 4000 each. Public 95% limits. Require complete
finite rows and >=3724 hits per production cell (99% exact lower >=.92),
<3724 per control. At .95 pass .999999932, at .962 effectively one.
At assumed control rates .92/.602/.84 failure power .995097/1/1 rounded.
Family success >=.995096 under those assumptions. Expect fold5 .962,
empty near .92 versus .64 initial. Empty descriptive only. Report lengths
and tails by none, zeros, ones, mixed. Diagnose every red, preserve rows,
check implementation, learners and sparsity. Escalate unresolved failures.
Fresh declaration for defects. No rescue draws, relaxation or calibration
claim. Smoke 80 fits 6.956 CPU seconds projects .773 CPU-hours. Google
only after review. No registered key drawn.

## 6. Plots and assessment
No new method, class, key or matrix entry. Check interval plots, validation,
refits and zero-shift sensitivity. Pure point readers unchanged.

## 7. Docs
Edit docs/technical-reference/inference.md:190, policy-ratio-interval.md:60,
evidence.md and affected method-evidence pages. Explain replacement,
possible very low limits, the guard and learner validation. Say explicitly
that one success and one failure can still give poor coverage. Clustered,
replicate and t-reference fits lack this addition. No X424 roadmap entry.

## 8. Order
Owner requested this amendment. Renew independent review, build, review
code and declaration, Google, then release. Keep X385 b3db01331 eligibility
and X396 b825d47a0 credit. No label work. X413 plan:103,175 and d78172a38
inference/influence.py:3124-26 mark added variance thin_data/few_events.
Verify extrap 6 at integration. Mixed groups need not get that code.
No observed quiet coverage below .90. Empty or tiny subsets inconclusive.
X428 owns clusters. X426 owns ratios, policy means and log links, including
downstream E-values. Neither blocks this repair.

## 9. Questions
Use two surfaces? Yes, one per solve. Keep slope as a floor? Yes.
Protect mixed cuts too? No responder inversion here justifies it.
