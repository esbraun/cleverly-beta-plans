# X387 A wider interval for a binary rule mean
Rev 2, 2027-01-01

## 0. Sources read
At ce2f794c437d5161e86fa11613e6a4a1d5b3ec0d under src/cleverly,
E = longitudinal/estimator.py, S = longitudinal/sequential.py,
T = estimators/tmle.py, I = inference/influence.py, H = inference/_hidden.py,
R = inference/results.py. Anchors below identify the equations and readers. CLAUDE.md:32,
docs/architecture-invariants.md:33 and docs/roadmap.md:229 require independent checks. No
external theorem needed. At plans 8a9c84e84 use scope.md, the X385 plan (lines 357-408) and its rev2
price.py and binary.py for designs, X413/mapping.md:50,77 for reporting. X396/plan.md is
absent after closure. Its pair code is in BASE (b825d47a0, H:720). Follow guide/science,
early-challenge, cautions and studies. At plans 8b3e6ca0d read independent-plan-review.md and
all accompanying scripts. Adopt M1 and M2 in 2-4, M3 in 5 and minors 1-4 in 7,4,8,9
respectively.

## 1. Scope
Ordinary priority. Restore only a currently withheld binary endpoint mean of a known
deterministic rule, point TMLE or iterated LTMLE, one or two binary decisions. Preserve
existing intervals and all other vetoes. Seven zero followers leave .416767 experimental with
constant_node_plugin, no SE, interval or test and a warning naming level 1. The difference
-.001927 already has limits [-.014519,.010023]. No new option or label. Event curves where
everyone at a level had the event are outside X387. X431 owns them. The review section 4
reports only .78 coverage among 18 hidden rare_mid draws after adding a last-level limit.
Earlier visits need a separate argument.

## 2. Theory and rule
0. For m independent units h=1-(alpha/2)^(1/m) by inversion of (1-p)^m. Maximize p(1-p) on
[0,h] at min(h,.5) by differentiation. At m=1 and .05 this gives .25 versus .024375.
S:5578-5609 already caps carriers with mass. In the massless or no-carrier fallback only, use
the same cap in the loading instead of binomial, retaining its other factors. Keep decision,
reported h and unseen-history checks unchanged (inference/node_variance.py:69,390). At a limit
this is diagnostic (longitudinal/hazard.py:6200). No enlargement of eligibility there.

1. Require exactly one hit, at the final visit of a varying endpoint score. For its m
positive-weight scored followers set x_i=|final_score_i|/sum w. Let a=fit alpha,
L=log(2)-log(a), h=-expm1(-L/m), z=normal isf(a/2). Use D=max(worst(x),P h), SE=sqrt(V)+D/z
for private ordinary IC variance V. Store A=(D/z)(2 sqrt(V)+D/z) as _hidden=_added. No quarter
term here. Require finite V>=0, finite positive x,z,P,D,A, V+A and finite ordered limits. Keep
the range-logit map and test.

Conditional on pre-outcome histories and observation, let p_i be risk of the unseen value (one
after all zeros, zero after all ones). For independent people the indicated constant result
has probability prod(1-p_i). For a fixed side, outside the set prod>=a/2 this particular
result therefore occurs with probability below a/2. On that set the largest weighted missing
expectation is the following exact maximum. Put u_i=-log(1-p_i). Maximize sum x_i(1-exp(-u_i))
with u>=0, sum u<=L. All budget is used by monotonicity. Marginal gain x_i exp(-u_i) must
equal lambda on positive allocations and be <=lambda elsewhere, else transfer budget to
improve. Concavity makes the tangent upper bound at such a point attainable there, proving
optimality. Sort x descending. For k=1..m let t_k=(sum_{i<=k} log x_i-L)/k. Choose largest k
with t_k<=log x_k. The next log weight is then below t_k if present, so log lambda=t_k solves
the budget exactly. worst=sum x_i*(-expm1(min(0,t_k-log x_i))). Use stable prefix sums.
Equivalently p_i=max(0,1-lambda/x_i). Equal weights give sum(x) h. Count each person once
across folds.

P is the empirical plan mass of that same level immediately before final treatment. Sum w_i
R_i 1{plan at T gives hit level} over all reachable histories divided by sum of ALL w. R=1 at
T=1. At T=2 use the actual first-step clever covariate, zero off followers observed through
visit one, else reciprocal bounded cumulative probability of their treatment AND retention. No
final treatment or retention factor. Use the larger of two allowances for the same hidden
contribution. For P h assume the plan-weighted mean missing risk including unscored people is
no greater than the unweighted scored mean (common risk suffices). AM-GM gives mean p<=h. A
wrong last propensity can shrink the score mass while leaving P intact. Wrong earlier chances
or risk concentrated among nonfollowers can defeat this interpretation. For example 100 zeros
with x=.001 and P=.5 give D=.01811 but .4 mass of unscored people at risk .5 alone contributes
.2.

