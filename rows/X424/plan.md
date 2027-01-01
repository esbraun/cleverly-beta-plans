# X424 Propagate the hidden change through the attributable fraction
Rev 1, 2027-01-01

## 0. Sources read
Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Code paths omit src/cleverly/.
CLAUDE.md:24,39 and docs/architecture-invariants.md:33,1099 give compatibility,
independent evidence and weights. docs/technical-reference/inference.md:190 gives
the current slopes and credit. Plans 215583acad149419a84d74907928a1461f577ee6,
X424 scope and log, X399 plan §2 and independent review B1 and Found on the way,
its cover.py, untilted.py and fix.py give the laws and prototype. Apply early-challenge,
science, studies and cautions. Derivation below requires no external paper.

## 1. Scope
S2 under cautions §4. Fix a missing finite movement in existing independent-row
binary PAF inference, with and without missing outcomes. No new refusal, option,
warning, status, label or change of point or curve. SE, limits, tests and downstream
variance readers can change. Preserve PAR, nonzero tilts and unrelated ratios.
No prerequisite label patch. Leave existing refusals verbatim.

probes/repro.py 3000 replays BASE, REPAIR=1 with 1200 replays the review.
Treated sparse supported 2725/2999 to 1188/1200, reference sparse experimental
2434/2623 to 1040/1044. Different denominators. All BASE PAF misses below the
lower endpoint in the former and above the upper in the latter. PAR 2988/2999
and 2622/2623. Sparse-arm limits are shown (_inference_status.py:1989,2030).
In 100 paired fits per design (screen.py 100), SE increases over 1e-12 in
0 ordinary, 5 few, 10 reference and 0 complete (ordinary risks, response 1,
g=.4/.004 by W, two expected treated at W=1). Mean lengths 3.381 to 3.429 and
4.028 to 4.129 in the sparse response designs. No prevalence extrapolation.
Few draw 5 reports .634321 [.349373,.902306], supported, OutcomeTailWarning
and PositivityWarning. New limits [-.265161,1.480257]. Negative PAF is possible.

## 2. Rule and derivation
For a fixed reference r let Q_a=E[Y|W,A=a,D=1], D response, p_a=P(D=1|W,A=a)
and g_a=P(A=a|W). Assume consistency, reference exchangeability, MAR, positivity,
fixed weights defining the expectation and independent units. B=E Q_r, O=E Q_A>0,
F=1-B/O. Differentiating the outer laws gives Q_r-B and Q_A-O. Differentiating
the conditional risks gives I(A=r)D(Y-Q_r)/(g_r p_r) and D(Y-Q_A)/p_A respectively
by conditional centering. Multiply each sum by weight over mean weight. Combine
with b=-1/O,c=B/O² (targets/builtin.py:681). Keep separate fitted solves.
In each mean, plug-in minus truth plus true expectation of fitted curve equals
E[(Q-Q0)(1-h0/h)] for h=gp at r or h=p at A, by conditioning. For fitted B,O
and truth increments u,v the ratio expansion beyond bu+cv is
v(Ou-Bv)/(O²(O+v)). Thus products plus quadratic error, no estimated-index
linear remainder. Require negligible score error, those errors o_p(n^-1/2),
consistent curves with empirical process control or valid cross-fitting, finite
variance and denominators bounded away from zero. No extra robustness claim.

Only pass ratio context from attributable for scale fraction and natural.tilt
is None. For each arm a retain inference/_hidden.py:526-558 exactly. Write
H=arm.chances[0][:,a], G=natural.chances[0][:,a], w=population weights, Wt=sum w.
Use w|bH+cG|>0, the four existing orders, recorded followers with finite Y,
whole relative ties (1e-9, infinite raw keys separate), prefixes and masks at
:234-251. First two orders allow either common endpoint, negative prediction
zeros only, positive prediction ones only. Empty qualifies everywhere and takes
both directions. Mixed or nonendpoint observations get no new reach.
For m observed followers q=hazard_bound(m,alpha), solving (1-q)^m=alpha/2
under common opposite risk (node_variance.py:107), q=1 if empty.

For each retained cut and direction s=+1 from zero or -1 from one compute
dX=s sum_cut w J_X [p q+(1-p) expit(logit(q)+s t)] / Wt,
J_B=H, J_O=G. Use p=natural.response[:,a]. Use exactly q for t=0 or q=1.
This is the change from the endpoint under a missing log-odds shift t,
by complementing for ones. X424 passes zero. X399 can supply its arm shift.
Sum observed and missing masses separately by prefix. Never multiply by kappa
again. Use actual B,O, never infer from gradients. Set B'=clip(B+dB,0,1),
O'=O+dO. For O'>0 take signed change B/O-B'/O'. Without projection this
equals (b dB+c dO) O/O', explaining the slope failure. This measures an
endpoint stress, not a feasible joint law. Keep O' uncapped above like fix.py.
Remove its artificial positive floors on B' and positive O'. Skip a direction
if any affected O'<=0, even 0/0, or if its change or squared SE contribution
is nonfinite. Never divide there. Keep other directions, cuts, slope and credit.
Use compensated cumulative sums in deterministic tie order (secondary order
by fold, w, H, G, p for identical keys) for new masses only.

