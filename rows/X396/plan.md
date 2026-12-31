# X396 and X384 — policy differences on one split and across splits
Rev 1, 2026-12-31

## 0. Sources read

All library anchors are at the hash in §1, relative to src/cleverly unless specified.
- docs/technical-reference/adaptive-iptw.md:63–145,146–239 gives key recodings, conditions C1–C5, the open path regularity assumption and the fixed-repeat argument.
- docs/technical-reference/inference.md:150–280 and plans `8269e88d63:rows/X334/plan.md` §2 give reach, credit, flags and limitations. Use the shipped calculation below.
- plans rows/X352/plan.md §§2,2a.2,3 and `origin/codex/x352-build-report:rows/X352/build-report.md` “Scope and departures”, “X334 and implementation” and “Open questions” give the planned
  common interface and its outstanding review issues. No access assumed to unmerged code.
- CLAUDE.md, docs/architecture-invariants.md:33,369–375, docs/development/contributing.md:152, testing-strategy.md:140 and method-benchmarking.md:633 govern scope and validation.
  No outside paper opened or relied on. The algebra below is local. No claim to have established an open learner condition, uniform coverage or a new limit theorem.

## 1. Scope

Reproduced at cleverly-tmle `145084bbcbb9960febbd10caf3a717d89adf3e9f`. From the workspace root use the specified interpreter, put absolute tmle/src and tmle first on
PYTHONPATH, disable bytecode and use one numerical thread. Run [reproduce.py](probes/reproduce.py)
with arguments `0 100` ([baseline](probes/baseline.txt)), [ordinary.py](probes/ordinary.py) with `30` ([ordinary](probes/ordinary.txt)), then [count.py](probes/count.py).
Each row below shows 100 displayed experimental 95% intervals. Seed index 0 is shown. Hits are diagnostic counts on these draws only, with no population coverage claim.

| fit | estimate | interval | hits | first split hits | first split with addition |
|---|---:|---|---:|---:|---:|
| AdaptiveIPTW targeted 1 | -.003577 | [-.010691,.003536] |83|83|0|
| same 5 | -.003490 | [-.010632,.003652] |84|84|0|
| TMLE hidden_side 3 | .004220 | [.002507,.005933] |75|100|37|
| LTMLE two_stochastic 3 | .000736 | [-.000205,.001676] |68|100|100|

None adds variance to the displayed result. No emitted warning about the omission. A learner FutureWarning throughout and one convergence warning (AdaptiveIPTW 5).
AdaptiveIPTW gives the reason in support, one-node TMLE has no omission note, several decisions can give the median flag. Five folds also miss the ten-fold AdaptiveIPTW evidence.
S2 for both after X334, superseding the scopes' S1. X352 owns the separate supported paf failure. Ordinary here means broad overlapping policies (half-sample rule, two_ways, policy_pair),
not a prevalence estimate for users. All 180 such fits show experimental identity intervals, including both AdaptiveIPTW forms at 1 and 5 splits. At least one split had T added in
23/30 point and 1/30 longitudinal fits, 0/120 AdaptiveIPTW where there is no check.

Ship marginal inference for known, complete, binary AdaptiveIPTW (AI) policy differences with shared followers, and the missing part of the repeated-split calculation for all
X334 policy differences and X352's corresponding statistics. No new refusal, option, point, curve, estimator, support key or caution implementation. Leave estimated mechanisms
and weight statuses, bands' eligibility, and the terms in each existing X334 solve alone.

## 2. Theory and rule

### One split

Under consistency, conditional exchangeability, overlap and the declared target weighting, a known policy p has value E_w Σ_a p_a(W) Q_a(W), Q_a=E_w[Y|A=a,W].
Take first minus second. Sequentially integrate the conditional means backwards for several decisions under sequential versions of the assumptions, including observation.
Use the existing targeted curves. At each TMLE node the residual of the next value about the current regression is multiplied by the cumulative policy/observation likelihood ratio,
with baseline value minus target added. Subtract the two whole curves. Iterated expectation telescopes the error with true ratios. Replacing them leaves products of ratio errors
and successive regression errors, requiring the existing negligible summed remainder and empirical-process conditions. No change to any estimator's validity conditions.

