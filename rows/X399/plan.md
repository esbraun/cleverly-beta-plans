# X399 rev 3 · stopped at B1
2027-01-01. Decision record only. Supersedes the rev 2 handoff.
Do not build or launch. Rev 1 failed the reference-arm check and the
requested X424 rev 2 rule fails it again. Keep BASE pending owner decision.

## 0. Evidence
Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b, paths omit src/cleverly/.
Plans 525e00eea3801a8e05072cc8467942df27285a58 plus the handed-over X424
rev 2. X399 scope, independent review, cover.py, fix.py, probes/oracle.py,
X424 review pole.py, CLAUDE.md:24,39, guides early-challenge, science,
studies, cautions and step-prompts §1. External X352 links unavailable.
No result depends on them.

## 1. User effect
S3. At tilt +2 probes/repro.py gives PAR .093475 and PAF .573678,
few_responders, no SE or limits, Missing limits, OutcomeTailWarning and
PositivityWarning. In probes/frequency.py 0/1/18 of 100 fits per law lose
any interval at ±2 (n=500, binary W with prevalence .25, independent A
with prevalence .4, risk .15 and response .9 except A=W=1 with risk .95
and response .8/.2/.1). These are design frequencies. Nothing ships.
The tested candidate restores eligible binary nonzero tilts, including
arm-specific shifts. It can widen limits already shown by more than 10%
for PAF. It keeps points, warnings, licences and other refusals.

## 2. Calculation tested
Given covariates and arm a, let Q be responder risk, P response probability,
D response indicator, g treatment probability. With fixed finite arm shift t,
missing risk h(x)=expit(logit(x)+t), M(x)=Px+(1-P)h(x). At x=0,1 or t=0
use h(x)=x. Assume consistency, exchangeability for reference r, positivity
and independent units with fixed weights. B=E M_r(Q_r), O=E M_A(Q_A)>0.
PAR=O-B, PAF=1-B/O. Differentiating Q and P gives
F=Dk(Y-Q)/P+(Q-h(Q))(D-P), k=M_Q. Outer differentiation gives curves
M_r-B+I(A=r)F/g_r and M_A-O+F at respective solves with weight over mean
weight. Combine with (b,c)=(-1,1) or (-1/O,B/O²).
See sensitivity/_tilt_targeting.py:1,310,383,777.

With dQ=Q0-Q, dP=P0-P the expected fitted F is k P0 dQ/P+M_P dP.
Subtracting M0-M gives k dP dQ/P minus the integral from 0 to 1 of (1-s)
times the Hessian along the segment applied twice to (dQ,dP). For B add
(g0/g-1) times expected F. At truth increments u,v in B,O the ratio
remainder beyond bu+cv is v(Ou-Bv)/(O²(O+v)). Require bounded derivatives,
denominators away from zero, finite second moments, these errors and solve
error o_p(n^-1/2), consistent curves and empirical process control or valid
cross-fitting. None of this ensures coverage for the sparse cells below.

Keep inference/_hidden.py:519-573. J=I(a=r), G fitted treatment chance,
U initial repeat.nuisance.outcome.arms on every route, P=arm.mechanism,
k at targeted arm risk, L=node.bounded[:,a], Wt=sum w, H=w|bJ+cG|.
For H>0 sort descending by |wk(bJ/L+c/P)|, Hk/(node.raw[:,a] if G>0 else 1),
-U and U separately. Count only finite observed followers of a. Keep whole
adjacent ties (:234-251, relative 1e-9, infinite distinct from finite).
First two orders admit either unanimous endpoint, third zeros, fourth ones.
Empty qualifies everywhere, mixed never. With m responders take
q=hazard_bound(m,alpha) solving (1-q)^m=alpha/2 for common opposite risk,
q=1 if empty. No simultaneous binomial guarantee over selected prefixes.

Keep slope S=q sum Hk/Wt and endpoint reach E=sum H Dstar/Wt.
For zeros Dstar=M(q)-M(0), for ones M(1)-M(1-q), for empty 1.
Rev 1 stopped there. Rev 2 moved each mean by signed Dstar times its
own mass for the extra PAF ratio reach. Rev 3 substitutes one risk instead.
For zeros T=q, ones T=1-q, empty evaluate both 0 and 1. These are the
extremes under the responder bound since h is increasing. For K=J,G put
u=wK/Wt. Removing the initial fitted contribution and inserting T gives
C_K=sum u M(U), A_K=T sum uP+h(T) sum u(1-P) on the cut. Thus
B'=clip(fsum(B,-C_J,A_J),0,1), O'=fsum(O,-C_G,A_G), uncapped, starting
from actual reported means. Before projection the signed PAF movement is
[b(A_J-C_J)+c(A_G-C_G)]O/O'. No extra k. The reported solves need not
sum to the initial predictions. This is a sensitivity calculation.