If a fixed probability-scale shift is bounded by D and remaining noise by z sqrt(V), their sum
can reach D+z sqrt(V) with matching signs. Quadrature is smaller for positive terms. For one
prespecified level and side, with a valid noise bound failing at rate a, union gives at most
a+a/2 for noise failure or that side's excluded constant result. Both sides together cost up
to another a, before selection across levels. This is not a 95% conditional guarantee.
Outcome-dependent masks, refitting, nuisance bias and nonlinear logit endpoints are outside
that argument. In particular a constant subset need not force a pooled regression to its
boundary. The coverage argument below uses containment. The allowance is a shift expressed in
SE units.

X385 uses the same mask but charges net coefficients on its own cuts. No transfer. The two
fitted means and their subtraction form a common feasible point in their intervals, including
at exact cancellation. No simultaneous claim or equality with subtracted marginal limits.

3. Require X385 private ordinary estimate supplying inference, same name, psi, IC, variance,
alpha, scale level, bounds (0,1), binomial, interior finite psi, range_logit, normal
reference, no component, transform, node, policy variance, alternate covariance or prior
addition. Use T:12518-12573 eligible_hits on a known Rule, or E:7236-7306 screen_levels on a
fixed or known dynamic plan, no survival, held, continuous, natural, learned, tilt, MTP,
stochastic, pooled projections, MSM, response transform or fold averaging. Allow pooled
cross-fitting, fixed nonnegative weights, censoring and one split only. Exclude clusters
(including singletons), estimated weights, repeats, replicate designs, refit columns and
jackknife. Cluster residuals may share a fate and X385 stores no verified single score there.
Preserve ordinary limit, unseen-history and convergence decisions. No rescue of a whole arm.
4. Continuous costs stay withheld since their missing size is unbounded. For ineligible hits
keep the status and say "A treatment level has one outcome value. This fit has no bound for
the missing variation. Check the follower counts." No new fit refusal.

For fixed baseline weights w target E[w Q1]/E[w]. With consistency, sequential exchangeability
including observation and positivity, iterate conditional expectation at plan actions among
observed followers from Q(T+1)=Y. For each conditional law derivative subtract its conditional
mean and multiply by the prefix follower indicator divided by cumulative treatment and
observation chance Gt to change from observed to plan law. The baseline derivative centers Q1.
Thus IC=w/E[w] times (Q1-psi + sum_t I_t/Gt (Q(t+1)-Qt)). Same targeted residual equations.
Indeed with fitted Q,G, condition each residual on history. The next-Q error enters with
Gt/Ghat_t and its negative at the next step with G(t+1)/Ghat_(t+1). Including baseline gives
the drift sum_t E_plan[w/E[w] (Gprev/Ghat_prev)(1-gt/ghat_t)(Qhat_t-Qt)] for one-step
conditional chances g, initial ratio 1. No reduced index or linear remainder. Require usual
negligible score and empirical process errors, product errors o(n^-1/2), bounded ratios,
finite second moments, consistent IC variance and positive limiting variance. At fixed
positive probabilities of both follower outcomes on the design mask, absence probability
<=sum_y (1-P(follower,level,y))^n. For a true constant, or even arbitrary selection, every
restored interval contains the ordinary private interval by monotonicity of inverse logit.
Hence its unconditional miss event on restored draws is contained in ordinary misses. No
conditional or shrinking-risk theorem. For fixed positive stratum probability m grows linearly
and h=O(1/m). Since sum p_i<=L, worst<=L max x_i, hence D=O(1/n) with bounded weights and
ratios.

## 2a. Early challenge
1. Integrate the four-follower law conditional on equality. Truth 54/2424. Two
equal-probability endpoints times Bin(2376,.0175) counts 18-75 and Bin(24,.0175) counts 0-3
give .999234 mass. Count rest as misses. Need .32804 above ordinary .62196 for .95. Correcting
psi by (.5-u)24/2424 with the same vetoes gives .96597 (check.py). Rerunning review oracle.py
gives rev 1 .98442 and score limit .99173, widths .01158 ordinary to .02476 with the limit.
Adding P cannot reduce this.
2. Direct fits and replay use section 3. Section 4 covers folds, weights, saved results,
contrasts and vetoes. Empty cells lack hits. Keep repeats, cluster refits, other engines,
bands and bootstrap inference unchanged.
3. Reran review large.py and attack2.py functions serially. At n=10000 82 hits, mean width
.96544 to .01686. At two visits wrong last chance, 130 hits, ordinary and rev 1 cover 113,
score limit 119, with P 130. Six heavy rows give 41/70 ordinary and 70/70 revised (section 5).
4. Stop for lost inference, changed pairs, failed gates or unresolved defects.

