# X424 Recompute the attributable fraction at the allowed risk
Rev 2, 2027-01-01

## 0. Sources read
Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Paths omit src/cleverly/.
CLAUDE.md:24,39 and docs/architecture-invariants.md:33,1099 give compatibility,
independent evidence and weights. docs/technical-reference/inference.md:190
gives the current cuts and credit. Plans 525e00eea3801a8e05072cc8467942df27285a58,
X424 scope, log, rev 1, review B1 and M1, pole.py and logratio.py, X399 review
and its cover.py, untilted.py and fix.py give the failure, laws and prototypes.
Apply early-challenge, science, studies, cautions and step-prompts §1.
No external theorem needed. Screens below use unregistered keys only.

## 1. Scope
S1. Repair independent-row binary PAF interval variance, with or without
missing outcomes, at zero tilt. Keep the point, curve, PAR, other ratios,
nonzero tilts, refusals and their text. No new label, warning or option.
SE, limits, tests and downstream variance readers can change.

extrap draw 6, no responders in treated W=1. Fitted risk .532596 there,
B=.160294, O=.220104. BASE .271734 [-.576260,1.090122], supported,
influence_curve, OutcomeTailWarning and PositivityWarning. Truth -.675676.
Rev 1 skips the downward move and misses. New [-.842675,1.347236].
In pole.py extrap 500, hits go from .602 to .882 to .962 (BASE, rev 1,
set). Among 493 supported fits .600/.884/.961. Among 63 old poles
.111/.111/.984. Among 203 empty groups .034/.724/.921. Median length
there drops from 7.49 in rev 1 to 2.32. Require thin_data/few_events for
the sparse cut in this example at X413 integration (§8). No label patch.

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

Pass ratio context only from attributable for scale fraction and natural.tilt
is None. Use actual reported B,O before forming the fraction, never invert
gradients. For each arm a use H=arm.chances[0][:,a], G=natural.chances[0][:,a],
w=population weights, P=natural.response[:,a], U=arm.predictions[0][:,a].
U is the initial prediction supplied to the policy record on every route.
The natural and intervention solves need not yield a common targeted surface.
Observed residuals do not specify every counterfactual. Use neither Y minus
a residual nor a new regression. Leave targeted residuals in the credit.

Keep inference/_hidden.py:526-558. Restrict to w|bH+cG|>0. Order descending
by |L+V|, raw, -U and U separately, L=wbH/node.bounded[:,a], V=wc/P,
raw=w|bH+cG|/(node.raw[:,a] if G>0 else 1). Count finite outcomes among
node.taken==a only. Keep whole adjacent ties (relative 1e-9, infinity
distinct from finite) as :234-251. First two orders allow all zeros or
all ones, third zeros only, fourth ones only. Empty qualifies everywhere.
Mixed and nonendpoint responses get no ratio reach. For m responders
q=hazard_bound(m,alpha), solving (1-q)^m=alpha/2 at common opposite risk
(node_variance.py:107), q=1 for no responders.

Use one replacement formula on every qualifying prefix. For zeros set T=q,
for ones T=1-q, for empty evaluate both 1 and 0. Do not add q to U,
force the sign of the resulting change or switch formulas at a pole.
For each fold f and J=H,G separately, weights u=w J / sum_f w, denominator
over ALL rows of that fold. Define M(x)=P x+(1-P) expit(logit(x)+t).
Use M(x)=x exactly for t=0 or x in {0,1}. X424 always passes t=0.
On the intersection of cut and fold compute
- fitted C_J=sum u M(U), replacement A_J=sum(u P) T +
  sum(u (1-P)) expit(logit(T)+t). At t=0 use sum(u U), sum(u) T directly.
- B'=clip(fsum(B,-C_H,A_H),0,1), O'=fsum(O,-C_G,A_G). Leave O' uncapped.
  Signed change d=B/O-B'/O'. Before clipping this equals
  (b (A_H-C_H)+c (A_G-C_G)) O/O'. Thus a slope can miss the amplification.
  These are sensitivity movements. Reported O need not equal the G-weighted
  initial prediction. Nonnegativity of the unmodified remainder is not assured.

