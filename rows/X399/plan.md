# X399 Restore tilted attributable intervals using both solves
Rev 4, 2027-01-01

## 0. Sources read
BASE ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Paths omit src/cleverly/.
CLAUDE.md:24,39 and docs/architecture-invariants.md:33,1099 give
compatibility, witnesses and weights. Plans ac97cb6c7702df19196ac0386babf276c96b0c90,
X399 scope, rev 1 and rev 3 readings, X424 withdrawn reading, targeted.py
and X424 rev 3 handoff supply the fault and shared repair. Apply guides
early-challenge, science, cautions, studies and step-prompts §1.
X352 external links unavailable. No claim depends on them.
sensitivity/_tilt_targeting.py:118-148,310-334,383-397,910-927 gives
the transform, scores, reported means and curves used below.

## 1. Scope
S3. Restore eligible binary PAR and PAF limits off gamma zero, including
arm directions. No option. Keep points, warnings, licences and all other
refusals with existing text. Already displayed limits can widen by more
than 10%. On probes/repro.py at +2 BASE shows .093475 and .573678 with
few_responders, no SE or limits, Missing limits, OutcomeTailWarning and
PositivityWarning. Rev 4 gives [.047394,.140455] targeted and
[.383664,.752628] targeted_descriptive. No label work.
probes/frequency.py, n=500, P(W=1)=.25, independent A prevalence .4,
risk .15, response .9 except A=W=1 with risk .95 and response .8/.2/.1.
At ±2 any loss affects 0/1/18 per 100 respectively, design frequencies.

## 2. Rule and derivation
Take a fixed finite shift t_a=gamma times the declared multiplier (default 1).
Conditional on W and arm a let g be treatment chance, P response chance,
Q responder risk, R response indicator and h_t(x)=expit(logit x+t).
Set h_t(0)=0, h_t(1)=1, h_0(x)=x. Assume missing risk h_t(Q),
consistency, reference exchangeability, positivity, fixed nonnegative
weights defining the expectation and independent units. Then
M_t(x,P)=Px+(1-P)h_t(x) by total probability,
B=E M_r(Q_r,P_r), O=E M_A(Q_A,P_A). PAR=O-B, PAF=1-B/O for O>0.

Write k=M_Q=P+(1-P)h(1-h)/(Q(1-Q)), M_P=Q-h.
Differentiating the two conditional means contributes
Z=k R(Y-Q)/P+(Q-h)(R-P) by conditional centering. Differentiate
the outer laws too. The curves before multiplying by weight over mean
weight are M_r-B+I(A=r)Z_r/g_r and M_A-O+Z_A. Use each solve separately.
Combine with (b,c)=(-1,1) or (-1/O,B/O²) respectively for PAR and PAF.
With d=(Q0-Q,P0-P), conditional E0 Z=k P0 dQ/P+M_P dP.
Subtract M0-M. The result is k dQ dP/P minus the integral over s in
[0,1] of (1-s) d' Hessian(M)((Q,P)+sd) d. For B add (g0/g-1) E0 Z.
At truth increments u,v of fitted B,O, PAF beyond bu+cv has remainder
v(Ou-Bv)/(O²(O+v)). No linear estimated-index remainder. Require finite
variance, consistent curves, bounded derivatives, denominators bounded
below, those errors and score error o_p(n^-1/2), empirical process
control or valid cross-fitting. No double robustness in Q.

For each repeat take u_i=w_i/Wt with Wt=sum w. From the arm solve take
PB=arm.mechanism[:,r], F=M_r(arm.outcome[:,r],PB). From the natural
solve take PO=natural.mechanism[i,A_i], D=M_A(natural.outcome[i,A_i],PO).
Thus B=sum u F and O=sum u D. On arm a, J=I(a=r), K=I(A_i=a).
For any disjoint partition of the rows the sums of u J F and u K D over
its parts and all arms recover B and O, since both indicators sum to one
over arms. Include the complement. Overlapping cuts are alternatives.

