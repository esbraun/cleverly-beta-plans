# X387 A wider interval for a binary rule mean
Rev 1, 2027-01-01

## 0. Sources read
At ce2f794c437d5161e86fa11613e6a4a1d5b3ec0d under src/cleverly,
E = longitudinal/estimator.py, S = longitudinal/sequential.py,
T = estimators/tmle.py, I = inference/influence.py, H = inference/_hidden.py,
R = inference/results.py. Anchors below identify the equations and readers.
CLAUDE.md:32, docs/architecture-invariants.md:33 and docs/roadmap.md:229
require independent checks. No external theorem needed.
At plans 8a9c84e84 use scope.md, X385/plan.md:357-408 and its rev2 price.py
and binary.py for designs, X413/mapping.md:50,77 for reporting. X396/plan.md
is absent after closure. Its pair code is in BASE (b825d47a0, H:720).
Follow guide/science, early-challenge, cautions and studies.

## 1. Scope
Ordinary priority. Restore only a currently withheld binary endpoint mean
of a known deterministic rule, point TMLE or iterated LTMLE, one or two
binary decisions. Preserve every number already shown and every other veto.
Seven zero followers leave .416767 experimental with constant_node_plugin,
no SE, interval or test and a warning naming level 1. The difference
-.001927 already has limits [-.014519,.010023]. No new option or label.

## 2. Theory and rule
0. For m independent units h=1-(alpha/2)^(1/m) by inversion of
(1-p)^m. Maximize p(1-p) on [0,h] at min(h,.5) by differentiation.
At m=1 and .05 this gives .25 versus .024375. S:5578-5609 already caps
carriers with mass. In the massless or no-carrier fallback only, use the
same cap in the loading instead of binomial, retaining its other factors.
Keep decision, reported h and unseen-history checks unchanged
(inference/node_variance.py:69,390). At a limit this is diagnostic
(longitudinal/hazard.py:6200). No enlargement of eligibility there.

1. For the new exception require exactly one hit, at the last visit,
in a varying final score set. For its mask M let c be final_score divided
by sum of population weights. Set B=sum_M |c|. At one visit raise B to
at least the weighted mean policy probability of the hit level over ALL
rows. With z=normal quantile at 1-alpha/2, add
A=max((B/z)^2, sum_M c^2/4) to ordinary IC variance without credit.
Use scaled norms and stable sums. Require positive finite z,B,A,V+A.
Keep ordinary estimate, alpha, logit limits and inversion using sqrt(V+A).
Fix A at fit alpha throughout inversion. No promise of exact coverage.

For any risks the conditional variance of a frozen linear sum of
independent binary outcomes is sum c_i^2 p_i(1-p_i), bounded on M by
the second term. Changing any hidden probabilities within [0,1] moves
that sum's expectation by at most sum_M |c| by triangle inequality.
At one decision the empirical intervention mass also bounds the change
of the standardized prediction if only that level changes. This protects
against a fitted treatment chance that is too high. Neither argument
bounds refitting error, two-visit population bias or logit endpoints.
H:226-283,627-697 charges each cut at most B/z in SD units for this
single arm since h<=1. X385 still uses net coefficients and its own cuts
for a pair. No marginal charge transfers. The fitted means and their
subtraction belong to their respective intervals, a common feasible
point even at exact cancellation. No claim of simultaneous coverage
or that subtracting marginal limits reproduces the difference.

3. Require X385 private ordinary estimate supplying inference, same
name, psi, IC, variance, alpha, scale level, bounds (0,1), binomial,
interior finite psi, range_logit, normal reference, no component,
transform, node, policy variance, alternate covariance or prior addition.
Use T:12518-12573 eligible_hits on a known Rule, or E:7236-7306
screen_levels on a fixed or known dynamic plan, no survival, held,
continuous, natural, learned, tilt, MTP, stochastic, pooled projections,
MSM, response transform or fold averaging. Allow pooled cross-fitting,
fixed nonnegative weights, censoring and one split only. Exclude clusters
(including singletons), estimated weights, repeats, replicate designs,
refit columns and jackknife. Cluster residuals may share a fate and X385
stores no verified single score there. Preserve ordinary limit,
unseen-history and convergence decisions. No rescue of a whole arm.
4. Continuous costs stay withheld since their missing size is unbounded.
For ineligible hits keep the status and say "A treatment level has one
outcome value. This fit has no bound for the missing variation. Check
the follower counts." No new fit refusal.