Use binary64, compensated prefix sums (Neumaier), deterministic secondary
order on equal keys by fold,w,H,G,P,U and follower outcome (missing last).
Normalize by fsum of weights. For an untouched fold use d=0. If an affected
O'<=8*ulp(max(O,C_G,A_G)), including 0/0, reject that candidate before
division. This treats cancellation within eight representable steps as zero,
without a fixed risk floor. Also reject nonfinite changes, nonfinite mean
or overflow of the squared SE contribution. Retain all other candidates
and the slope. No new withholding. For B'>0 the ratio diverges at zero.
A finite displayed interval makes no guarantee at that boundary.

For fold evaluation use pooled orders, one m and T and the same direction
across all folds. Reject the whole direction on one invalid fold. Otherwise
take |fsum(d_f)/K| with K folds, a single fit counting as one fold.
Take the maximum R across orders, prefixes and directions per arm, default 0.
At :571-573 use max(small/sum(w),R) in both returns when context present.
For this arm add max(0,(max(small/sum(w),R)/z)^2-credit),
z=reference_quantile(alpha), credit=sum[(L residual_arm+V residual_natural)²]
over all observed followers divided by sum(w)², including those outside the cut.
Preserve calibrated coefficients. Cancel before squaring. Subtract once.

This cannot lower the bound. Rev 1's mass condition alone no longer suffices.
For fixed folds and arms, fold weights of order n, O bounded below, suppose
uniformly over qualifying cuts that weight is O_p(m+log n) and the sum of
w|U-v| is o_p(sqrt(n)) on nonempty cuts with common outcome v. Then
sum w|T-U| <= q sum w + sum w|U-v|. Since q<=-log(alpha/2)/m, the first
term is O_p(log n), also for empty cuts by their weight condition. Thus
all mean changes are o_p(n^-1/2). Projection is nonexpansive, O' stays
positive with probability tending to one, and R²=o_p(1/n). The increase
after the maximum and credit is at most R²/z² per arm. These are sufficient
conditions only. No simultaneous binomial claim for selected cuts, mixed
response protection or uniform guarantee near zero.

## 2a. Early challenge
1. probes/reset.py oracle.py substitutes true opposite risk .78 only on
the verified all-one W=1 ratio cuts. Few 5, one success in a group of 523,
needs lower .349373 to reach .253731. Oracle .141085, q=.975 gives -.253723.
Reference 8, two successes in 532, needs upper -.065897 to reach .031414.
Oracle .155988, q=.841886 gives .245659. Both feasible with slope and credit.

2. probes/attack.py and edges.py. Few 5 five stacked folds SE .132934 to
.221833, three repeats .132694 to .224636. Refit and reload agree. Strata
Z=0,1 SE .151505/.157380 to .434727/.451238. Missing fold evaluation refused
at estimators/tmle.py:7670 (X53). Complete fold reports below. routes.py
confirms zero outcome rejects undefined PAF, all one rejects constant fit.
Preserve separation, constant-cell and unsolved statuses (:12445,9170,
inference/influence.py:3015). No promotion. Contrasts and bypasses §3.

3. Three stress tests beyond the oracle.
- A cut holds O=.25, B=.05, G=U=.5, H=0, no responders. Down to zero
  invalid, up gives R=.1, stable at both adjacent O values. O=.20 leaves
  -.05 downward, R=.138889 upward. A resolved remainder 2^-40 gives
  R=54975581388.6. No cap. One success, G=.25, U=1 and its predecessor
  give signed -7.8 within 4e-14. Zero numerator and denominator also skip.
- Two folds, B=(.05,.12), O=(.15,.20), H=0, G=(.25,.4), U=(.95,.2),
  one zero per fold. Changes -.073265 and .337277, R=.132006 versus
  .205271 if signs lost. Test on unequal sizes and weights too.
- Few 5 zero every thirteenth weight, SE .136530 to .426461 also at 37x.
  Reverse unweighted rows .135887 to .423493 either way. Groups of four
  bypass both, [.554628,.714014] misses. X426 clustered PAF question only.

