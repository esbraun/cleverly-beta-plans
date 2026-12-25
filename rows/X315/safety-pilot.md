# X315 fresh safety pilot

**Historical only.** Superseded by [plan rev 4](plan.md). No run authority.

Rev 2, 2026-12-24

**Sizing only.** One disjoint pilot after [the mechanism reading](diagnostic-reading-review.md).
[Rev 3 §5](plan.md) governs. Neither this declaration nor the earlier development
decision authorizes acceptance. No registered seed, impact probe, replacement
evidence, support claim, learner decision, comparator or library PR here. All
twelve owners remain. No calibration or coverage verdict at pilot size.

Plans basis c14aef1143b4. Library references under `tests/studies/` at
fb2d39d7d9ed use `sparse_arm_support.py` (S), its `_laws.py` and `_inputs.json`
companions and `cluster_mass_concentration_laws.py` (D2). Also read the
[X313 declaration](../X313/sas/declaration.md) and S at d20a01a1bec for
`safety`, `label_exact`, `derived`, `uncal_reading` and its inputs. These
are source references. Before queueing, record one clean pushed library head
with the production rule, driver, design test and actual X313 disposition,
plus the plans declaration and review pins. Check the active thresholds, labels,
cluster correction, df, law code, nuisance design, probe and variance call sites
against those references. Resolve differences under review. Never compare two
different library heads. A later change to a measured path requires review of
pilot applicability before sizing.

## Independent streams and workload

Use the [diagnostic](diagnostic-design.md) five-word SeedSequence entropy
`[315202612, phase, law, i+1, purpose]`. Smoke phase 1, i=0,1 per law.
Pilot phase 3, i=0..399 per law. Reserve phase 4 unopened. No pilot reuse.
Purpose 1 for data (default_rng of the full sequence), 2 for the common fit
seed (one generated uint32), 3 for resampling (i here indexes the ordered
target within law), 4 for predictive calculations (i indexes the forecast
batch). Keep full sequences for resampling and forecasting. Check unique keys,
actual generator states and any reduced seeds within role against existing
diagnostic and study streams before use. Stop on unintended collisions.
Versions, paired controls, targets and folds of a sample share its data and fit
seeds. Do not treat these as independent draws. Preserve deterministic learner
settings. No dependence on launch order. No look at phase 4 to size the run.

| Law | Cell | n | Fits per 400 | Core seconds per fit | Pilot core seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| 11 | scale_L0.0065_noid, plus M1 | 8000 | 820 | .45 | 369 |
| 12 | scale_rigidQ | 8000 | 420 | .45 | 189 |
| 13 | scale_noise30 | 8000 | 420 | .45 | 189 |
| 14 | ladder_n4000 | 4000 | 420 | .45 | 189 |
| 15 | scale_L0.0065_id, derived uncal_scale | 8000 | 420 | .45 | 189 |
| 16 | scale_IS | 8000 | 800 | .45 | 360 |
| 17 | A3_ATT | 2000 | 800 | .72 | 576 |
| 21 | A3_0.12 | 2000 | 1200 | .17 | 204 |
| 22 | weighted ATT and ATC | 1120 | 1200 | .17 | 204 |

Total 6,500 fits and 2,469 core seconds (.686 core-h) plus 42 smoke fits,
diagnostic discrepancies, records, bootstrap, projection and checks. Budget
1.5 core-h initially including overhead, subject to smoke rates. These are
planning rates from S COST and §5, particularly uncertain for 17 and the new
guard. Use three actual fits on each 21/22 draw even on fallback. Record time
and storage by law, version and stage. Reforecast the pilot and later candidate
sizes separately, including setup, transfers, projected counts of extra checks,
summary memory and time, VM wall limit, dollar cost and waiting time. No slot
or spend has been reserved.

## Laws, truth and resolution

Use S BY_NAME, draw, fit and truth routines unchanged for 11–17 and 21,
substituting only fresh streams and the specified variance interventions.
Unit weights. Uniformly permute group membership of the high indicator v at
fixed counts, 20 rows per group. Independent standard normal W0..W5, assignments
independent conditional on v. Binary Y with logit
−.4 + .7b + .8W0 − .5W1 + .4bW3 + .3 I(A=2), b=min(A,1).
Use D2 c1 logistic g, pairwise interaction logistic Q, both max_iter=2000,
with original coding and penalties. No adaptive learner claim. Use fitted
nuisances throughout. Check the actual expanded treatment coding on arm3,
never silently replace the inherited fit with an oracle. No reduced regression
or new linear remainder enters this variance-only comparison.