For AI use iptw.py in estimators at :530–582,755–826,1472–1549,1650–1709,1770–1846. For a deterministic policy use its single key, I=1{A=d}, T=Y. For any other policy
use one key per represented arm, I=1{A=a}, T=p_a Y. For each solved key let G,R be mechanism,regression for targeted and mechanism_initial,regression_initial for one_step.
Then x=IT/G, d=R(I−G)/G. Targeted averages x, one_step averages x−d, both with w. Their curve per key is w/mean(w) times [I(T−R)/G + R − ψ_key], since x−d
equals the two uncentred terms. Sum within owner, then subtract. Always use production rows from the split's own fitted arrays. Never insert a pooled mean or fold-training values.

With g0 the true indicator chance and m=E_w[T|I=1,W], conditional expectation gives E_w[x−d]−E_w[m]=E_w[(g0−G)(m−R)/G]. Targeted also leaves the empirical score P_w d.
**Linear remainder** if the estimated index separates risks invisible to the reduced regression. A known initial mechanism makes the first factor zero for one_step at
nonbinding bounds. For targeted, under the shipped path assumptions the first-order tilt is a finite linear combination of functions of g0 (within stratum for stratum scores)
times root-n coefficients. With R0=E_w[m|g0] on the relevant law, the leading product has mean zero by conditioning, and L2 convergence and positivity make replacement errors
little-o of root-n inverse by Cauchy–Schwarz. Require that orthogonality for every block, C1–C5 including negligible score and stable refits. No extension to estimated mechanisms,
which keep estimated_mechanism_plugin even if H1 happens to hold, or to binding limits.

### AI representation for the X334 calculation

1. Use one local population per scope (positive w only, original row identities, observed A,Y, unit outcome scale, W=Σw in scope). For each owner store p by level, raw declared
   g=nuisance.propensity.values before bounds, effective G and initial prediction P, and the residual load L below. Deterministic: for the chosen column put G of its key,
   P=regression_initial, L=(Y−R)/G. All other columns have L=P=0, G=1 as unused filler. Stochastic: for each fitted column use its key's G, P=regression_initial (prediction
   of p_a Y on the fitted index), L=(p_a Y−R)/G. This includes rows with p_a=0 in a fitted column. Entirely skipped columns use the filler. Only observed L is needed.
   Use P only for ordering. Never divide by p_a or clip a regression. Keep observed loads zero outside their observed column.
   A probability in [0,1] that varies over rows cannot be factored out of a regression on G.
   Choosing P before tilt keeps the cut independent of the pooled targeting update, as in X334.
   Δ is the derivative of the target with respect to Q_a, so w|Δ| is its absolute mass.
   Under the true design the inverse-probability representation of this mass has follower coefficient M/g.
   For the bounded order assign the excess policy mass to its owner and use that owner's G,
   as X334 follows the policy with excess probability. The choice of ordering under unequal tilts
   is a safeguard. Only the credit reads the exact difference of the fitted residual terms.
   In particular |w(p1/G1−p0/G0)| can be positive solely from different tilts where Δ=0.
   Do not create a group on that basis.
2. Require shared positive-weight observed followers as at estimators/iptw.py:2284–2306, same scope, different policies under inference/_hidden.py:212, status supplying inference,
   and independent units. Exclude clusters, replicate designs, transforms, curve t and separate reference df.
   Check after stamps too (inference/influence.py:1454). Never alter the
   existing status precedence to obtain eligibility. No sample gap means no addition, keep the no-evidence note. Other ineligible
   AI estimates keep their previous intervals. In particular do not put bounds on HT estimates.
3. For each level and each sign of Δ=p1−p0 after the relative 1e−12 gap test, use only positive masses M=w|Δ|. Choose the owner with larger p at that level.
   Use _cuts(M/G,M,y,P,alpha) and _reach(M/g,M,y,alpha) from _hidden.py:216–251, taking their maximum divided by W. Here y=Y when A equals the level and NaN otherwise.
   Raw zero sorts as +∞. Whole adjacent ties at relative 1e−9. Thus descending weight prefixes with m equal outcomes get mass fraction times 1−(alpha/2)^(1/m), empty
   prefixes of followers get the full mass fraction. Also scan low P for zeros, high P for ones. No full-path scan needed. Use fit alpha once.