4. Stop unchanged on changed points, lost intervals, failed oracle or arithmetic,
control passing or unresolved study defect. Another blocker goes to owner.
Keep S1. If still unmerged at end of 2027-01-03 escalate interim withholding
for owner decision. Do not change a label first.

### Screens
probes/paired.py, 500 per review law. Increased SE over 1e-12 in 0 ordinary,
31 few, 98 ref_p2, 201 extrap and 42 extrap_mild. Hits respectively
476 to 476, 464 to 495, 479 to 500, 301 to 481 and 476 to 486.
No remaining invalid denominator. Attack replay also covers 19/19,18/18,
23/23,12/12 old pole fits in few, ref_p2, ratio_m1, few_m2 (150 per law).
Screens describe these designs only. The review used a fixed 1e-9 cutoff.
The prototype uses extended accumulation and §2's scale-aware guard. Test
production compensated sums independently.

probes/fold.py thin ordinary, n=2000, five validation folds, complete outcomes,
W probability .25. Thin g=.4/.004, risks .05/.05 controls and .05/.22 treated.
Ordinary g=.4, risks .30/.30 and .38/.48. 1000 per law. BASE and prototype
both cover 932 thin, 958 ordinary, with 3 and 0 increased pooled bounds.
Ordinary mean SE / empirical SD 1.00278 clears .93 to 1.07 and coverage
clears .925. All experimental today. No X413 caution-free conclusion.
Check in both screen laws with outputs at build, independently of registration.
Repeat against the integrated caution reader. Require >=.90 on uncautioned
thin fits, report inconclusive if absent or exact 99% interval straddles .90.
Resolve an inconclusive screen by further independent screening per cautions §4.

## 3. Code and routes
In inference/_hidden.py:222-258 factor out _qualifying_cuts(order,y,alpha,value)
returning sorted indices, retained ends, common values (NaN empty) and q.
Reuse in _reach without changing existing behavior. Add _risk_moves(cuts,
group,weights,H,G,U,P,t) yielding cut end, direction and four arrays C_H,C_G,
A_H,A_G in fold order. Supply normalized weights and fold ids after masking.
Accumulate the three quantities sum u, sum uP and sum uM(U) per J per fold
once in sorted order. Provide _moved_means(B,O,C_H,C_G,A_H,A_G) returning
projected B', raw O' and the denominator validity mask. Use these helpers in
_ratio_reach(cuts,group,weights,H,G,U,P,t,B,O,alpha) returning scalar R for
that order. X399 supplies t later. X426 can reuse cuts and risk movements
with its own policy masses and transformations. No log-scale change here.

Add keyword-only ratio=None to observed_variance (:519), otherwise ordered
tuples (fold length,B,O). Keep both returns. Pass one tuple for a single solve
from inference/results.py:1121-1155. Add optional means to the fold payload
in inference/influence.py:2401, assemble ratio in :2410-19 beside gradients
in fold_record order (_hidden.py:164). Require consistent payload across
parts. Retain existing fold_record weight scaling for order, slope and credit.
Normalize within folds for the new movement only. Average of fractions at
estimators/tmle.py:13948-13998 requires averaging signed changes.

Use initial columns from estimators/tmle.py:13206-13297,13354-85 for ordinary,
complete, missing, stacked, repeated, fold, stratum, CTMLE and DRTMLE where
they build that record (ctmle.py:2201, drtmle.py:627). Use recorded columns
for mapped inputs. AdaptiveIPTW uses regression_initial for every form,
never regression for the movement (iptw.py:2078-2119). Keep local stratum
records before embedding (tmle.py:12733), and :13466 calls. No new routes.

Keep results.py:1133 exits, influence.py:3050 node subtraction once, skew
limits :3440, split medians :6386, covariance and mapped slopes (results.py:
878,1764). Derived comparisons keep :1107 explanation. No saved format
migration. Leave sensitivity/_tilt_targeting.py:817 and generic hidden_variance
at _hidden.py:485 without context. Zero-shift sensitivity reads the new fit.