* 11–13, 15, 16 have 120 high of 400 groups, g=.9 high and .0065 low.
  Law 14 has 60 high of 200, .9 and .013. Read (ate, ey1, ey0).
  Only 15 passes cl as id. Use original ten-fold unstratified cross-fitting
  on 11–15, grouping by id on 15, and in-sample fits on 16, 17, 21 and 22.
  On 12 use rigid_q, logistic on A, W0..5 and A W3 only. Omitting v does
  not omit an outcome predictor given these terms. On 13 append 30 independent
  standard normals to g only. Both are sensitivity laws, neither a negative
  control for bias. All five cross-fit laws and 16 have 36.4 expected treated
  low rows (20.43 events and 15.97 non-events), 240 high controls (120 on
  14), and 2160 high treated (1080 on 14). A typical training split has
  32.76 low treated and at least 108 expected high controls. Expect only
  3.64 low treated per validation fold and some empty cells. No fold-specific
  coverage claim. Even at the small rung Q fits across regions, g sees both
  arms and each group type. Record sparsity without redrawing.
* 17 and 21 have 30 high of 100 groups. Arm 2 probabilities .20 high and
  respectively .03, .12 low. Arms 0 and 1 split the balance. Expected counts
  (919,919,162) and (856,856,288), including 42 and 168 low arm-2 rows.
  Arm 2 has about 101 and 179 events respectively. Read both ATT contrasts
  against 0 on 17 and all five A3E targets in S order on 21 (means 0,1,2
  then ATE 1−0 and 2−0). Check all three marginals and all three pairs in
  both directions for guard selection, including the non-reference pair.
* Verify S truths by its 120-node quadrature and independent integration of
  expit of a scalar normal with mean −.4, .3, .6 and variance .89, 1.05,
  1.05 respectively. Means .416637874489, .561251786276, .620898012867.
  Subtract the first for effects, also for 17 because assignment depends
  only on v independent of W. Use full precision constants from the inputs.
* 22 draws 1120 iid rows in vector order X uniform [−1,1], Z equiprobable
  −1/+1, w equiprobable .8/1.2, all independent, then A Bernoulli with
  p=expit(1.3X), then Y Bernoulli with Q_A=expit(−.3+.6A+.45X+.2Z).
  Draw signs and weights by independent fair Bernoulli indicators with 1
  mapping to the larger value. Pass sampling weights through library
  normalization. Binary in-sample TMLE, one repeat, no id or stratification,
  reference 0, estimands (att, atc), auto bounds, pointwise 95% intervals,
  no band, unpenalized logistic g(X,Z) and Q(A,X,Z) with intercepts, main
  effects, C=infinity, lbfgs, max_iter=2000, other settings as shipped.
  Fit both with the library's weight handling. Overlap ≥.214, outcome and
  complement ≥.278, about 560 rows per arm, 333 treated and 227 control
  events. Independent weights cancel in normalized truths. Integrate
  2 E[(Q1−Q0)p] and 2 E[(Q1−Q0)(1−p)] by 120-node Gauss-Legendre
  averaging both signs and independently by adaptive integration. Both are
  .145118983202474 by reflection of X,Z. Truth alone cannot detect an
  orientation swap. Mutate the actual carrier mask on an asymmetric fixed
  witness and require failure. At true scores positive weights change
  squared-weight effective counts by 1.04²/1.2416, giving roughly 274
  marginal and 329 pooled rows (plan §5). The latter exceeds 320.
  Estimate actual eligibility and in-band mass without assuming success.

Check truth agreement to absolute 1e−10. Save per draw and training and
validation fold the observed arm, region, distinct group, outcome and carrier
counts, convergence and errors, raw and bounded g and initial Q errors
against truth (weighted RMS, by arm and region), clipping and weight ranges.
Report empty cells, failed prediction, effective counts and nuisance tails.
No learner threshold.

## Paired records and integrity stops