Keep inference/_hidden.py:526-568. Only for ordering, slope, endpoint
and credit let U be the initial prediction, G fitted treatment chance,
P=arm.mechanism[:,a], k at arm.outcome[:,a]. H=w|bJ+cG|,
L=wkbJ/node.bounded[:,a], V=wkc/P. Keep rows H>0. Sort descending
by |L+V|, Hk/(node.raw[:,a] if G>0 else 1), -U and U separately.
Follow X424 §2 ties and summation including deterministic tie breaks
(append PB,PO before outcome). Count finite observed followers only.
Allow whole prefixes with zeros or ones in either first order, zeros
only in third and ones only in fourth. Empty always qualifies. Mixed
never does. At m>0, (1-q)^m=alpha/2 for common opposite probability
q=hazard_bound(m,alpha). At m=0 use q=1. This is a sensitivity envelope,
without simultaneous coverage over selected prefixes.

Keep S=q sum Hk/Wt and E=sum H delta/Wt. For unanimous value v,
delta=Pq+(1-P)h_((1-2v)t)(q) by h_t(1-q)=1-h_(-t)(q).
Empty gives delta=1. Also try T=q after zeros, T=1-q after ones,
both 0 and 1 separately if empty. M is increasing so these give the
opposite extremes. For each (mass,Z,p)=(J,F,PB),(K,D,PO) remove
C=sum_cut u mass Z and insert A=T sum_cut u mass p +
h_t(T) sum_cut u mass (1-p). No second tilt or k multiplier.
B'=clip(fsum(B,-C_B,A_B),0,1), O'=fsum(O,-C_O,A_O) uncapped.
At PAR take R=|(O'-B')-(O-B)|, including zero O'. At PAF take
R=|B/O-B'/O'|. Before clipping this is
|b(A_B-C_B)+c(A_O-C_O)| O/O'. Even with an unchanged ratio slope
the last factor can be large. Rev 3 wrongly removed M(U,P) on J,G.
O' is a sum of nonnegative remaining and replacement contributions.
For PAF reject just this candidate before division if O'<=
8*ulp(max(O,C_O,A_O)), including 0/0. At zero with B'>0 there is
no finite fraction bound. Reject nonfinite movement or squared SE
overflow as in X424. Retain all other candidates and both prior reaches.

Per arm take Zmax=max(S,E,R) over all candidates, default 0. Sum
max(0,(Zmax/z)²-credit) over arms with z=reference_quantile(alpha).
Credit=sum of squares of (L residual_arm+V residual_natural)/Wt over all observed
followers, including those outside the prefix. Preserve calibrated
coefficients, cancel before squaring and subtract once. This weakly
increases the single-solve bound. No new withholding.

For bounded shifts, h and M are exp(|t|)-Lipschitz in x. Assume fixed
arms and repeats, Wt of order n, bounded weights and slopes, O bounded
below for PAF, uniform cut weight O_p(m+log n), and uniformly for
unanimous nonempty cuts sum_cut w(J|F-v|+K|D-v|)=o_p(sqrt(n)).
Since M(v,p)=v, each unnormalized change is bounded by this sum plus
exp(|t|) q times cut weight. The latter is O_p(log n) since
q<=-log(alpha/2)/m or by weight alone if empty. Hence S,E and the mean
changes are o_p(n^-1/2). Projection is nonexpansive and O' stays positive
with high probability, so R too is o_p(n^-1/2). The increase is bounded
by the sum of squared reaches divided by z², hence o_p(1/n).
Sufficient only, with no uniform guarantee near zero or for growing tilts.