For fixed baseline weights w target E[w Q1]/E[w]. With consistency,
sequential exchangeability including observation and positivity, iterate
conditional expectation at plan actions among observed followers from
Q(T+1)=Y. For each conditional law derivative subtract its conditional
mean and multiply by the prefix follower indicator divided by cumulative
treatment and observation chance Gt to change from observed to plan law.
The baseline derivative centers Q1. Thus IC=w/E[w] times
(Q1-psi + sum_t I_t/Gt (Q(t+1)-Qt)). Same targeted residual equations.
Indeed with fitted Q,G, condition each residual on history. The next-Q
error enters with Gt/Ghat_t and its negative at the next step with
G(t+1)/Ghat_(t+1). Including baseline gives the drift
sum_t E_plan[w/E[w] (Gprev/Ghat_prev)(1-gt/ghat_t)(Qhat_t-Qt)]
for one-step conditional chances g, initial ratio 1. No reduced index
or linear remainder. Require usual negligible score and empirical
process errors, product errors o(n^-1/2), bounded ratios, finite
second moments, consistent IC variance and positive limiting variance.
At fixed positive probabilities of both follower outcomes, absence
probability <=sum_y (1-P(follower,level,y))^n. For a true constant,
or even arbitrary selection, every restored interval contains the
ordinary private interval by monotonicity of inverse logit. Hence its
unconditional miss event on restored draws is contained in ordinary
misses. No conditional or shrinking-risk theorem. Added SE measures
protection and can stay large even as n grows.

## 2a. Early challenge
1. check.py oracle integrates 464 configurations conditional on four
equal outcomes. Truth 54/2424. Weights are half times independent
Bin(2376,.0175) and Bin(24,.0175) masses. Retained .999234.
Count omitted mass as misses. Against .95 the ordinary .62196 needs
.32804. Correcting psi by (.5-u)24/2424 with identical vetoes reaches
.96597. Full X385 cuts plus quarter ceiling only .91087. Known mass
24/2424 and fitted rule both .98442. Mean widths .01158 to .02437.
2. Tests below cover direct fits, replay, folds, saved copies, pairs,
weights and vetoes. Repeats and cluster refits remain closed. Empty
levels lack hits. No change for other engines, bands or bootstraps.
3. Hardest cases are four followers above, six weights of 30 (41/70
to 70/70) and a wrong propensity (35/48 to 48/48). See section 5.
4. Stop for any lost interval, changed pair, unpaid hit, failed hard
coverage or unresolved defect. No tuning on study keys.

## 3. Code
At H:627 reuse _full_levels(r,r,alpha,(1,0),(1,1)), requiring one
group equal to the final positive-weight nonzero score mask intersected
with the constant received level. Reconstruct visit and level from
arrays, never parse warnings. Reject inconsistent records, nonfinite
inputs or outputs and mismatched rows. Use H:90 for policy mass,
T:12564 or S:5293,5488 and E:7290 for coefficients. No second weighting.
After pair assembly at T:13532 and E:7344 replace eligible public means
only. Carry _before_level, _level_records, _level_hits and _level_loss
(original refusal). Add a private mean branch in I:3229 before pairs,
recompute on replacement, fail closed on mismatch, set _hidden=_added=A
(I:3395,3953,4054,4616). Preserve raw variance and ordinary diagnostic
via _before_level. Revalidate marked means on same-version load
(estimators/serialize.py:195). No migration.
Use original withheld copies as inputs to all derived operations,
including later subtraction, reversal, ratios and bands (I:3036,
R:291,1474,2713, inference/multiplier.py:1525, E:12874). Keep fitted
pair components as assembled. Apply identical gates on replay E:17198
and fit E:12693. Never enable inside E:9346,9494,12726,10630.
Update T:13648 and E:8199 warnings to distinguish restored names.
Keep BASE support and warnings pending X413 (d78172a38, 4faa773c8).
Meet thin_data/few_events with count zero, visit and level, once.
"0 events or 0 non-events here. The widened interval can still miss.
Check follower counts and overlap." Preserve other readings.