4. With z the upper standard normal alpha/2 critical value and B the reach, subtract from (B/z)² the credit Σ [w 1{A=a}(L1−L0)]²/W² over this group, flooring the result at zero. Sum groups for T. The observed level picks at most
   one group per person. This is X334 residual credit for deterministic pairs and the signed two-solve subtraction of X352 for different regressions. The reduced baseline
   R1−R0 is outside the follower term. At equal G and regressions proportional to p the load difference reduces to Δ(Y−Q)/G. No second multiplication by Δ.
   A reduced score can miss a high-risk subset. Credit is a proxy, not an identity for the variance of the entire curve.
5. Add T to the existing variance, once. For other engines keep X334 and X352 records and within-split rules. In particular _hidden.py:316–416 credits after cancellation,
   sums group variances within node and roots across nodes. Subtract existing node variance once, flooring at zero. One decision takes all remaining T. Several take it iff
   sqrt(1+T/V)>1.3(1+1e−9), infinite for V≤0<T, factor 1 for T=0. V includes existing node variance. See inference/influence.py:546,2874–2934.

### Across splits and limits

For each eligible statistic use inference-scale point x_j and complete variance C_j=part.variance+part._added after status reconciliation, including only the addition
actually taken. With x=median x_j store median[C_j+(x_j−x)²]. Keep arithmetic midpoint for even counts, central curve average, offset, centring and status rules. Do not retain
a second addition or component means on the median. Withheld coordinates keep the old diagnostic formula
and receive neither a check nor a new skew setting. Keep missing-name behavior and the policy-weighted repeat refusal
(inference/influence.py:6088–6148). Use the existing one-repeat passthrough. Do not gate this number again. Preserve the existing several-decision median label test on the median of pre-gate
multipliers with tolerance once, even if a minority changes the number. A separate marker says whether any split carried an addition. No claim that the median itself grew.

With a fixed number of repeats, draws sharing a first-order term U have |median(x_j)−U|≤max|x_j−U|. Displacements squared are then o_p(1/n). If each complete nC_j tends to the same
variance, the median does too by the same inequality. This uses the common first-order term despite dependence across partitions. Use influence.py:5817–5847,6034–6043
for the exact finite-sample operator. For X334's safeguard require bounded weights, positive overlap, fixed groups, W of order n and regular orderings.
For example, with ordinary binary risks and follower chances bounded away from both endpoints and at most polynomially many possible prefixes conditional on designs,
under conditional independence across rows a given candidate prefix of k rows missing either follower outcome has probability ≤2(1−c)^k for some c>0. Union bound gives largest such k of order log n, hence reach
O_p(log n/n) and T=o_p(1/n). Condition on baseline covariates and training data, never on validation A or Y. Apply within held-out folds then sum over fixed folds, requiring the prefix family bound also over the targeting path. This sufficient argument
does not cover arbitrary adaptive sorting, rare triangular arrays or zero variance.

The median estimates the same parameter from dependent partitions. No division by repeat count. The squared mean root belongs to the learned split **mean**, where errors
can add coherently. For V=(1,1,1), additions (0,0,99), equal points, it gives 12 instead of 1. Multiplying the base SE by the median factor gives an undefined 0×∞
for V=(0,0,1), additions (1,2,0), where complete variance is 1. V=(1,4,9) with (8,0,0) gives 9 vs 4.889 and 4. The same argument applies at every decision count.

Use skew t on eligible AI differences even with T=0. For medians use it when every draw takes the corresponding skew route, including implicit X334 skew. Preserve other
existing interval choices for mixed routes, including explicit skew flags. On the inference scale use SE s and the reported curve's acceleration a and capped df:
lower x−s max(t,t−a(2z²+1)), upper x+s max(t,t+a(2z²+1)), retaining margins, policy union and inverse transforms where applicable. At zero curve with positive
supplement use a=0 and n−1 df before existing caps, including X352's near-zero convention where available.
For AI with no component variances use exact zero. For an exactly cancelled central curve and positive complete variance
use the same fallback when all draws qualify for the skew route, even if additions vanish. Outside checked estimates retain the old reference. Reinvert those limits for tests. Reading another level
keeps the original addition. See inference/delta.py:453, influence.py:2962–3016,3262–3365.

## 2a. Early challenge

### 1. Can it work at all?