For fold evaluation pool orders and count q once as today. For each fold
use that cut's rows in it and that fold's total weight over ALL its rows,
its own B,O and the common direction. Empty intersection contributes zero.
Take absolute value AFTER averaging signed changes equally over all folds.
A single solve is one fold. Let R be the maximum of these absolute changes
over cuts and directions in the arm, default zero. Replace small/total in
both returns at :571-573 by max(small/total,R) when context present.
Thus add max(0,(max(small/Wt,R)/z)^2-credit) per arm, z=reference_quantile(alpha),
credit exactly :545-548 including followers outside the cut and cancellation
before squaring. Never add two supplements. No change to other callers.

The extra variance cannot lower the bound. For fixed fold count, fold masses
of order n, bounded weights and shifts, O bounded below and qualifying prefix
weight O(m+log n) uniformly, q<=-log(alpha/2)/m for m>0 and shifted q<=exp(|t|)q.
Hence moves are O(log n/n), denominators stay positive eventually, projection
is nonexpansive and the added variance is o(1/n). State this sufficient condition.
No uniform validity near zero or simultaneous binomial guarantee for selected cuts.

## 2a. Early challenge
1. oracle.py before drafting. Replace only the all-one W=1 ratio move by the
true opposite risk .78 with safeguards intact. Few 5, one success among 523
population rows in W=1, needs lower .349373 to reach .253731. Oracle .135742,
q=.975 gives -.265161. Reference 8, two successes in 532, needs upper -.065897
to reach .031414. Oracle .158183, q=.841886 gives .248378. Both feasible.
2. Covered by attack.py, routes.py and §4. Stacked five folds .132934 to
.407889 SE, three repeats .132694 to .407602, reload and refit agree.
Missing fold evaluation refused at estimators/tmle.py:7670 (X53).
Complete fold report reachable, BASE SE .071849. Prototype bypasses that
aggregation, so test §2 independently. Strata Z=0/1 SE .151505/.157380 to
.625477/.500898. Entire outcome zero rejects undefined PAF, one rejects
constant regression (:9170). Preserve unsolved and constant-cell statuses
(:12445, inference/influence.py:3015), no promotion. Derived contrasts §3.
3. Three attacks beyond the oracle witnesses:
- Few 2 has O'=-.042405. Skipping leaves [-1.545845,1.673068]. Across 150
per law at zero tilt, all affected intervals covered, 19 few, 18 ref_p2,
23 ratio_m1, 12 few_m2. A full (-infinity,1] would cover all 72 trivially,
withholding gives 72 missing and no conditional coverage. A tiny positive
floor invents precision (B'=.05 at 1e-12 gives F about -5e10). At O' exactly
zero with B' positive the limit diverges. Skipping makes no bound claim there.
- Zero every thirteenth weight on few 5, SE .136530 to .439315, same at 37x.
Reverse unweighted rows, .135887 to .428948 either way. Groups of four
bypass both, [.554628,.714014] misses. Finding Clustered PAF lacks this
protection, no cluster repair or coverage inference from one case.
- Two equal folds B=(.05,.12), O=(.15,.20), dB=0,dO=-.10 each.
Slope .261111, exact .633333, ratio of averages .647619 (routes.py).
4. Stop unchanged on failed oracle, changed points, lost intervals, failed
arithmetic, control passing or unresolved study defect. Return choices to owner.

## 3. Code and route audit
Add private _ratio_reach and optional keyword ratio to observed_variance,
share cut extraction with _reach, retain the pair. Carry fold sizes and
(B,O) in inference/influence.py:2401 fold payload, assemble context in
:2410-19 alongside existing gradients and fold_record (_hidden.py:164).
Pass from inference/results.py:1140-55 only. Preserve :1133 cluster, stamped,
curve-t and replicate exits. Keep node subtraction once, skew limits and
split median (influence.py:3050,3440,6386), covariance and mapped slopes
(results.py:878,1764). Derived comparisons keep :1107 unchecked explanation.
No saved format migration. Refit rebuilds, same-version reload retains.

Point records estimators/tmle.py:12460,13354,13466 include complete response
ones, strata :12733 embed local contrast, :13998 pools. Audit inherited
CTMLE :2501 in estimators/ctmle.py, drtmle.py:627 and AdaptiveIPTW
iptw.py:2078-2119 wherever eligible. Leave sensitivity/_tilt_targeting.py:817
and generic hidden_variance :485 without context.

Finding Log ratio reach. Static rr/or (targets/builtin.py:1050) use log/logit
curves, no such addition on few 5. Later ey0 versus ey_obs uses slopes through
results.py:2425-40,2534,1194 and _hidden.py:485-487, additions .125838/.174434.
A risk .15 to .05 moves log by 1.098612 vs .666667 linear, logit 1.209838
vs .784314. Same exposure for shared-policy ratios through :488, including
longitudinal/estimator.py:3263, survival/result.py:1609 (also complements),
survival/longitudinal_result.py:728 and relative mediation blocks
estimators/mediation.py:1452-66,626. No native PAF there. Investigate separately,
no undercoverage conclusion. E-values refuse PAF and consume ratio limits
(sensitivity/evalue.py:931,1196-1239), no independent hidden move.

## 4. Tests
Extend tests/unit/test_policy_ratio_interval.py:114,1023,1054. Replace universal
proportionality to RR addition by separate direct prefix enumeration and check
both public limits, p-value, covariance, frame, refit and serialization. Mutate
sign, omit G, use bounded G, omit weight, double credit, separate residual
squares, reverse masks, split ties, sum reaches, disable ratio.
Pin §2a, alpha .10/.05, empty both signs, mixed, raw zero, cancellation, zero
and adjacent positive/negative O', B' at both bounds, directed ±2 helper only.
Unequal folds with unequal weights and opposing changes must fail pooling means
or averaging absolutes. Check complete and missing, multiarm reference, statuses,
even and odd medians, cluster and replicate bypass, old tilt withholding and
PAR unchanged. Compare via absolute floor 1e-10 and relative 1e-9.

## 5. Studies
probes/count.py counts candidate reads in committed CSVs, including controls
and shared draws. 13 directories, 154600 reads. No registered keys drawn.
- policy_ratio_interval 20000 direct. Five lower and tail gates, no PAF width
ceiling, old and legacy controls separate (tests/studies/policy_ratio_interval.py:
642-670,803-850). Larger single-fit limits favor these gates. Check median
separately on integration. No evidence its .999 coverage verdict flips.
- tmle3 1600, tmle3_cvtmle 1600, five_fold_cvtmle 4000, repeated_crossfit 800,
tmle_mar_attributable 13200, adaptive_iptw 1200 and adaptive_iptw_pairing 3000,
drtmle_oat_per_arm 800, drtmle_oat_per_arm_strata_missing 4800,
ctmle_oat_per_arm_parametric_extensions 59600. Bias alone invariant. Calibration
and SE comparisons could move, no evidence of margin-sized shifts on their laws.
- default_bands 4800 and band_t_reference 39200 ordinary binary joint reads
(default_band_properties.py:197, band_t_reference_properties.py:165).
Check downstream bands, no projected failure. Cluster-only studies bypass.
All stand per docs/development/method-benchmarking.md:680-712. Add recorded-before
rows and evidence notes for exposed studies. Missing rows.parquet, replicates.parquet
and property-replicates.parquet prevent exact changed-fit counts, even limits
alone lack cut arrays. Inventory is exposure, not a claim every read changes.

Register probes/study.py per runner-brief-paf.md. Coverage only, n=2000, independent
W~Bernoulli(.25), A~Bernoulli(.4), independent response and Y given W,A.
Ordinary and few risks .05 except treated W=1 .22, response .9 except there
.65 and .01 respectively. Reference risks .05/.22 controls, .10 treated,
response .9 except control W=1 .007. Correctly specified logistic interactions
for Q,p and main effect g, in sample. No external comparator for this supplement.
Separate few control turns off only _ratio_reach. Each cell 4000 independent
draws, public 95% limits, complete finite outputs. Three production cells
must each reach 3724 hits (exact 99% lower >=.92), control must fall short.
At .95 each passes with .999999932, control power at .909 is .999999708,
union lower .999999503. Report lengths and tails by responder agreement.
Smoke 40 BASE fits 2.484 CPU seconds, .276 CPU-hours projected. Diagnose every
red before release. Fix defects under fresh declaration, no rescue draws,
relaxed gates or SE calibration claim. Escalate unresolved misses.

## 6. Plots and assessment
No new kind, class, engine, method, target, key or matrix entry. Existing
interval plots and zero-shift sensitivity must agree with repaired limits.
Test interval validation and refits read them. Point-only diagnostics unchanged.

## 7. Docs
Update docs/technical-reference/inference.md:190, policy-ratio-interval.md:60,
evidence.md and affected method-evidence pages. Explain poles, mixed responders,
possibly very wide limits and learner validation by users. No X424 roadmap entry.

## 8. Order
Independent challenge, tests, build, independent review, declaration review,
Google then release. No dependency on X399. Preserve X385 b3db01331 eligibility,
X396 b825d47a0 split handling and X413 be5b42774 counts. At X413 plan:103,134,175
carry thin_data/few_events where its count or flag fires, poor_overlap on its
own counts and not_solved on failed solves. No automatic mark for this supplement.
Respect X413/X414 queue precedence. No work to lower or restore labels.

## 9. Questions
Replace slope? Keep it to avoid losing existing protection. Expand to mixed?
No common endpoint. Require a finite pole bound? No, report the limitation.