Use X424 rev 2 §2 unchanged. Reject just this ratio candidate before
division for O'<=8*ulp(max(O,C_G,A_G)), including 0/0, nonfinite means,
nonfinite changes or squared SE overflow. No floor. At zero with positive
numerator no finite ratio bound exists. Keep S,E and other candidates.
Otherwise R=|B/O-B'/O'|. Over all cuts and directions per arm take
Z=max(S,E,R), default zero, omit R for PAR. Add max(0,(Z/z)^2-credit)
per arm with z=reference_quantile(alpha). Credit sums over all observed
followers [wk(bJ residual_arm/L+c residual_natural/P)/Wt]^2 using separate
targeted residuals and calibrated coefficients. Subtract once after
cancellation. This cannot reduce BASE variance.

For bounded shifts h is exp(|t|)-Lipschitz. Assume fixed arms, bounded
weights and k, Wt proportional to n, O bounded below, cut weight uniformly
O_p(m+log n) and sum w|U-v|=o_p(sqrt(n)) on nonempty cuts at endpoint v.
Then sum w|T-U| <= q sum w + sum w|U-v|. First term is O_p(log n) since
q<=-log(alpha/2)/m, also for empty by weight alone. Hence mean changes
are o_p(n^-1/2), clipping is nonexpansive and O' stays positive with high
probability. Thus R²=o_p(1/n), as are S²,E². Rev 2's mass condition alone
no longer suffices.

## 2a. Early challenge
1. probes/known.py. Two successes at risk .18 and response .01. Slope
lower ends .074043/.474284 miss truths .054122/.425749. True opposite
risk .82 in both finite reaches with slope and credit retained gives
.051015/.401545. Proposed q=.841886 gives [.047394,.140455] and
[.385074,.751300]. This example alone passed.
2. Record built at sensitivity/_tilt_targeting.py:776-823 only for binary
eligible fits. Clusters and replicates bypass, stamped df and curve-t
bypass inference/results.py:1133. Fold evaluation refused at
estimators/tmle.py:7670, explicit strata refused and skipped by default at
sensitivity/missingness.py:819. Keep exclusions, constant statuses (:671,
_tilt_targeting.py:409), unsolved warnings (:975 of missingness.py), zero
shift, original contrasts and saved fit unchanged.
3. probes/witness.py checks three attacks.
- ref_p2 draw 5. Empty reference cut of 498. B=.279373, O=.183546,
  mean U=.042128, mean M(U)=.243242. Direct odds arithmetic at T=0,1
  gives O'=.147789,.294790 and R=.041563,.064827. True T=.22 gives
  R=.043851. Neither proposed nor truth substitution extends rev 1
  [-.694693,-.346226] to -.187052. Need another .159174 at the top.
  Rev 2 reached .191736. This failure is independent of the pole guard.
- Cut holds all O=.25. Down gives 0, one float up gives 5.55e-17,
  O=.20 gives -.05. Reject these, retain R=.1,.1,.138889 respectively.
  Same after reversal and 37x weights including zero.
- Three stacked folds and three repeats, PAF .572679, SE .127670,
  [.305119,.824522]. Reload and refit agree on SE.
4. Stop on two failed rules. Rev 1 and rev 3 fail the same B1 check.
No change of gates or untested combination. See §9.

### Paired review screens
Run probes/replay.py ref_p2:2000 ratio_p2:1000 ratio_p1:1000 ratio_m1:1000
few:1000 extrap:1000 in scratch with probes on the import path. Use separate
scratch and insert former before the law arguments for rev 2. These are
zero-based review keys, cover.py laws and pole.py extrap with t=+2.
Restored means BASE few_responders for that target. Each pair is all hits
then restored hits. Both columns for PAF use the same denominators.

    law       N     PAR rev 3           PAF rev 1         PAF rev 3
    ref_p2   2000   1998 385/387        1787 174/386      1787 174/386
    ratio_p2 1000    902 187/193         913 167/193       923 177/193
    ratio_p1 1000    973 268/269         933 247/269       948 262/269
    ratio_m1 1000   1000 558/558         815 558/558       926 558/558
    few      1000    977 197/198         963 193/198       966 196/198
    extrap   1000    991 408/412         583   0/412       991 408/412

All 212 restored ref_p2 PAF misses were in empty groups (35/247 hits).
Shown PAF covered 1613/1614. Rev 2 gave 1999/2000 and 386/386 restored.
Median restored PAF length fell from 1.3860 to .4280. The exact 99%
interval for 174/386 is [.3852,.5176] and for 1787/2000 [.8745,.9106].
In ratio_m1 126/442 shown PAF intervals widen vs BASE, hits 257 to 368.
Even restored ratio_p2 PAF is only 177/193. In few median lengths are
.8358 PAR and 13.279 PAF. In extrap empty both targets cover 408/408,
mixed 0/5, slope-only PAF 583/1000 and 0/412 restored.
Rev 2 extrap PAF also gave 991/1000 and 408/412 restored, median
restored length 2.7385 versus 2.2236 under replacement.

## 3. Dependency
X424 merges first in any continuation. Both rows meet at attributable
(inference/results.py:1121-1156), observed_variance (_hidden.py:519-573)
and _PolicyInterval.pooled (inference/influence.py:2403-2419). X424 adds
ratio context and _qualifying_cuts, _risk_moves, _moved_means and
_ratio_reach(cuts,group,weights,H,G,U,P,t,B,O,alpha). For the failed
candidate, context is active also at tilted fraction, group one solve,
weights w/Wt, H argument J, arm t. No change to untilted folds.
No such code exists yet. Prototype uses fix.py with initial columns and
extended precision prefixes in place of X424's deterministic compensated
sums. The direct positive-denominator counterexample is far from rounding.