First try the existing number and X334 skew-widened t with complete split variances. No option. [trial.py](probes/trial.py) captures each solve in memory, evaluates its residual
credit and calls the package interval on the original point and curve with the trial variance. Run `0 100 ait1 aio1 aithigh1 aiohigh1 ait5 aio5 point long`, and
`0 30 ordait1 ordaio1 ordait5 ordaio5 ordpoint ordlong`. Files named for each case resume by i. t and o denote targeted and one_step. All trials retain fit status, fitted df caps and skew,
except for explicit normal and current controls.

First 15 paired draws, before designing the rest. To reach 14 hits, t1 and t5 need 0 more, point needs 4, long 5. Replacing each pre-addition variance by the larger of itself and the
true first-order variance, keeping displacement, gives 15 in each. So does the trial. Replacing outright (no safeguard or displacement) gives 14,14,14,15.
For AI with risk r, the known-index regressions are (.2,r) for the rule and .95×.2+.05r for never. Conditional noise on S gives .05r(1−r)/.09, random assignment against
never's pooled regression adds .05×.95(r−.2)²/9. Divide by 4000. For point the conditional noise plus variance of the conditional effect gives
[.1(.03×.97/.1+.05×.95/.9)+.09×.02²]/6000. For long only paths 01 and 10 have nonzero joint probability differences (±.14), giving
.14²(.0007×.9993/.24+.0016×.9984/.14)/3000. These benchmarks know the law, not the sampling distribution of unstable fits. Laws at tests/studies/correlated_contrast_interval.py:60,128,190.

A user still reading experimental gets an interval and inverted test that include the uncertainty already visible in individual splits. For point i=0 the limits become
[-.002924,.012421], including .002. A label cannot supply that variance. Keep experimental where printed now, even on matching AI configurations. No restoration of supported here,
no study to buy it back. Under guide/cautions.md §§2,4,5 use a screen for a new pairing of existing calculations. X413 supersedes the label. A user still needs the ordinary assumptions
and should not infer nominal conditional coverage on thin samples.

[summary.py](probes/summary.py) gives [these paired counts](probes/summary.txt) out of 100. Normal uses full variance with z. Skew alone adds no variance. Oracle uses the floor above.
Width is median length relative to main. These are probes, outside any declaration.

| case | main | normal | skew alone | full | oracle | variance moves | width |
|---|---:|---:|---:|---:|---:|---:|---:|
| t1 |83|98|84|98|98|49|1.56|
| o1 |85|99|85|99|99|14|1.42|
| t5 |84|98|84|98|98|56|1.56|
| o5 |85|99|85|99|99|14|1.42|
| t1 risk .3 |95|95|98|98|98|18|1.12|
| o1 risk .3 |93|93|96|96|96|0|1.12|
| point |75|99|76|100|100|57|1.59|
| long |68|100|68|100|100|100|6.14|

Both alternative aggregations tie on hits. Relative to full, mean-root widths span .72–1.11 for point and .87–1.28 for long, factor widths .67–1.08 and .86–1.43 respectively.
Ordinary fits change SE in 0/120 AI, 22/30 point and 0/30 long. All 180 change limits, by mean length factors 1.04, 1.01 and 1.05. Samples share seeds across comparisons.
No coverage guarantee, especially after selecting fits by the flag. X334's own failed checks and caveats at docs/technical-reference/inference.md:232–280 still apply.

### 2. Which routes reach the code?

[attack.py](probes/attack.py) and [results](probes/attack.txt) exercise both forms. T numbers there are candidates before eligibility, even when the shipped interval must skip T.
The checks in §4 cover the following routes.

| route | disposition |
|---|---|
| in sample, stacked folds, supplied plans, even and odd repeats, fixed weights including zeros, baseline strata | covered A–D |
| known stochastic, deterministic or mixed, multilevel, pair reconstructed after fitting, reversed order | covered A,B,E |
| existing X334 differences including fold averaging, sequential, held treatment, separable, two-phase | covered C–E when already eligible in the draw |
| clusters, replicate designs with their own reference, continuous AI outcomes, other t references | untouched by AI. No independent-follower calculation on clusters. Cluster example V=1.629e−6 would spuriously add 4.609e−5 |
| estimated mechanism or response, estimated weight status, failed solve, single outcome | preserve all refusals and withholding. Cap alone can still show inference, then use the actual iterate. Constant treated arm gave constant_arm_cell_plugin, no T applied |
| zero deciding rows, empty follower group, empty training complement | respectively no gap, full reach, existing preflight error (iptw.py:1231–1262), B |
| replay, positivity sweep, retarget, bootstrap, saved results, bands, tests and exports | covered E,F. No migration |
| learned split mean, generic delta of derived inputs, static arms, unbounded differences | untouched. Keep existing warnings on losing input supplements |