## 2a. Early challenge
1. Run probes/known.py using four.trial in both calls after importing
four first. Two successes, risk .18. Slope lower limits .074043/.474284
miss .054122/.425749. Substitute .82 for q in both finite reaches on
the two-success cuts, retain slope and credit. Lower ends .051015/.400267
suffice. Proposed q=.841886 gives §1.
2. Use four.trial also in probes/attack.py. Stacked pooled solves, repeats,
weights, reversal, reload and refit covered. Three repeats, three folds,
PAF .572679 SE .129646 [.300979,.828420]. Cluster and replicate bypass
at _tilt_targeting.py:776, stamped df and curve-t at results.py:1133.
One split of three folds refused. Missing fold evaluation refused X53
(estimators/tmle.py:7670). Explicit strata refused, skipped by default
(sensitivity/missingness.py:819). Preserve fit exclusions, CTMLE/DRTMLE
diagnostic, constant and unsolved behavior (:671,975, _tilt_targeting.py:409),
undefined ratios and zero shift. Other contrasts and saved input untouched.
3. Three hardest cases:
- ref_p2 draw 5, empty reference. Both initial endpoints failed. Across
  2000 pairs restored PAF hits 174 to 386 of 386, empty 35 to 247 of
  247, restored median width .428 to 1.543. Draw 5 B=.279373 O=.183546,
  cut contributions .225017/.105754 on 498/294 rows. Replacing just that
  cut by true responder risk .22 gives PAF -.255177, upper -.229636,
  missing -.187052 due to remaining fit error. Both extremes yield
  [-1.354200,.325700] vs rev 3 [-.694693,-.346226].
- ratio_p2, 6 PAR and 3 PAF restored misses in 193, all two successes.
  Draw 76 lower .139395/.833014 vs truth .133299/.810808.
- At +3 on that law PAR 178/200. Every miss already shown with mixed
  responses and poor_overlap, 14 one of each. Restored 29/29 on both.
4. Stop on failed two-success oracle, reconstruction, lost limits, wrong points,
clear restored or uncautioned shortfall below .90, or §5 failure.
Escalate, no silent fallback. Mixed shown shortfalls are descriptive.

Run probes/four.py with probes and both review directories on PYTHONPATH
from scratch. Six arguments ref_p2:2000 ratio_p2:1000 ratio_p1:1000
ratio_m1:1000 few:1000 extrap:1000 replay rev 3. Also run each attacks
key with :200. Prefix check_ on ref_p2,few,ordinary at 330 and ratio_p2,
ratio_m1,extrap at 250 for the separate targeted.py keys and bound checks.
Use X413 d78172a38 src first for cautions, compare BASE draws 0,1,5.
Use source for quiet per X413 plan:253. Internal checks the constructed
estimate (inference/influence.py:3124 on X413), not public sweep output.
Review restored PAF 27 to 77 of 77 on ref_p2. All restored estimates
have internal few_events and input cautions. Quiet fits only on ordinary.
Screens use extended precision prefixes, no registered draws.
Across original and attack keys 2547/2562 PAR, 2547/2557 PAF restored.
Every restored miss had one to four successes and no failure. At extrap
408/412 restored per target, empty 408/408. No poles, max gap <1.71e-14.
Guard witness F=.05,D=.25,U=.5, all A=1,g=.5,P=k=1,t=2, all empty,
w=(0,1,3), alpha=.05, node loads divide by 1, synthetic inputs.
At O=.25+8 ulps reject T=0 on arm 1, at 9 retain, bound 2.60734e27.
Reversal with weights times 37 agrees. No uniform near-pole guarantee.

## 3. Code
X424 rev 3 merges first. It adds surfaces=(F,D) to attributable,
ratio components (size,B,O,F,D) for native untilted fractions and
_qualifying_cuts, _ratio_inputs, _risk_moves, _moved_means, _ratio_reach.
At sensitivity/_tilt_targeting.py:780-823 pass (F,D) for both targets
using tilted_regression on already sliced arm,natural as at :327,394.
Add keyword response_pair=(PB,PO) here only. Preserve arm.mechanism
in the existing second record for S,E and credit. Keep propensity
calibration :785-797 and scaled inputs. No re-solve or cache writes.