## 3. Code
At H:627 reuse _full_levels(r,r,alpha,(1,0),(1,1)), requiring one group equal to the final
positive-weight nonzero score mask intersected with the constant received level. Reconstruct
visit and level from arrays, never parse warnings. Reject inconsistent records, nonfinite
inputs or outputs and mismatched rows. Use H:90 for policy mass, T:12564 or S:5293,5488 and
E:7290 for coefficients. No second weighting. Use r.population.weights and
r._policy(T-1)[:,level] (E:6665,6787). At E:7290 freeze the preceding step.clever on last
step.at_risk, zero elsewhere, for two visits only. Select steps by time. S:539-559,4661, 4220
and longitudinal/data.py:4931-4957 give bounded product, weighting and masks. As at S:5472
exclude censored histories before reading plan columns. Store immutable prefix alongside mean
only, check shape and alignment on reuse. No clipping P or renormalizing over survivors. After
pair assembly at T:13532 and E:7344 replace eligible public means only. Carry _before_level,
_level_records, _level_hits and _level_loss (original refusal). Add a private mean branch in
I:3229 before pairs, recompute on replacement, fail closed on mismatch, set _hidden=_added=A
(I:3395,3953,4054,4616). Preserve raw variance and ordinary diagnostic via _before_level.
Revalidate marked means on same-version load (estimators/serialize.py:195). No migration. Use
original withheld copies as inputs to all derived operations, including later subtraction,
reversal, ratios and bands (I:3036, R:291,1474,2713, inference/multiplier.py:1525, E:12874).
Keep fitted pair components as assembled. Apply identical gates on replay E:17198 and fit
E:12693. Never enable inside E:9346,9494,12726,10630. Update T:13648 and E:8199 warnings to
distinguish restored names. Keep BASE support and warnings pending X413 (d78172a38,
4faa773c8). Meet thin_data/few_events with count zero, visit and level, once. "0 events or 0
non-events here. The widened interval can still miss. Check follower counts and overlap."
Preserve other readings.

## 4. Tests
Use limit.trial on repro.py and edges.py. Reverse rows and rescale weights by 100. Limits
.368968-.466183 mirror to .533817-.631032. P=.023, m=7, D=.00942118 even with appended
zero-weight opposite row. Weight 40 gives .260433-.540031 and D=.07505764. Flip off-score
outcomes with nuisances frozen. For .03,.04 at .05 worst=.05904555 and P=.08 gives
D=.06735089. At .001 with P=.07 worst wins at .06845081. For .19,.0001 only first active,
worst=.18525. Check permutation and ties. limit.py one follower gives .005857-.070919 and
mirror .929081-.994143. Five folds, weight 27, eight followers give D=.065007. Mutate sum to
quadrature (restored SE must be .02487648), set h=1 (1992 followers must give D=.00092673),
drop P at visit two (censored example P=.132638, upper .522811 falls to .387990 below .415).
Mutate earlier retention, delete a coefficient, double weight and remove cap at m=1. Check
m=5,6, shared clusters and no carriers. Use 1e-6 absolute for printed limits. Enumerate binary
histories with g=.4, fitted .5, Q error .1 for drift +.02, reverse sign and test a second
visit with preceding ratio .8. Assert no rescue for empty, all-zero, cost times 100, failed
solve, truncation veto, missing record, repeated splits, cluster jackknife, replicates and
stale copies. Check five folds, bound replay, save/load, frame, summary, test inversion and
identical pair outputs before and after later subtraction, ratio, bootstrap and band requests.

## 5. Studies
Replayed attack.sample replacing assess by trial(e)[0:4:3] where assess succeeds. Given
constant treated followers, BASE showed none. Scope order then duplicate triples, six weights
30, five folds and wrong propensity. Flags/draws, private ordinary hits, revised hits/shown,
mean ordinary and revised widths. Four followers in 2a.

    130/300 126 129/130 .0983 .1433
    134/300 125 133/134 .0635 .0803
    287/300 271 277/287 .0782 .0945
    107/300 101 106/107 .0726 .0909
     31/300  25   31/31 .0739 .1244
     97/100  93    0/0  .0784 absent
    70/5000  41   70/70 .1339 .3406
     97/100  94   95/97 .0783 .0947
     48/100  35   48/48 .0701 .3281

Exact ordinary trigger shares .449,.449,.960,.368,.090 by inclusion and exclusion (repro.py).
Exploratory only. No estimate of usage mix.