[Support scan](probes/support.py), run normally then with `retry` then `weighted`, reads X334's archived 215 ids plus G41 from tests/studies/support_cases.py:4029, one case each.
[Audit](probes/audit.txt) filters displayed binary differences without cluster, transform or own t. The four `AI.known_regimes.{targeted,one_step}{,.repeated}` rows give eight experimental
differences without records. Supported cases without report records are all G44 medians: law_d.sdr static and dynamic, law_d.tmle dynamic and law_s at horizons 1–3.
Only eligible splits change. G41.ltmle_repeated_classifier has no such difference. Of 222 cases, retry used five folds for G48/G49, the declared runner for T20 and the
first intermediate result for T48–50. Two G65 logistic failures, G68 missing torch, and T16.dose_logit missing dose range remain unread. T49.weighted completed with the longer `weighted` retry.
No claim of exhaustive option coverage. Retry and weighted outputs override the corresponding first attempts.

| displayed contrast | label today → after | X413 before → after |
|---|---|---|
| shared AI, both forms, one or repeated | experimental → experimental | thin_data/few_rows on deciding rows, few_events when scarce → same |
| fixed one-node TMLE hidden_side median | experimental → experimental | thin_data/few_events → same |
| two_stochastic flagged median | experimental → experimental | thin_data/few_events on distinguishing paths → same |
| ordinary G44 supported above | supported → supported unless existing flag | none by route → same |
| X352 sparse repeated paf, par or ratio | retain current per-fit label including supported | thin_data/few_events → same |

Apply only when measured, also poor_overlap or few_clusters where triggered, fit_setting for binding limits, not_solved for failed equations, union input cautions. Unchecked counts
say “not checked”. Learned rules retain experimental as a theory caution. See rows/X413/mapping.md:49–50,75. No change to the thresholds here.

### 3. Which input would break the rule?

1. Stochastic vs never, seed 4. The treated key predicts .002026–.002300 initially, with final G=.096386–.096811 vs initial .1. Final T=2.628790e−5 vs 2.281149e−5 with
   initial values (correct for one_step). Full curve reconstruction error <5e−16. With the wrong sign or a second policy factor this identity fails. Retarget at [.2,.8]
   changes T to 2.284193e−5. Fresh fit refuses those bounds.
   [Two stochastic policies](probes/witness.py), 20 fits per form with varying declared chances
   ([output](probes/witness.txt)), give curve errors ≤3.56e−15 and identical T on reversal.
   Using initial G,R changes 19 targeted additions and zero one-step additions. At i=13,
   suppressing prediction cuts changes T from 9.87524e−5 to 9.45612e−5 targeted and
   9.55147e−5 to 8.72051e−5 one_step. At i=3 using final predictions changes targeted
   T from .000161078 to .000294360.
2. Set the 15 treated S weights to zero, leaving 176 positive S rows among 3985. T=.0005077763882 even after multiplying all weights by 100. The other arm supplies
   no substitute events. This deliberately invalidates the declared target law, testing arithmetic only. Restricting to baseline strata instead gives T=.000088545 and
   .000090870 versus .000028212 pooled. Never reuse the pooled T.
3. Two stochastic decisions, i=2. V=1.22806e−11, repaired SE=.00091647 and limits [−.00179682,.00181782] for truth .000126. Length grows 263-fold. The mean length
   ratio over 100 is 63.91. This is expensive protection against near cancellation. Even one-decision AI i=4 has T=.000053343 and .000028212 in two splits.
   Merging their points first would lose both records.
   The several-decision rule is the same reducer applied after a different split gate.
   Below the gate a positive raw T does not become part of C_j. For example take equal points,
   V=(1,4,9) and raw T=(8,1,1). Only the first split crosses, so the median factor
   is below 1.3 but the complete median is 9. Gating after aggregation would give 4.

### 4. What ends the row?

Stop without shipping if the independent reconstruction disagrees, the oracle cannot repair the deficit, an ordinary user loses inference or support, or the screen clearly fails.
Diagnose before any new declaration. No threshold search. Independent challenge before implementation and independent review after it, following guide/early-challenge.md.