In inference/results.py:1121-56 keep :1133 exits. Thread response_pair
and fraction=(estimate.scale=="fraction") through observed_variance. For tilt
require both pairs and build one X424 component also for PAR. Extend
_ratio_inputs with optional response_pair. If present return J,K,F,D,
PB,PO,t_a from this payload and natural.tilt[a]. Otherwise unchanged.
At _hidden.py:519-573 reuse _qualifying_cuts and feed masked vectors
with a single group, u=w/Wt to X424 _ratio_reach for PAF. For tilted
PAR consume _risk_moves and _moved_means on those same inputs, ignoring
the ratio validity mask. Keep only finite means and changes, §2.
Reuse :252-262 for S and E. Return the single §2 bound. No context
for untilted PAR. Default fraction to ratio is not None on other routes.
Retain X424 fold pooling for untilted PAF only.

Remove withhold_tilt and the second return, drop [0] at _hidden.py:485,487. In inference/influence.py
remove only _PolicyInterval.exact and its propagation (:2400,2429-39),
consume scalar at :2418. Delete _split_withheld, _tilt_factor,
_withheld_tilt and :6433-34. Preserve node subtraction once (:3050),
split variance, median with split dispersion (:6386), leverage after
combination (missingness.py:984) and skew limits. One bound per repeat.
No change to leverage records named exact.

In sensitivity/missingness.py:598-645,803,861-875,907-909 delete
withheld plumbing. Use tilted.std_error and tilted.ci directly, include
all targeted nonzero keys in readings. Drop withheld and few_responders
from _objects.py:420,491,537. Remove Missing limits in _summaries.py:1558
only. Preserve the diagnostic and other withholding paths. Update tests/unit/
test_policy_ratio_interval.py:300,495,526,713,956,1082,1102 and
test_missingness_tilt_targeted.py:280. Preserve historical readers of old rows. No saved-format shim.

## 4. Tests
Extend tests/unit/test_policy_ratio_interval.py and tilt tests. Enumerate
all whole ties directly with odds arithmetic and assert §2a points, SE,
limits, statuses and warning sets. Require both weighted reconstruction
identities before masking. Kill initial U on either side, G for K, swapped
P, common t, double tilt, missing slope or E, delta PAF, dropped PAR move,
lost empty direction, wrong sign and credit twice or before cancellation.
Use unequal explicit PB,PO on a synthetic cut and a nonzero witness for
each. Include O'=0 with either B', negative roundoff, 8 vs 9 ulps, valid
opposite direction, clipping, overflow, ties at infinity, alpha .10,
zero and rescaled weights, permuted rows, reversal, relevelled reference,
three arms including zero multiplier, one success and one failure.
Check §2a routes, even and odd medians, leverage, covariance, no mutation
of saved fits, refits and other tilt targets. Match exact branches and
numeric atol 1e-10 rtol 1e-9. Confirm independent hide and controls on
paired BASE fixtures and synthetic red, duplicate and missing rows.

## 5. Studies
probes/count.py at BASE finds policy_ratio_interval 13 nonzero reads,
52000 intervals, 832 withheld and missingness_tilt_inference three PAR
reads, 25200 intervals. Missing rows.parquet, replicates.parquet and
property-replicates.parquet prevent individual recounts. Both historical
results stand under docs/development/method-benchmarking.md:680-714.
Record both in tests/canonical/recorded-before.md and evidence notes.
The latter's property gates read ATE (tests/studies/missingness_tilt_properties.py:4).
Ordinary PAR coverage and tail gates face only widening. Tilted PAF is
descriptive. Retire the tilt_few shown-only claim and paired shown
control together. They measure a removed decision and would coincide
under production (tests/studies/policy_ratio_interval.py:491,771,803,831).
Keep archived verdicts. Replace that evidence with this new declaration,
no label rerun. No external comparator identified.