## 4. Tests
Pin repro.py, attack.py and edges.py witnesses. Verify zero-score and
zero-weight exclusion by flipping those outcomes. Reverse rows, multiply
weights by 100 and complement Y (.372029-.462919 becomes .537081-.627971).
One weight 40 gives .286744-.506999. Force coefficients .03,.04 and
policy mass .08, expect max((.08/z)^2,.000625), also test alpha=.001
with mass .07 to activate the quarter term. Delete one coefficient,
square the weights twice, omit policy mass and remove the m=1 cap as
negative controls. Test m=5,6, shared clusters and zero carriers.
Enumerate binary histories with g=.4, fitted .5, Q error .1 for drift
+.02, reverse sign and test a second visit with preceding ratio .8.
Assert no rescue for empty, all-zero, cost times 100, failed solve,
truncation veto, missing record, repeated splits, cluster jackknife,
replicates and stale copies. Check five folds, bound replay, save/load,
frame, summary, test inversion and identical pair outputs before and
after later subtraction, ratio, bootstrap and band requests.

## 5. Studies
attack.py, conditional on nonempty constant treated followers. BASE
showed zero of these. Old = BASE private ci before the level veto.
Columns are flags/draws, old hits, new hits/shown, mean widths.
Law order follows scope then duplicated triples, six fixed heavy
followers of risk .5, five folds and a .015 treatment chance above .85
with risk .5 there and misspecified smooth fits.

    130/300 126 130/130 .0983 .2285
    134/300 125 132/134 .0635 .0762
    287/300 271 277/287 .0782 .0900
    107/300 101 107/107 .0726 .1264
     31/300  25   31/31 .0739 .9655
    .125 exact four followers, see 2a
     97/100  93    0/0  .0784 absent
    70/5000  41   70/70 .1339 .4777
     97/100  94   94/97 .0783 .0912
     48/100  35   48/48 .0701 .3025

Exact ordinary trigger shares .449,.449,.960,.368,.090 by inclusion
and exclusion (repro.py). Exploratory only. No estimate of usage mix.

count.py reads 253 records, 52 with regime mean summaries, all missing
detail including replicates.parquet or property rows. X385 replay_gates
has 143/143 zero flags across seven closest studies, including weighted
and categorical variants. Its 90 positive entries span 15 studies on
other routes including bands. Historical evidence only. Zero confirmed
moves, total unknown. Before merge check full stored masks including
property-only cells and massless fallback diagnostics. Under
docs/development/method-benchmarking.md:680 no demonstrated fix or
invalidated verdict, hence no rerun now. Record numerical moves in
recorded-before.md. Block on uncertain gates pending paired assessment.

Register level_means per runner-brief-level.md. study.py cells 0-2
ordinary n=2000, rule share .02, random treatment .4, constant risk .4,
point logistic, longitudinal linear and five-fold adaptive stump.
Report held-out prediction error against .4 for adaptive fits at build.
Cells 3-4 conditional scope law three n=1000 point and five-fold
longitudinal. Cells 5-6 conditional hard n=5656 and independent control
deleting the allowance. No matching comparator identified for this
addition. Independent checks above. Fixed sizes, no rate claim.
At nominal calibration approximate log SE ratio by N(0,1/(2R)) from
normal sample variance. At R=2800 pass probability .99141 for 99%
bootstrap limits inside [.93,1.07], exact coverage band [.92,.98]
passes .999959. Three cells by union bound >=.9741 rounded (.9258
at 2400, below .95). At R=4000 exact lower coverage limit >.92 passes
.99999993 at .95 for each stress cell. Control upper <.92 has power
>.999999 at .63. Joint design estimate >.974. These assume successful
fits. Stop on losses. Pilot before declaration, extend and diagnose
any plug-in pass probability below .90. No registered draws here.
Eight timing fits per cell project .517 CPU-hours. Budget one.
Diagnose every red. Only defect-free rows with 99% SE interval containing
1 and coverage upper >=.95 may go to reporting with roadmap owner.
Otherwise block, repair and redeclare. No changed gates or extra draws.

## 6. Plots and assessment
No new class, method, engine, estimand, key or option. Existing marginal
plots and validation must read ci and SE from restored objects, test
against frame. Keep joint, refutation and sensitivity algebra on BASE
inputs. No KINDS or result matrix addition.

## 7. Docs
Update docs/technical-reference/inference.md:373,698, longitudinal-tmle.md:1969,
evidence.md, new method-evidence/level-means.md and docs/roadmap.md:2820
F41 scope. No X387 entry there. Show width cost and user responsibility
for learner checks with validation tools. Include release note.

## 8. Order
Independent challenge first. Build after X385 merges, reconcile X413,
test X396 pairs, review design and finished code independently before
Google. Register outcomes and check affected gates before release.

## 9. Open questions
Accept near-unit widths? Yes, show the actual uncertainty allowance.
Extend to clusters or survival? Keep existing treatment pending a
separate derivation. Do not infer conditional validity from this screen.