## 3. Code

1. In inference/_hidden.py:20–77 add a frozen private AI record with §2 arrays and scope identity shared within a solve. Add a pair helper returning eligibility and T.
   Keep it separate from ordinary PolicyRecord so ratio code cannot read a pseudo-outcome as an arm risk. In estimators/iptw.py:2004–2110 construct from solved in _assemble,
   attach to regime levels by context.reads and to ordered differences by code and reference (targets/builtin.py:702–755), even when levels were omitted. Pass through stratum
   re-embedding, preserving local W, and retarget. Guard before building on unavailable mechanisms (:1109–1165). Keep :2262–2308 label logic, replacing the stale omission
   reason on checked outputs with “Few outcomes can decide this difference even with the variance check.” Keep the old reason when unchecked.
   For identical policies use X334's no-evidence explanation (:2918), retaining experimental.
   Distinguish checked zero from absent with a boolean. Keep split flags separate from this label. Never remove an existing supported label on unchanged routes.
2. Private kw-only fields for AI level or ordered pair on ParameterEstimate, excluded from comparison, repr and public signature (inference/influence.py:2781,4194).
   Recompute on replacement in __post_init__ before :2905's bounds exit. Set _hidden and _added and route _takes_skew through the checked pair, clearing on withheld
   stamps. Use the same helper in inference/results.py:1300–1336,1445 before the bounds guard for custom same-scope differences. Require slopes within absolute 1e−9 of (+1,−1) in the chosen order,
   matched point and curve in either order with :4925–4946 tolerances of influence.py. Preserve existing custom leverage. Never infer a pair from its printed name.
3. Extend X352's complete variance helper to every decision count at influence.py:6182 and results.py:1852. Joint matrix already adds on diagonal before norm ordering
   (:875,1854). Preserve the matrix rule. Keep :6221–6231 of influence.py for labels and extend skew and provenance as §2 specifies. Replace :532 text with “Few outcomes
   decide this comparison in repeated splits. The median uses each split’s own variance.” Use X352's median marker in variance_source, exports and summaries (:2842,4078).
   Compute the old median variance with identical displacements and _added omitted. Store that variance privately for curve-only bootstrap resampling (:3416), never as another supplement. Post-median leverage scales the base alone, preserving
   the difference of the two medians (:4806). Update the stored base too. No change to the existing split gate.
   At :6230 set skew_interval if already all explicit or all parts have an eligible X334 difference taking skew
   or an eligible AI pair, requiring each draw to qualify. Do not infer eligibility from nonzero T.
   For implicit X334 require _difference_arms() and no _mover_arms() (:3113–3164).
   Preserve :2887–2904 support replacement and results.py:1650–1669 draw restamping.
   No new record or lookup on the coordinatewise median of levels. Use per-draw inputs for contrast().
4. Preserve fitted additions through interval_reference (:5137–5158) once, clearing AI pair context on transported endpoints. Use X352's loss notices for genuinely
   dropped supplements (results.py:1100,1788–1801), bootstrap diagnostics (:2629,2960). Keep curve critical values and full widths (inference/multiplier.py:1552,1826,1988).
5. Call sites share the reducer. Exercise estimators/base.py:1162,1256,1713,2419, estimators/tmle.py:5690,5916,7050,7091,10000, longitudinal/estimator.py:2977,10065,16757,
   longitudinal/structural.py:2397,5029, sensitivity/_derived.py:73, positivity.py:1782, missingness.py:971. No policy input means no behavior change.

## 4. Tests

Extend tests/unit/test_hidden_flag.py:195, test_hidden_variance_refits.py and test_adaptive_iptw_repeats.py:286. Run alongside test_correlated_contrast_interval.py,
X352 tests and the serialization tests. For exact comparisons use atol 1e−13, rtol 1e−10.
- A. Enumerate W,A,Y under the AI law in §2a. Verify expectation, variance and signed remainder with deliberately perturbed G and R. Check fitted key arrays and curve against
  §2a.3, including nonconstant declared g. Mutate initial/final, omit R, reverse correction, double p or ignore the second residual. Each must fail.
- B. Hand count prefixes with tied weights, raw zero, zero w, skipped level, all-one, no follower and zero-gap groups. Force separate winning raw, effective and prediction
  cuts by putting an event below the top tie in only that order. Reverse outcome and sign. Check w×100, strata, no shared rows, clusters and status guards against §2a.