count.py reads 253 records, 52 with regime mean summaries, all missing detail including
replicates.parquet or property rows. X385 replay_gates has 143/143 zero flags across seven
closest studies, including weighted and categorical variants. Its 90 positive entries span 15
studies on other routes including bands. Historical evidence only. Zero confirmed moves, total
unknown. Before merge check full stored masks including property-only cells and massless
fallback diagnostics. Under docs/development/method-benchmarking.md:680 no demonstrated fix or
invalidated verdict, hence no rerun now. Record numerical moves in recorded-before.md. Block
on uncertain gates pending paired assessment.

Register level_means after design review. study.py uses equal-length keys
[root,cell,index,1,9], roots 38762012 timing and 38762013 reserved. Independent rows across
replications. Store ordinary coverage and length beside the new reading on every hit.
Condition on the data event only, before fitting. Require a restored mean and agreement with
limit.py, fail on any missing fit or mismatch. No replacement keys.

Cells 1-6 in order, R=2000 each except 4000 for 3. Unless specified use one-fold LTMLE, linear
outcome and logistic treatment regressions.
1-2. Scope law three (n=1000, truth .3921), point logistic then pooled five-fold longitudinal.
Draw until treated followers are nonempty and constant. Evaluate against the original truth on
those selected draws.
3. Half treated (n=400, truth .115), same conditioning. Require mean length <=2.5 times
ordinary to reject the full mass and vacuous limits.
4. Two visits n=1000, A and L fair coins, B chance .03 above W=.85, .4 elsewhere. Risk .5 for
B=1 above cutoff, .4 otherwise. Set A=1, B=1 above cutoff only. Truth .415. Condition on
constant nonempty treated followers at visit two. Linear logistic fit misses the step.
5. Replace six rows of law three by W=.999,A=1,w=30,risk=.5, truth (994*.3921+90)/1174. Given
six equal outcomes draw one fair bit for all six, redraw bit AND background until all treated
followers agree. This retains the correct conditional mix of zeros and ones.
6. Four followers, section 2a. Direct fair common bit and both binomial counts without
truncation, n=5656. No matched external comparator for this shift. Use analytic checks and
mutations, no SE calibration claim.

Require two-sided exact 99% coverage lower end >.92, >=1871/2000 or >=3724/4000. At .95 power
.998224 or .99999993. Under containment X=new width-2.5 old width lies in [-1.5,1]. At E
X<=-.06 (review -.065), Hoeffding gives width failure <=exp(-2*4000*.06^2/2.5^2). Cell 3 joint
>=.990028. Independent controls R=1000 each. On 7 repeat 4 paired with P omitted. Require no
losses and >=8 rescues (one-sided sign tail <=1/256). With nesting and .04 rescue probability
versus review .085, pass P(Bin(1000,.04)>=8)>.999999999. On 8 repeat 6 requiring ordinary
upper 99% end <.92 (<=896 hits), power >.999999 at .63. Cell 0 compares 32 no-hit draws, half
each engine, n=400, both follower arms varying, risks .4/.2, half assigned by rule. Require
exact bytes of psi, IC, variance, SE, ci and p-value plus status and label equality to
pre-change worktree. Power one for any observed mismatch. Joint pass >=.98114 by union under
these design assumptions and successful fits. No guaranteed pilot rates. Timing 12 per cell,
seconds .065/.047/.065/.047/.035/.050/.065/.036/.075 including rejection. Project .229
CPU-hours including parent, budget one. No study run. Diagnose any red, stop release, repair
and redeclare on defect. Never widen gates, change laws or buy extra draws.

## 6. Plots and assessment
No new class, method, engine, estimand, key or option. Existing marginal plots and validation
must read ci and SE from restored objects, test against frame. Keep joint, refutation and
sensitivity algebra on BASE inputs. No KINDS or result matrix addition.

## 7. Docs
Update docs/technical-reference/inference.md:373,698, longitudinal-tmle.md:1969, evidence.md,
new method-evidence/level-means.md and docs/roadmap.md:2820 F41 scope. No X387 entry there.
Show width cost and user responsibility for learner checks with validation tools. Document
explicitly that the SE uses the fit alpha. Other confidence levels on that result reuse this
SE and change only the critical value. Refit at the desired alpha for its own follower limit.
Keep test inversion at fixed SE.

## 8. Order
One independent reading of this amendment. No build before X385 merges. Recheck anchors.
Separate commit for section 2 item 0 with release line "Corrected the whole-node diagnostic
spread for very few independent units." Separate mean change and release line. Reconcile X413,
test X396 pairs, review design and finished code independently before Google. Register
outcomes and check affected gates before release.

## 9. Open questions
None.