Guarded runs the production call unchanged. Force 20 and unrestricted 160
separately in restored, process-isolated contexts at the symbol
`tmle.variance_mechanism` the estimator reads, removing the guard keyword
and setting k_min. Check the live signature and observed calls. No change
to point fits, targets, bounds, alignment, leverage or df rules. Verify
interventions independently on smoke. Compare all mechanism arguments to
the intended baseline for every 11–15 draw (guard disabled, minimum 20),
independently refit forced 20 on both smoke keys, first 20 pilot keys per
law and every discrepancy. Require unchanged mechanisms, support, status,
refusal, centers, SE, df, endpoints and covers on these paths. Run 20 and
Guarded on every 16/17 key, plus unrestricted 160 on every 21/22 key.
Reconstruct guard selection independently on every in-sample draw per
plan §§3–4, including route, positive carriers, original weighted levels,
one-eighth screen, both bounded candidates when eligible, all references,
minimum marginal or pooled label count and separate concentration flags.
Compare pre-precedence flags and the selected arrays actually consumed.
Check 16 for a veto whenever a separated low block meets the sparse screen.
Investigate any separated low block escaping protection.

Before launch and again at aggregation require the exact B1 witness in
plan §4, two groups of 200, 20/180 treated, .4/.6 scores, balanced residual
signs. Check both marginal counts 24.6575342466 → 180, preserved sparse
labels and 20 widths under Guarded, promotion and shrinkage under bypass.
This deterministic mutation has power one against deleting the veto.
Also require fixtures rejecting an unrelated-arm-only change, mere block
renumbering, unchanged consumed weights, masked flag crossing, missed
control, missing pair, zero denominator, changed center and a swapped
discordance direction. Require all checks in code, including smoke coverage
of each route and exact reaggregation of keyed records. Smoke need not
hit a rare stochastic branch. Pin both branches by fixed witnesses.

Retain each draw, version, target, truth, center, status and refusal reason,
support and cover flags, raw and shipped intervals, correction, shift,
SE, effective df, critical, width, label and factor counts, concentration,
guard reasons, membership and consumed-weight changes by component, branch,
nuisance and error records. Compare discrete fields and threshold decisions
exactly. Continuous between-fit tolerance 1e−10 absolute plus 1e−9 relative.
Require S pin checks and **exact** shipped endpoint parity with its correction
replay (matching missingness, max absolute difference zero). Check S safety
on raw inference with finite label and factor counts. Under X313 use
label count below floor OR concentration (active count floor 2), with the
actual saved flag on weighted rows. Below either threshold require sparse
or a status outranking sparse, otherwise forbid sparse. Also compare clustered
labels to independent expected_label on every applicable 15 fit (raw
inference, finite reference, no outranking status). Show masks, exclusions
and mismatches. Before X313 retain active S parity and safety, record both
label rules and reconcile any mismatch before proceeding. No proxy for
the actual clustered correction on the final head.

Tabulate both directions of every status and support transition, including
concordant sparse, on all planned keys, 20 versus Guarded and separately
20 versus unrestricted where fitted. Show above and below floor, [F,2F),
[F,4F/3), carrier-only and pooled counts, interval changes and paired
covers. F=20 for these cross-fit targets and 160 in sample. S supported
means supplies_inference and status unequal to sparse_arm_plugin. A finite
plugin interval by itself does not suffice. Cover uses inclusive endpoints.
Report fractions against planned R and S's successful-fit summaries
separately. Keep errors even when S would exclude them, including its
>.005 error-share flag. Missing keys, failed fits, unaccounted nonfinite
values, broken controls, changed targeted values, parity or guard failures,
or either direction of change in support, refusal or status between 20 and
Guarded block progression for diagnosis. Explicit concordant unsupported
results are retained. Unrestricted status movement is a diagnostic.
Never replace a key. Empty reporting sets read unavailable and have no
success probability. Empty required sets block sizing.

## Quantities for a later, separately reviewed decision

Compute the following ingredients in the pilot. The numerical acceptance
bars below define the projections only. Draw once per law and preserve
paired dependence across versions and targets.

* 11–15 read EY1 and ATE separately. Require ≥.95 supported of planned R
  per gated target. Report EY0. For supported n and k covers require the
  two-sided 99% Clopper–Pearson lower limit ≥.92 and S se_ratio lower
  percentile ≥.92. Use h=(hi−lo)/(2 t_df(.975)), normal for infinite df,
  mean(h)/sample SD(psi), ddof=1. Preserve S's 2,000 multinomial bootstrap
  resamples of supported draws and .005/.995 nanquantiles, fresh seed per
  reading. Report invalid resamples. Undefined ratios or intervals fail.