- C. Use §2 synthetic triples and even pair, nonzero displacement, all-zero central curve, mixed flags, existing node credit and held nodes. Pin 1.3 and 1.3000000013
  off, 1.300000002 on. Drop a split, gate twice, add node roots as variances or transform after taking the median as failing controls. Keep support/status precedence.
- D. Assert interval, both tails, inversion, one-name covariance, joint candidate diagonal, band and bootstrap source, leverage and base-only resample. Compare same split repeated
  with itself and a reversed contrast. Keep disjoint MOVER and learned mean controls.
- E. Run custom difference, direct fit, altered-bound replay and retarget back, saved reload (estimators/serialize.py:322,347), resampled refit, omitted means and strata.
  Mutate to draw zero's record or pre-retarget weights. Verify summaries and exports.
- F. Keep X352 ratio/log, par/paf, mediation, tilt-status and derived-input regressions. Check one-node agreement and several-node signed slopes. Preserve all unsupported statuses.

## 5. Studies

Run probes/inventory.py, replay.py 3, paired.py 150 and audit.py in order. For a fresh replay, run a copy of the probes in an empty directory with the support results alongside. [Inventory](probes/inventory.txt) reads registered()
(tests/studies/evidence/registry.py:652), both modules and committed summary, properties, performance and equivalence tables. 252 studies, 430604 rows, 20 candidates by source
and table vocabulary. [Audit](probes/audit.txt) joins changed intervals from declared seed replays to 16 committed primary or calibration cells of four studies. This counts
exposed cells, not changed coverage indicators. Missing replicates.parquet and property-replicates.parquet (S) in all four, also sizing-replicates.parquet for AI repeats,
prevent an exact all-draw recount. No full verdict replay. Four stand with Recorded before entries in tests/canonical/recorded-before.md and on the corresponding evidence pages.

- adaptive-iptw and adaptive-iptw-repeats, four PD calibration cells each. Rule and stochastic vs never, both forms, replicates 0–2. Committed ratios .988–1.006,
  upper 99% limits ≤1.029. No red repair or projected invalidation. Means, arm primaries, missingness and point-only gates do not read these limits.
- adaptive-iptw-pairing, same four PD primary cells. [150 paired subject fits](probes/paired.txt) per form give a mean SE multiplier ≤1.00441, but deterministic q99 factors 1.094 and 1.111
  exceed the permitted .05 and .0001 relative differences from a matched curve. This is a projection, not a rerun of R. R drtmle 1.1.2 reconstructs only curves (tests/studies/canonical_adaptive_iptw_pairing.py:383,969–999,1075–1136).
  Preserve that instrument on future runs. Store the variance multiplier as existing leverage multiplier × (V+T)/V for positive V, 1 for V=T=0, fail the comparison
  when V=0<T. Assert that agreement still reads exactly the uncorrected curve SE within rounding, with a mutation omitting T. Never strip T from coverage or reported SE.
  The existing comparison therefore still answers its question. No new comparator claim.
  See docs/technical-reference/method-evidence/adaptive-iptw-pairing.md:25,346 for its scope.
  Leave all margins fixed, keep the reference runner and failure accounting, and test
  both scales on the same paired rows before deciding the change is result-neutral for agreement.
  Any persistent breach after isolating curve agreement invalidates the relevant verdict.
- longitudinal-repeated-crossfit, law D dynamic vs never under LTMLE and SDR, primary and calibration. Width grows about .5% on seed 0, unchanged SE, committed calibration
  ratio 1.011. Replayed D and S primary and calibration and S increment 0–2, I calibration and ipsi_primary 0. S and I show no movement there. Unrun gates include bands D/I/S/C/M,
  stability D/I, static rate ladder, C and M calibration and primaries, derived controls and floors. D/I band widths can move with T. No evidence for a failed verdict.
- [Cell index](probes/cells.txt) gives every candidate's committed cells and support references.
  Treat all entries outside the fitted sets above as untested, including all floor revalidations.
  The join against _support.py:4061,4356 for repeated and AI support sources found no extra study.
  No other measured movement. Other 16 candidates stand without a rerun reason. No fits of their gated cells or floors in this screen. [Full list](probes/audit.txt) includes
  repeated outcomes, static-arm, projection, continuous, split-mean and point-only routes. The source filter can miss indirect calls. Preserve the inventory and repeat on merged
  code before handoff, including X352 several-decision ratios. Diagnose any additional hit.