X426 finding. logratio.py 400, few/extrap/ref_p2 experimental hits for rr
.5175/.6525/.3550 and ey0/ey_obs .9450/.7775/.9175. Few 5 static rr/or
add zero (targets/builtin.py:1050), later ratios add .125838/.174434 via
results.py:2425-40,2534,1194 and _hidden.py:485. Audit separately shared
policies (longitudinal/estimator.py:3263), survival/result.py:1609,
survival/longitudinal_result.py:728 and relative mediation (estimators/
mediation.py:1452,626). No native PAF there. E-values consume ratio limits
(sensitivity/evalue.py:931,1196-1239). No new fix or coverage claim there.

## 4. Tests
Extend tests/unit/test_policy_ratio_interval.py:114,1023,1054,1121. Replace
universal proportionality to RR by direct whole-prefix enumeration. Pin §1
and §2a, both limits, p-value, covariance, frame, refit and serialization.
Disable R to reproduce draw 6, substitute rev 1 to force its miss. Require
nonzero failures for dropping fitted subtraction, using residual-derived U,
reversing masks, losing empty down or up, multiplying by kappa, omitting G,
bounding G, ignoring weights, splitting ties, summing reaches or credits,
and squaring before cancellation. Test zeros and ones, alpha .1 and .05,
mixed, raw zero, zero weights, exact cancellation, both projection bounds,
invalid numerator over zero, 0/0, eight and nine ulps, overflow, a second
valid direction and directed ±2 on _risk_moves against direct odds.
Check unequal opposing folds, complete and missing, multiarm reference,
strata, odd and even medians, unsolved and constant outcomes, cluster,
replicate, stamped and curve-t exits, PAR and tilt withholding unchanged.
Use absolute 1e-10 and relative 1e-9 tolerances, exact branch assertions.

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

Six independent cells, 4000 each. Public 95% intervals. Require complete
finite rows and each production cell >=3724 hits (99% exact lower >=.92),
each slope control <3724. At .95 production pass .999999932, at .962
effectively one. Control power at .92 and .602 is .995097 and effectively
one. Family success .9950967 by independence under those assumptions.
Report lengths and tails by none, all zero, all one and mixed. Expect empty
extrap coverage near .92 with wider intervals than BASE. Descriptive only.
Diagnose every red including empty and mixed misses. Preserve rows. Escalate
unresolved failures before shipping. Correct defects under fresh declaration,
no rescue draws or relaxed lines. No calibration claim. Smoke 60 fits in
5.735 CPU seconds projects .637 CPU-hours. No registered draws here.

## 6. Plots and assessment
No new class, kind, engine, method, family, target, key or matrix entry.
Test existing interval plots, validation, refits and zero-shift sensitivity
against repaired limits. Pure point diagnostics unchanged.

## 7. Docs
Edit docs/technical-reference/inference.md:190, policy-ratio-interval.md:60,
evidence.md and affected method-evidence pages. State that an empty group's
risk is a prediction, mixed responses may still miss and the lower limit
can extend below any plausible fraction. Explain the guard and learner
validation. No X424 entry in docs/roadmap.md.

## 8. Order
Second reading, tests, build, independent code and declaration reviews,
Google then release. X424 ships alone and first. Keep X385 b3db01331
eligibility and X396 b825d47a0 policy credit and split handling. X413
be5b42774 meets this at the input counts (plan:103,175). Extrap draw 6
must carry thin_data/few_events for zero responders in the deciding cut.
Check that explicitly at integration. The BASE several-decision flag alone
cannot do it (influence.py:2946). Route a missing count to X413 before
release. Keep poor_overlap on its own counts and not_solved on failed solves.
No label, floor or new caution work here.

## 9. Questions
Initial or targeted? Initial consistently, §2. Switch only at a pole?
No, the single rule also shortens empty-case limits. Replace the slope?
Keep it. Extend to mixed? No common endpoint. Claim finite protection
when the cut removes O? No. Keep other valid movements and state the limit.