## 4. Checks
First ten draws per law compare reconstructed limits to public sweeps with
the candidate patched in memory. Slope limits match BASE widths where shown.
Recheck skew limits, split medians, leverage, zero shift and all §2a routes
before any future release. Keep BASE pair and withhold_tilt while blocked.
A joint restoration would leave one bound with independent study controls.

## 5. Frozen study comparison, blocked
probes/count.py finds policy_ratio_interval 13 reads, 52000 intervals,
832 withheld and missingness_tilt_inference three PAR reads, 25200 intervals.
Missing rows.parquet, replicates.parquet and property-replicates.parquet
prevent individual recounts. No change, no rerun under docs/development/
method-benchmarking.md:680-712. For joint restoration the latter ATE gates
are untouched (tests/studies/missingness_tilt_properties.py:4), ordinary
PAR limits only expand and shifted PAF is descriptive. The tilt_few
shown-only claim would be retired since production and old control would
coincide (tests/studies/policy_ratio_interval.py:489,771,803,830).

probes/study.py fixes iid n=2000, +2, nominal 95%, W probabilities .75,.25,
independent A probability .4. Defaults Q=.05, P=.9. Ordinary and few treated
W=1 use (.22,.65) and (.22,.01). In ref_p2 reference W=1 uses (.22,.007)
and treated both levels (.10,.9). In extrap both marginals .5, Q rows
(.01,.30),(.05,.01), P=.9 except .002 for treated W=1. One expected focal
responder there. Expect empty extrap to drive a large gain over slope and
empty ref_p2 to fail. Report both separately. Truth by §2 enumeration.
Logistic g main effects, Q and P with interactions, in sample unless multi.
Internal controls only. No external comparator identified.

Both targets overall in ordinary, few, ref_p2 and extrap, also restored
in the last three, require exact two-sided 99% binomial lower endpoint
>=.92. At actual count n need binom.isf(.005,n,.92)+1 hits, 756/800,
3724/4000 or 11117/12000. Any empty required subset fails. Independent
controls slope (few PAR), rev1 (ref_p2 PAF) and extrap_slope (extrap PAF)
must each fail both overall and restored on that target. Other control
target descriptive. Record hide by independent legacy loop per target,
sqrt(V+rev1 addition)>1.1 sqrt(V+slope addition) after leverage for these
one-repeat cells (inference/influence.py:2975). Matched BASE on 180 smoke
rows. Keep warnings, SE, counts, tails, lengths and coverage by hide and
focal responses empty, zeros, ones, mixed. Include shown separately.

Multi uses indicators, W probabilities .5,.25,.25, few on both nonzero
levels, five stacked folds once. Compare depth-three tree Q with logistic.
Old numeric W misspecifies response. Prior PAR screens with unchanged rule
gave 266/300, shown 247/278 and mixed 144/178. Indicators tree 268/300,
restored 21/22, logistic 273/300, restored 34/37. Expect tree shortfall
especially mixed and partial logistic improvement. Compare Q error. Overall
descriptive. Stop only on restored below .90 or empty per target per multi.

4000 fits per cell except 12000 each few, ref_p2 and extrap. design()
integrates random denominators. At .95 coverage and .15 restoration,
conditional pass probability .99498, multi at .08 restoration .99987.
Assume controls .91/.894/.65 overall and .65/.46/.05 restored at .15
restoration. Family success >=.9693 by union bound for a working rule
under those assumptions. Require complete finite output, identical points,
nondecreasing SE. Keep every red, investigate implementation, nuisances
and agreement, escalate unresolved failures. No extensions or retuning.
Google only, runner-brief-tilt.md. Ten smoke fits per cell in script order
took 1.678,1.218,1.328,1.228,1.193,2.295,2.594,1.399,1.373 CPU seconds.
60000 fits project 2.466 CPU-hours. Synthetic merge only. No registered draw.

## 6. Assessment
No plot, key or tipping change. Future checks include MissingnessTilt.plot
(sensitivity/_objects.py:575) and use_ci tipping grid (missingness.py:2046).

## 7. Communication
Keep Missing limits. Any future restoration must explain possible widening,
loss of this notice and mixed-response misses in the PR, user guide,
technical reference and missingness_tilt docstring (missingness.py:545-548).

## 8. Order
No label work. X413 meets the sensitivity reader (plan:253), preserve input
cautions and licences per cautions.md. Prior branch checks X385 b3db01331,
X396 b825d47a0 and X413 be5b42774 do not change this arithmetic. No release
without owner decision and renewed independent review.

## 9. Owner choice
Park joint restoration. Prefer considering PAR alone, leaving PAF withheld
where BASE withholds. In ref_p2 that would return 387 PAR intervals with
385 hits and leave 386 PAF intervals absent. PAR alone still needs review
and a matching declaration. No threshold, label or mixed-cut workaround.