**Screen, no new registration.** Reuse existing terms only. Commit draws after review. Use [smoke.py](probes/smoke.py) fresh with root 39638402 instead of 39638401, i=0..999,
each j and thin flag independently. AI n=4000, g=.1, S=.5 ordinary or .25 thin, risk .3 or .1 in S, .2 outside, deterministic S and .9S vs never (truth 0), both forms,
first and five splits. Point n=6000 two_ways and hidden_side with S risks .16/.05, truth as in reproduce.py with updated signed .011. Long n=3000 policy_pair and
two_stochastic with risks 01=.014 and 10=.024 (truth .0014). Use c._policy_truth for policy_pair. Record status, estimate, SE, limits, caution counts and endpoints by side.
For each pairing ordinary coverage ≥.925 and mean SE/sample SD in [.93,1.07]. Thin coverage ≥.90 among silent fits by X413's frozen rules. Report all fits and failures.
Without frozen counts, fewer than 200 silent or a 95% Wilson or bootstrap interval touching a limit, declare inconclusive. Await counts if missing. For sampling ambiguity use the confirmation below.
Compute Wilson on hits and percentile limits on the SE ratio with 9999 paired resamples of
estimate and SE (seed [39638403,j,thin,coordinate], coordinates in sorted report-name order,
first split before median). Treat an unavailable fit as a failure in the ordinary denominator,
report withholding separately and diagnose any undefined spread. Use the first 1000 for the
prespecified decision. One inconclusive result triggers an independent 3000-draw confirmation
starting at i=1000 at the same thresholds. If still ambiguous return for review.
No clearance by repeated looks. Diagnose a clear miss before repair or registration. No coverage shortfall narrative before 3000 disjoint confirmation draws. No new registered
gate, ladder, control power or sizing claim. Follow guide/studies.md Red cells on any invalidated verdict. Never alter a floor or add draws to rescue a red cell.

[Smoke](probes/smoke.txt), three draws per combination including inversion, one thread, peak 257 MiB. Seconds per ordinary/thin draw by j are .677/.599, .500/.729, .109/.135,
.365/.271. Total .94 CPU-h per block, reserve 2. Eight shards by j and law, each under .41 CPU-h with reserve, one core each, at most three concurrent on 4 cores/14 GB.
Confirmation, if needed, costs up to 2.82 CPU-h more in three such blocks. Registered reruns 0 CPU-h. Replay and pairing fit time .086 CPU-h excluding imports.

## 6. Plots and assessment

No new public result class, method, engine, target family, estimand, support-key value, KINDS entry or plot matrix row. Existing estimate plots, refuters, validation and sensitivity keep
availability. Exercise a forest display, interval-dependent refuter, positivity sweep, summary and frame against the repaired limits. Curve diagnostics keep their inputs. No additional sweep exemption or plot capability is needed.

## 7. Docs

Update docs/technical-reference/inference.md:137–287, adaptive-iptw.md:207,491, method-evidence/{adaptive-iptw,adaptive-iptw-repeats,adaptive-iptw-pairing,repeated-cross-fitted-longitudinal}.md
and the median, covariance, contrast and variance-source docstrings. State assumptions, user responsibility for learner validation, limits and screen results. Remove stale
omission language. There is no X396 or X384 entry to remove in docs/roadmap.md.

## 8. Order and dependencies

X334 landed. Land reviewed X352 first. It finds main's curve-only median and supplies the common helper, signed slopes, natural-course records, median provenance and transform readers.
Its build report leaves tilted exact changes, scoring and rejection boundaries under review. Do not settle those by collapsing splits here. X396 then adds the separate AI regime records,
X384 in the same change extends that helper to implicit differences and several decisions. If X352 review already generalized it, verify §4 instead of duplicating it. X413 owns cautions.

## 9. Open questions

Use one complete-variance rule? Yes, even for several decisions. Restore supported or tune the flag? No. Does the pairing test validate the supplement? No, it checks the curve.
Run the independent challenge on this plan before coding. Review the implementation before
launching the screen. Withhold any new coverage claim until that screen has a reading.