* 11 refits S M1_identity (ate, ey1), calibration_control("M1") disabling
  TMLE._calibrates_variance, on all 400 paired keys, later first 2,000.
  Require evidence the fit actually bypassed calibration and retained its
  centers. S paired_width joins successful finite h pairs by key and takes
  mean(h_M1)/mean(h_shipped), each using its own critical. 15 uses
  X313 uncal_scale on all 400, later first 6,000. Use derived uncal endpoints
  at the shipped midpoint with half-width divided by sqrt(shift), retaining
  correction and df. With u=uncal span/shipped span use sum(h u)/sum(h)
  on finite h,u pairs, as in uncal_reading. Verify shift against the raw
  variance and reject a no-op. Each control must reach ≤.95 on **each**
  target. Show paired counts and missingness. Also show supported and joint
  support readings without substituting them for the finite-pair controls.
* 16 and 17 report only, later R=2,000 each. Preserve the ATT limitation
  and possible zero support on 16 EY1 and ATE. No promotion of reporting
  claims. Original-key invalidation work has its own design.
* 21 all five A3E and 22 both conditional targets require the same exact
  coverage lower end ≥.92 for **each** version 20 and Guarded on all
  supported fits. Also freeze four target-specific subsets before reading
  covers. For 21 use ey[2.0] and ate[2.0 vs 0.0], for 22 ATT and ATC.
  Require common support, baseline label count in [160,320), actual
  Guarded selection of 160, changed membership on a consumed component
  and movement beyond continuous tolerance of at least one consumed
  positive-weight inverse or odds weight. Membership is the set of original
  positive-weight carrier row ids sharing each such row's terminal level.
  For ATE take the union across signed marginal components for each change
  test. EY2 reads only arm 2. ATT reads control odds carriers, ATC treated
  odds carriers, never flat rows. Use pooled label K for the conditional
  band and report carrier K separately. No selection by width or cover.
  Show the narrower [160,640/3) subset too.
* Each changed subset must reach m≥max(3600,ceil(.20 R)). On the identical
  m draws require both exact coverage lower ends ≥.92 and (L−G)/m≤.005,
  L counting 20-only covers and G Guarded-only covers. Report all four
  cover cells and paired uncertainty on each reading (SE of the signed
  difference from its sample variance, and conservative 99% interval by
  subtracting opposite endpoints of simultaneous Bonferroni 99.5% exact
  intervals for the two discordance probabilities). The loss stop is
  operational. It does not prove .005 noninferiority.

## Planning checks and predictive calculation

The pilot has no stochastic pass gate. At 400, the maximum binomial SE is
.025, .0109 at .95. At true changed share .30 expect 120 observations
per changed target and P(m≥100)=.98838 by binomial summation (joint ≥.9535
by union bound). At .002 per discordance direction, P(no such event in
120)=.786. Zero discordances cannot certify the stop. For true .95 cover
and n=400 even the single coverage clause passes only .3771. The pilot
can identify an infeasible forecast and cannot certify safety.

Independently check design arithmetic. The maximum misses j satisfy
BinCDF(j,n,.08)≤.005. At n=3420,3600,5700 these are 233,246,403,
with pass .99999848,.99999934,>.99999999 under .95. Assuming log-ratio
SD .90/√n and true ratio 1, Φ(log(1/.92)√n/.90−2.57583) gives about
.9978 at 3420 and >.99999 at 5700. A .99 support rate gives
P(fewer than 380/400 supported)=1.36e−9. With M1 ratios .839/.844
and predictive SE .01 each control reading has z≥10.6. X313 inputs
at d20a01a1bec give clustered ATE/EY1 .83874/.83338 and influence SD
.05855/.05994. Even replacing their pilot N by 400, dividing the gap
by SD times √(1/400+1/6000) gives z>36 on both. Normal-model power
exceeds .99999 per control. The ten coverage and ten ratio clauses,
support and four controls together exceed .98 by union bound under
these assumptions at 3600/6000. At m=3600 with L,G probabilities .002
each the signed SE is .001054. Bernstein's one-sided miss bound
exp(−3600×.005²/[2(.004+.005/3)]) is <.00036. For .30 changed share
at R=16000 the binomial lower tail below 3600 is <1e−70. These favorable
calculations assume correct execution, no failed fits and nominal coverage
on required subsets. Replace them with the actual forecast before acceptance.