Port probes/study.py per runner-brief-tilt.md. Independent keys per cell.
Coverage only, nominal 95%, n=2000 iid, tilt +2. Default W binary with
probability .25, independent A probability .4. Conditional on W,A draw
response P and responders' Y risk Q. Defaults Q=.05,P=.9. Ordinary and
few set (Q,P)=(.22,.65) and (.22,.01) in treated W=1. ref_p2 sets
(.22,.007) in reference W=1 and (.10,.9) in treated. For extrap W and
A probabilities .5, Q rows (.01,.30),(.05,.01), P=.9 except treated
W=1 .002. Expected focal responders 130,2,2.1,1. Enumerate §2 truth.
Logistic g main effects, Q and P with interactions, C=1e6, in sample.
Multi uses W indicators with probabilities .5,.25,.25 for levels 0,1,2,
few on both nonzero levels, five stacked folds once. Compare depth-three
tree Q to logistic. Expect overall shortfall especially mixed and partial
logistic improvement. Compare Q RMSE. Overall descriptive. Stop on empty
or hits/n <.90 among restored per target per multi. Report exact 99% limits.

12000 draws each few, ref_p2, extrap. 4000 each ordinary, both multi
and three independent controls. Legacy loop computes BASE slope and
endpoint bounds before node subtraction. Store hide by target using
sqrt(V+endpoint bound)>1.1 sqrt(V+slope addition) after leverage in
these one-repeat cells. Verified against BASE on 180 smoke estimates.
Both targets overall on ordinary, few, ref_p2 and extrap and restored
in the last three require exact two-sided 99% binomial lower >=.92.
At actual n need binom.isf(.005,n,.92)+1 hits, 756/800, 3724/4000 or
11117/12000. Empty required subset fails. Controls must fail the same
line overall AND restored on their designated target. Slope uses few
PAR, extrap_slope uses extrap PAF, rev3 uses ref_p2 PAF with §2 except
initial M(U,P) for both surfaces, J,G masses and shared arm P, exactly
the failed rule. Other control target descriptive. Require finite rows,
unchanged points, SE at least max-reach rev 1 SE. Retain warnings, tails,
length and coverage by hide and focal empty, zeros, ones, mixed. Expect
large empty-group gains in ref_p2 vs rev3 and extrap vs slope.

design() integrates random denominators. At .95 and .15 restoration
pass .99498 restored, overall >=.9999999. At .08 restoration multi
passes .99987 per target. At control rates .91/.90/.65 overall and
.65/.46/.05 restored with .15 restoration, each failure power >.99999.
Union bound family >=.96938 under those assumptions. At .907 restored
tree PAR coverage with .10 restoration that gate passes .69410 and
family lower bound falls to .66360. Keep gate and investigate learner
and responder mix on red. Preserve every failure, investigate design,
implementation, solves and sparsity, escalate unresolved failures,
fresh declaration for defects. No rescue draws or calibration claim.
Smoke ten fits per cell projects 2.726 CPU-hours for 60000 fits.
Google only after review. No registered draw.

## 6. Plots and assessment
Test MissingnessTilt.plot (_objects.py:575), summaries, exports and
use_ci tipping search (missingness.py:2046) with newly finite limits.
Point search, fit validation, refits and other sensitivities keep their
inputs. No new method, class, key or plot matrix entry.

## 7. Docs
Update missingness_tilt docstring (missingness.py:537-539,593), object,
docs/api/sensitivity-validation.md:72, technical-reference/
validation-methods.md:4264 and evidence pages plus PR body. Explain
restoration, loss of Missing limits, potentially very wide intervals,
mixed misses even with one success and one failure, weak overlap, and
user validation of learners. No roadmap entry to remove for X399.

## 8. Order
Owner requested this amendment. X424 rev 3 first, fresh independent
clearance, build, independent code and declaration reviews, Google, release.
No label change. Preserve X385 eligibility and X396 b825d47a0 credit. X413 reads
input cautions and keeps licences (plan:196,253). Verify the integration
on restored fits. X425 owns separate slope work.

## 9. Questions
Restore both? Yes, subject to the independent reading and gates. Keep
slope and endpoint? Yes. Add a mixed rule? No inversion here warrants one.