### Two forecasts fixed before opening any pilot key

Calculate both on the **same entire grid**. The correct-method design
determines size under [guide sizing](../../guide/studies.md#sizing) and
[rev 3 §5](plan.md). The unrestricted empirical forecast and observed
fixed-center plug-in are mandatory stress tests. Report all three together,
including unsuccessful vectors, assumptions, binding clauses and departure
screens. Never choose between forecasts after seeing their results.

For each calculation sum miss bounds within a law, clamp success below
at zero, then multiply independent law success bounds. Include all four
control readings and all execution risks of 11–15 in the calibration
family, and 16/17 execution in whole safety. Charge a common event only
once within each law, including a subset missing its required size. Use
the same arithmetic on smaller rungs. No product over correlated targets.
Use direct summation or bounded integration, retaining truncation error
against success. If predictive simulation is needed, predeclare the full
grid and cost, use 200,000 independent predictions per law-size on GCP
and simultaneous one-sided 99% exact upper miss bounds with Bonferroni
over all simulated clauses and grid points. Unresolved numerical
uncertainty at a threshold does not qualify.

**Common quantities.** Use beta-binomial prediction for a future count
from k of n observations with Beta(k+.5,n−k+.5) mixing. Forecast guard
activation, eligibility, support and changed share directly per planned
draw including vetoes, concordant sparse results and the precise subset
predicate. Show each intermediate count. Integrate gate misses over
qualifying random counts and add the count miss. On full supported 21/22
readings use the actual count and require nonempty sets. Evaluate exact
binomial cover cutoffs at each count, including counts too small to pass
even with all covers. For controls a,b are paired numerator and denominator
in the defined width ratios, t=mean(a)/mean(b), d=SD((a−t b)/mean(b)).
Use Φ((.95−t)/(d√(1/n+1/N))) on n pilot and N predicted finite pairs,
integrating finite-pair counts on the actual prefixes. No pairs fails.
Check paired bootstrap sensitivity, shift, extreme points and skew.
A degenerate dispersion requires review. No target centering controls.

**Calibration design.** For each target measure bootstrap SD s of the
ratio in n supported pilot draws and c=s√n. At N qualifying draws write
f=c/√N. S normal predictive pass for ratio r is
Φ((r−.92−2.57583 f)/√(s²+f²)). Use observed r and Jeffreys predictive
conditional cover normally. To decide *once for the family* whether pilot
precision permits this, repeat the predictive calculation at r=1 and
.95 coverage, retaining uncertainty (coverage beta shapes .95n+.5,
.05n+.5), observed dispersion and support. Test these ten calibration
readings including support alone against .90 each and .95 together on
the entire grid. If no vector clears both and centering without pilot
center uncertainty would clear both, use the guide's fallback on **all**
ten readings. Otherwise keep the original predictive rule. Never trigger
fallback by a poor observed center, control, sparse support alone or a
bad whole-study result.

Fallback design uses true ratio 1, Φ(.08√N/c−2.57583) on original
scale and exact binomial cover pass at .95. Keep count prediction and
support gate. In either regime also require qualification accounting for
finite B under the working normal model. Integrate replacing 2.57583 by
−Φ⁻¹(U), U distributed Beta(10,1991), the lower bracketing order statistic
for the .005 quantile among 2,000 resamples. Check the .90 dispersion
benchmark, log scale with separately measured log dispersion and
log(1/.92), empirical bootstrap tails and c inflated 10%. These are
approximation checks. If scale or tail modeling changes feasibility,
resolve the discrepancy under review before committing any R.

**Changed-fit design.** Separately authorized by rev 3, assume probabilities
(both, L, G, neither)=(.948,.002,.002,.048) conditional on changed
membership. This joint alternative specifies small symmetric changes.
Equal .95 coverage alone cannot imply it. Conditional on m, sum two
exact .95 binomial cover miss tails and the tail of 2L−D>floor(m/200)
with D~Bin(m,.004), L|D~Bin(D,.5), or compute their exact multinomial
union. For full supported pairs sum both .95 cover misses. Retain the
predicted count distributions and both changed minima. Show total
discordance .002,.004,.008,.016 crossed with net loss 0,.002,.005
where feasible, assigning (L,G) probabilities (total±loss)/2, both
.95−total/2, neither .05−total/2. Show also .94 equal marginal cover.

**Execution.** Require complete records, correct code, intervention,
branch, accounting and replay. A proved program identity holds under
valid execution. Any observed violation invalidates execution. A random
sample causing fit failure, degeneracy, nonfinite required output, real
status or refusal movement, guard protection miss or unexplained numeric
disagreement is a stochastic stop unless independently proved impossible.
Every observed stop blocks, including in the pilot. Track the union over
versions and targets per draw, separately for additional prefix work.

Bound absent arms and single-class outcomes directly. For independent
rows conditional on v and an independent fold assignment, absence of
a required category is at most exp(−sum of its row probabilities).
For 11–16 even deleting a tenth of rows leaves ≥800 high and ≥2400
low. Each whole training arm-outcome category has expected count ≥300
(use high for treated and low for controls). Absence of **low treated**
alone has bound exp(−31.2) even on 14. Do not require every validation
cell populated. For 17/21 the smallest full arm-outcome expectation
exceeds 61, for 22 it exceeds 227. Union over required categories
and actual fits/folds, verify fold sizes and independence on the pinned
head or recompute. These particular risks together cost <1e−9 per law
draw. They do not bound separation, optimizer failures, near-boundary
targeting, leverage degeneracy or numerical status changes.

Use a prospective **conditional** residual-risk assumption p=5×10⁻⁷
per joint law draw plus the same allowance for each extra prefix draw
(M1 2,000, clustered derived 6,000, independent forced checks 20 per
cross-fit law). Charge exposures × p by union bound in addition to
known risks. This is a design alternative for stable fits, no empirical
estimate. Motivating mechanisms are nonempty large training arms,
regularized inherited fits, bounded probabilities, positive bounded
weights on 22 and the two-way flag veto. Before relying on p require
reviewed mechanism analysis or comparable held evidence for **each**
remaining hazard, especially unpenalized separation on 22. Document
which events are excluded structurally, analytic or held bounds and
their applicability, and what remains assumed. For a held zero count
give the exact upper rate and exposure. If credible risk is larger,
also require qualification at the larger rate. If unresolved, stop.
Budget headroom does not justify p. Show p=0,10⁻⁸,10⁻⁷,5×10⁻⁷,10⁻⁶,
10⁻⁵ and 10⁻⁴, the independent (1−p)^R illustration, and solve for
the largest tolerable common p at each vector by monotone search.

**Empirical sensitivity and mandatory escalation.** Keep all count and
control predictions. Use observed S predictive centers and uncertainty
even under fallback, Jeffreys conditional cover for 11–15 and Dirichlet
four-cell counts plus .5 each for paired cover and loss. Use the joint
Dirichlet-multinomial union (beta-binomial D, conditional L and concordant
covers). Charge beta-binomial probability of any stochastic failure
including zero observed events, separately on applicable prefixes. Also
show this forecast without the error charge. Zero in 400 has one-sided
99% upper rate .01145. A low empirical success due solely to uncertainty
is expected and is not by itself a failed design-power gate.

At the proposed vector compute observed fixed-center pass by clause
(S reading_plugin ingredients, exact conditional binomial and multinomial
with pilot proportions, fixed ratio center with measured future f,
and paired control SD d/√N), retaining count uncertainty. Include the
combined within-reading miss bound. If any required reading has plug-in
pass <.90, **require** separate independent precision extension of that
law and diagnosis before acceptance. Also flag any lower-tail exact
binomial probability ≤.05 against .95 cover, upper tail ≤.05 against
.004 total changed discordance, or upper tail ≤.05 for L conditional
on D at .5. These are unadjusted diagnostic triggers, not verdicts.
Investigate every flag and every material shortfall versus design,
including adverse sensitivity where observed total discordance or
imbalance exceeds the reference. Resolve by reviewed evidence or
independent extension, otherwise stop. No automatic extension or
selection of a different vector to avoid a trigger.

### Feasibility fixture and search

Before pilot sign-off, the design test must reproduce the three
[feasibility counterexamples](pilot-feasibility-review.md) and the
following **hypothetical**, conditional benchmark. Use 5,200 on 11–14,
6,000 on 15, 2,000 on 16/17, 16,000 each on 21/22. Suppose 398/400
supported on each calibration target, c=.90, centers at target,
400/400 finite control pairs with t=.844 and d=.08, 360/400 fully
supported per target on 21/22 and 120/400 changed per required subset.
Use the stated design alternative, including p. The centered predictive
cannot size this family even as N grows (ratio pass ≤Φ(.08√398/.90)
per law), hence the at-target fallback.

* Beta-binomial support miss <2.1×10⁻⁷ per calibration target. At
  N≥4,940 the chance of missing the ratio clause is bounded in the
  working normal model by P(Bin(2000,.001)≥10) + Φ(3.091−.08√4940/.90)
  <.0009. The first term is .00004584 or less. Control pair counts
  below half their prefix have probability <10⁻¹⁰ each and conditional
  z exceeds 22 above that count.
* For every N≥3,600 the exact cover miss is <.000402. Indeed a miss
  fraction ≤.065 passes because the Chernoff upper bound on the
  lower tail under .08 is ≤.00288. At .05 the
  upper-tail bound is ≤.000401. Use exp(−N KL(.065 || p)) in each
  direction. Full supported count below 3,600 costs <10⁻¹⁰ each.
  Changed count below 3,600 costs .00029509 or less per subset.
  Check these beta-binomial tails by consecutive mass ratio
  (R−i)(i+a)/((i+1)(R−i−1+b)) for posterior shapes a,b.
  Use the .00036 Bernstein bound above for each signed stop.
* The 26,800 calibration draws plus 8,100 prefix exposures cost
  <.0175 in combined execution risk. Hence calibration success exceeds
  1−.0175−10(.0009+.000402+.00000021)−4×10⁻⁹ >.969.
  Add 36,000 draws, 22 coverage clauses and four changed-count and
  loss stops. Whole success exceeds .969−.0181−22(.000402)
  −4(.000296+.00036)−7×10⁻¹⁰ >.939 even by a global union bound.
  These inequalities establish attainable design power under explicit
  assumptions. They do not predict the pilot or justify the risk rate.

Tabulate 400-step candidates, starting at 2,000 for 11–14, 6,000
for 15 (X313 prefix), 3,600 for 21/22. Include the plan's 3,600/6,000
benchmarks. Respect scale and ladder planning caps 6,000 and 12,000.
Screen through 16,000 per changed law. Keep 16/17 fixed. Choose the
least projected fit time among qualifying vectors, breaking ties by total
draws then law-order R. Prune only dominated cost/success combinations
preserving both family constraints. Require ≥.90 per calibration reading,
≥.95 calibration family and ≥.90 whole safety including controls and
execution simultaneously on the design calculation. Report a complete
paired comparison of forecasts at the selected and preceding sizes.


If any required design calculation or escalation is unresolved, no vector qualifies, a control lacks a
signal, an integrity stop fires, or projected resources do not fit, halt
before acceptance. Return the cause and sensitivity to design review.
A wider grid or additional independent pilot requires a new declaration
and review. No dropping a witness, changing a floor, selecting a favorable
seed, buying draws after a verdict or narrating undercoverage from this
pilot. No expected-red or conservative exception. Diagnose any eventual
failed bar under the plan and retain ownership. Preserve all reporting
designations. A positive forecast advances only to separate declaration,
implementation and design review of safety.

## Execution boundary

Require a dedicated design test, independent implementation review and
fresh [§7 design review](../../guide/step-prompts.md) through resolution
of every blocker and should-fix before even smoke. All study work,
including smoke and predictive simulation, goes through `tools/study_vm.py`
on shared GCP by separate run-only runner with coordinator allocation,
three slots and $50 shared across rows. Stop for scheduling if needed.
Issue a separate PRIORITY fix-study brief per [guide](../../guide/studies.md)
with pinned commands, single-thread math, measured rates, snapshot,
empty output, scratch cleanup and recovery instructions. Machine-check
smoke before pilot. Keep the session alive with foreground polling every
few minutes through completion. Push checkpoints and partial results
from a second worktree as each part finishes and at least hourly. Resume
identical keys from verified checkpoints after restart. No runner edits
or discretionary retries. Commit the declared records, summaries, hashes,
versions, exact key inventory and machine checks. Review the pilot once
complete. Python safety and required registered evidence must pass and
be committed before any library PR.
