# X396 and X384 — policy differences on one split and across splits
Rev 2, 2026-12-31

## 0. Sources read

All library anchors are at the hash in §1, relative to src/cleverly unless specified.
- docs/technical-reference/adaptive-iptw.md:63–145,146–239 gives key recodings, conditions C1–C5, the open path regularity assumption and the fixed-repeat argument.
- docs/technical-reference/inference.md:150–280 and plans `8269e88d63:rows/X334/plan.md` §2 give reach, credit, flags and limitations. Use the shipped calculation below.
- plans [X352's plan](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/plan.md) §§2,2a.2,3 and `origin/codex/x352-build-report:rows/X352/build-report.md` “Scope and departures”, “X334 and implementation” and “Open questions” give the planned
  common interface and its outstanding review issues. No access assumed to unmerged code.
- CLAUDE.md, docs/architecture-invariants.md:33,369–375, docs/development/contributing.md:152, testing-strategy.md:140 and method-benchmarking.md:633 govern scope and validation.
  No outside paper opened or relied on. The algebra below is local. No claim to have established an open learner condition, uniform coverage or a new limit theorem.

## 1. Scope

At cleverly-tmle `145084bbcbb9960febbd10caf3a717d89adf3e9f`, use the checkout first on PYTHONPATH and one numerical thread. Run [reproduce.py](probes/reproduce.py)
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
Both rows are S2. X352 owns the separate supported paf failure. Ordinary here means broad overlapping policies (half-sample rule, two_ways, policy_pair),
not a prevalence estimate for users. All 180 such fits show experimental identity intervals, including both AdaptiveIPTW forms at 1 and 5 splits. At least one split had T added in
23/30 point and 1/30 longitudinal fits, 0/120 AdaptiveIPTW where there is no check.

Ship marginal inference for known, complete, binary AdaptiveIPTW (AI) policy differences with shared followers, and the missing part of the repeated-split calculation for all
X334 differences and X352's corresponding statistics. This includes supported repeated static `ate` and regimen differences.
For eligible disjoint arms, when the implied correlation of the two means exceeds .3 in every split,
the median takes the same skew-widened t as one split, even when no split adds variance.
Users can see wider limits and different p-values with the same estimate, SE and supported label.
For such arms a split at or below .3 keeps MOVER and rules out implicit skew for the median. A split with added variance can also raise the median SE.
No new refusal, option, point, curve, estimator, support key or caution implementation. Leave estimated mechanisms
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
   For AI prediction cuts alone, adjacent predictions x,y also tie when |x−y| ≤ max(1e−10, 1e−9·max(|x|,|y|)), because a relative tie never joins 0 and a solver residue
   of 1e−11 ([noise](evidence-review/noise.py), [tie rule](line-reading.md)). Weight orders keep the relative tie. X334's own prediction cuts stay as they are: TMLE can meet the same
   case only with an unpenalized fit at a very tight tolerance, and it then widens the interval.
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

First 15 paired draws. To reach 14 hits, t1 and t5 need 0 more, point needs 4, long 5. Replacing each pre-addition variance by the larger of itself and the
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

| route | disposition |
|---|---|
| in sample, stacked folds, supplied plans, even and odd repeats, fixed weights including zeros, baseline strata | covered A–D |
| known stochastic, deterministic or mixed, multilevel, pair reconstructed after fitting, reversed order | covered A,B,E |
| existing X334 differences including fold averaging, sequential, held treatment, separable, two-phase | covered C–E when already eligible in the draw |
| clusters, replicate designs with their own reference, continuous AI outcomes, other t references | untouched by AI. No independent-follower calculation on clusters. Cluster example V=1.629e−6 would spuriously add 4.609e−5 |
| estimated mechanism or response, estimated weight status, failed solve, single outcome | preserve all refusals and withholding. Cap alone can still show inference, then use the actual iterate. Constant treated arm gave constant_arm_cell_plugin, no T applied |
| zero deciding rows, empty follower group, empty training complement | respectively no gap, full reach, existing preflight error (iptw.py:1231–1262), B |
| replay, positivity sweep, retarget, bootstrap, saved results, bands, tests and exports | covered E,F. No migration |
| repeated static arms and regimens | C checks the same split eligibility as for other X334 differences, including supported fits |
| learned split mean, unbounded differences | unchanged |
| generic delta of derived inputs | no pair calculation. E checks the notice when an input loses added variance |

[Static ate](evidence-review/static3.py), 40 fits per row, five folds and three splits.
Independent normal covariates X and Z predict risk by logit b + a(X + Z/2), with independent treatment chance g.
[Lengths](evidence-review/static3.txt) divide by main's median interval length on the same data.

| n, a, b, g | all splits skew | any addition | median, maximum length ratio | supported |
|---|---:|---:|---:|---:|
| 1000, 2, 0, .5 | 3/40 | 0 | 1.000, 1.002 | 40/40 |
| 1000, 3, −2, .5 | 40/40 | 0 | 1.001, 1.003 | 40/40 |
| 500, 3, −3, .3 | 33/40 | 1/40 | 1.012, 1.034 | 28/40 |
| 1000, 3, −5, .1 | 1/40 | 1/40 | 1.000, 1.343 | 0/40 |

[Support scan](probes/support.py), run normally then with `retry` then `weighted`, reads X334's archived 215 ids plus G41 from tests/studies/support_cases.py:4029, one case each.
[Audit](probes/audit.txt) filters displayed binary differences without cluster, transform or own t. The four `AI.known_regimes.{targeted,one_step}{,.repeated}` rows give eight experimental
differences without records. Supported cases without report records are all G44 medians: law_d.sdr static and dynamic, law_d.tmle dynamic and law_s at horizons 1–3.
Only eligible splits contribute the new terms. G41.ltmle_repeated_classifier has no such difference. Of 222 cases, retry used five folds for G48/G49, the declared runner for T20 and the
first intermediate result for T48–50. Two G65 logistic failures, G68 missing torch, and T16.dose_logit missing dose range remain unread. T49.weighted completed with the longer `weighted` retry.
No claim of exhaustive option coverage. Retry and weighted outputs override the corresponding first attempts.

| displayed contrast | label today → after | X413 before → after |
|---|---|---|
| shared AI, both forms, one or repeated | experimental → experimental | thin_data/few_rows on deciding rows, few_events when scarce → same |
| fixed one-node TMLE hidden_side median | experimental → experimental | thin_data/few_events → same |
| two_stochastic flagged median | experimental → experimental | thin_data/few_events on distinguishing paths → same |
| supported static ate and ordinary G44 above | supported → supported unless existing flag | none by route → same |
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
3. Two stochastic decisions, i=2. V=1.22806e−11, repaired SE=.00091647 and limits [−.00179682,.00181782] for truth .000126. Length grows 263-fold here.
   At i=24 it grows 298-fold, the maximum. Main gives 1.1% of the first-order length there, the repair 3.21 times that length. Even one-decision AI i=4 has T=.000053343 and .000028212 in two splits.
   Merging their points first would lose both records.
   The several-decision rule is the same reducer applied after a different split gate.
   Below the gate a positive raw T does not become part of C_j. For example take equal points,
   V=(1,4,9) and raw T=(8,1,1). Only the first split crosses, so the median factor
   is below 1.3 but the complete median is 9. Gating after aggregation would give 4.

[Length ratios](evidence-review/price.txt), median (range) over the same 100 fits per law.
The benchmark is 3.92 times the true first-order SE in §2a.1. The repaired length typically matches main's first split.
With two decisions the typical length is still over four times the benchmark.

| numerator / denominator | two decisions | one decision |
|---|---:|---:|
| repaired median / main median | 6.14 (1.86–298) | 1.59 (1.18–5.16) |
| repaired median / main first split | 1.00 (.53–1.85) | 1.00 (.67–1.45) |
| repaired median / benchmark | 4.31 (2.52–9.47) | 1.64 (1.14–2.44) |
| main median / benchmark | 1.03 (.009–2.29) | .93 (.37–1.66) |

### 4. What ends the row?

Stop without shipping if the independent reconstruction disagrees, the oracle cannot repair the deficit, an ordinary user loses inference or support, or the screen clearly fails.
Diagnose before any new declaration. No threshold search.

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
   For implicit X334 require _difference_arms() and no _mover_arms() (:3113–3164), including static arms.
   Preserve :2887–2904 support replacement and results.py:1650–1669 draw restamping.
   No new record or lookup on the coordinatewise median of levels. Use per-draw inputs for contrast().
4. Preserve fitted additions through interval_reference (:5137–5158) once, clearing AI pair context on transported endpoints. Use X352's loss notices for genuinely
   dropped supplements (results.py:1100,1788–1801), bootstrap diagnostics (:2629,2960). Read median provenance as well as _added. Subtracting two AI differences loses their supplements.
   Keep the notice even when the median's _added is zero. Preserve stronger input flags. Subtracting the two levels directly
   uses their own pair instead (§3.2).
   In inference/multiplier.py:1537–1556 use the stored base from item 3 for _critical_std_error on a median,
   before undoing leverage once. Preserve switched and ordinary split paths. Use the full SE for widths.
   Keep the repeated band reading its splits (:1826,1988).
5. Call sites share the reducer. Exercise estimators/base.py:1162,1256,1713,2419, estimators/tmle.py:5690,5916,7050,7091,10000, longitudinal/estimator.py:2977,10065,16757,
   longitudinal/structural.py:2397,5029, sensitivity/_derived.py:73, positivity.py:1782, missingness.py:971. Check eligibility on each split, even for default static arms.

## 4. Tests

Extend tests/unit/test_hidden_flag.py:195, test_hidden_variance_refits.py and test_adaptive_iptw_repeats.py:286. Run alongside test_correlated_contrast_interval.py,
X352 tests and the serialization tests. For exact comparisons use atol 1e−13, rtol 1e−10.
- A. Enumerate W,A,Y under the AI law in §2a. Verify expectation, variance and signed remainder with deliberately perturbed G and R. Check fitted key arrays and curve against
  §2a.3, including nonconstant declared g. Mutate initial/final, omit R, reverse correction, double p or ignore the second residual. Each must fail.
- B. Hand count prefixes with tied weights, raw zero, zero w, skipped level, all-one, no follower and zero-gap groups. Residues up to 1e−11 that differ by fold on predictions of 0 must leave T unchanged, and fail under the relative tie alone. Predictions of 1e−9 and 9e−9 must stay apart. Force separate winning raw, effective and prediction
  cuts by putting an event below the top tie in only that order. Reverse outcome and sign. Check w×100, strata, no shared rows, clusters and status guards against §2a.
- C. Use §2 synthetic triples and even pair, nonzero displacement, all-zero central curve, mixed flags, existing node credit and held nodes. Pin 1.3 and 1.3000000013
  off, 1.300000002 on. Drop a split, gate twice, add node roots as variances or transform after taking the median as failing controls. Keep support/status precedence.
  Fit the second static law in §2a.2 at [index 0](evidence/witnesses.py) (correlations .4043–.4085). Assert supported, implied correlation >.3 in every split, no MOVER,
  and skew limits and inversion even at T=0. Check .3 itself and a mixed triple against the old route.
- D. Assert interval, both tails, inversion, one-name covariance, joint candidate diagonal, band and bootstrap source, leverage and base-only resample. Compare same split repeated
  with itself and a reversed contrast. Keep disjoint MOVER and learned mean controls.
  Call simultaneous_bands directly on two medians, then check the split-based band separately.
  [Seed 5](evidence-review/band.py), rule minus always and the always mean, with multiplier seed 1 must keep the base critical value (about 2.20)
  and use the larger SE (.00361 vs .00095) for width. Dividing by full SE gives 1.96 here.
  A single name cannot detect this error.
- E. Run custom difference, direct fit, altered-bound replay and retarget back, saved reload (estimators/serialize.py:322,347), resampled refit, omitted means and strata.
  Mutate to draw zero's record or pre-retarget weights. Verify summaries and exports.
  Use AI with never, d=S and h=S·1{X>0} ([seed 4](evidence/witnesses.py)), once and with five splits.
  Compare contrast(ate[d], ate[h]) with contrast(ey[d], ey[h]) using subtraction.
  Check equal points per split, then each median from its draws. The first keeps delta inference with the
  dropped-variance notice, the second gets the d vs h calculation. Test against the fitted T
  ([one split](evidence/witnesses.txt) T=3.2392e−5, SE .00110 → .00580).
  Require positive input additions and check the median notice with _added=0. Fail a reader using only _added.
- F. Keep X352 ratio/log, par/paf, mediation, tilt-status and derived-input regressions. Check one-node agreement and several-node signed slopes. Preserve all unsupported statuses.

## 5. Studies

Run probes/inventory.py, replay.py 3, paired.py 150 and audit.py in order, then [static.py](evidence/static.py). For a fresh replay, run a copy of the probes in an empty directory with the support results alongside. [Inventory](probes/inventory.txt) reads registered()
(tests/studies/evidence/registry.py:652), both modules and committed summary, properties, performance and equivalence tables. 252 studies, 430604 rows, 20 candidates by source
and table vocabulary. [Audit](probes/audit.txt) joins changed intervals from declared seed replays to 16 committed primary or calibration cells of four studies. This counts
cells with observed interval changes. It does not count changed coverage indicators or bound the number of affected cells. Missing replicates.parquet and property-replicates.parquet (S) in all four, also sizing-replicates.parquet for AI repeats,
prevent an exact all-draw recount. No full verdict replay. All four studies stand. List those cells under Recorded before in tests/canonical/recorded-before.md and on the corresponding evidence pages.

- adaptive-iptw and adaptive-iptw-repeats, four PD calibration cells each. Rule and stochastic vs never, both forms, replicates 0–2. Committed ratios .988–1.006,
  upper 99% limits ≤1.029. No projected invalidation. Means, missingness and point-only gates do not read these limits. See the arm replays below.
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
  ratio 1.011. Replayed D, S and C primary and calibration and S increment 0–2, I calibration and ipsi_primary 0. No movement for S, C, I or D static there. Unrun gates include bands D/I/S/C/M,
  stability D/I, static rate ladder, M calibration and primary, derived controls and floors. D/I band widths can move with T. No evidence for a failed verdict.

[Static and regimen replays](evidence/static.txt), declared replicates 0, 1 and 2 in each set below.
Of 66 fits only D dynamic moved (both estimators on all three draws, length ×1.0050–1.0056).
No additional cell identified. The other 16 candidates stand. No indication that a passing verdict is false.

| study | fits checked |
|---|---|
| repeated-crossfit-tmle | binary and continuous primaries, correctly_specified calibration |
| adaptive-iptw-repeats | known_arms_repeated primary and both pd_repeats arm calibrations |
| longitudinal-repeated-crossfit | D LTMLE and SDR, S and C primaries, calibration_c |
| structural-nested-mean-repeated | s2, h, p, m primaries |
| ctmle-oat-per-arm | binary_repeats__correctly_specified, inference withheld |
| ctmle-oat-per-arm-parametric-crossfit | repeats group |
| longitudinal-repeated-outcome, longitudinal-repeated-sdr, longitudinal-repeated-ipsi | censored_repeated_outcome for the first, repeated_folds_1 and repeated_folds_5 for both others. One split each |

[Cell index](probes/cells.txt) lists cells and support references. Every gate outside these fitted sets and every floor remains untested.
The source filter can miss indirect calls. Repeat the inventory on merged code, including X352 ratios.
Add any further moving cells to recorded-before.md and their evidence pages. Rerun only to fix a study or on strong evidence against its verdict.

### Screen

Commit draws after implementation review. No new registration. The thin laws alone cannot detect the omission.
In [200 draws per law](evidence-review/screen.txt) main covered .935–.950 and only 0–12.5% of fits
had an addition in any split. Keep those laws for X413 and test the fault separately.

Use the laws and fit settings in [smoke.py](probes/smoke.py) for ordinary and thin and [fault.py](evidence/fault.py) for the fault.
Replace their development seeds and read the built intervals.
For each j and law use NumPy default_rng([39638402,i,j,law]), i=0…999, law=0,1,2 in that order.
Draw the split seed first as in fresh(). Fit once per draw. Read each of the ten comparisons separately at 95%.

| j, fit | ordinary | thin | fault |
|---|---|---|---|
| 0 targeted AI, 1 one_step AI, n=4000 | P(S)=.5, risk in S .3 | .25, .1 | .05, .1 |
| 2 TMLE, n=6000 | two_ways, two minus one −.0114 | hidden_side with risks .16/.05, rule minus always −.011 | original hidden_side, .03/.05, +.002 |
| 3 LTMLE, n=3000 | policy_pair, c._policy_truth() | two_stochastic with risks 01=.014, 10=.024, truth .0014 | original two_stochastic, .0007/.0016, truth .000126 |

AI has g=.1, risk .2 outside S, five folds. Compare S and .9S against never (truth 0),
first split and median of five for each form. For j=2,3 take the median of three two-fold splits.
Keep the original outcomes on fault laws. Record points, SEs, limits, misses by side, split additions,
statuses, cautions and failures. Count withholding separately.

- Ordinary coverage ≥.925 over all attempts (unavailable counts as a miss). Require mean SE divided by sample SD
  of estimates in [.93,1.07]. Use paired available rows. Diagnose missing pairs or undefined spread before clearance.
- Thin coverage ≥.90 among shown fits without a caution under frozen X413 rules. Also report all shown.
  Await missing caution counts. Fewer than 200 silent fits is inconclusive.
- Fault coverage ≥.925 over **all shown fits**, including cautions. On those same draws main's upper
  95% Wilson limit must be below .90. Reproduce §1 main from the same fits, before the AI addition or skew
  change and with the old median variance and reference (influence.py:6182,6230). Check against main on development data.
  Require matching display status. Investigate any loss or failure before clearance. Also report skew alone with T removed.

Require the whole uncertainty interval strictly inside the allowed range. Use two-sided 95% Wilson limits for coverage. For the ratio use 95% percentile limits from 9999 paired resamples
of point and SE, seed [39638403,j,law,coordinate,stage], sorted names from zero, first split before median,
stage 0 then 1. An interval wholly on the wrong side stops the screen.
Touching or straddling a threshold is inconclusive. Confirm only unresolved checks once on 3000 independent
draws (i=1000…3999), same rules, no pooling. Return remaining ambiguity for review.
Diagnose a clear miss before repair or registration. Require disjoint confirmation before claiming a shortfall.
Follow guide/studies.md on red cells. Never relax a floor or add draws to rescue one.

[Exact binomial probabilities](evidence/limits.txt) from [limits.py](evidence/limits.py), conditional on the indicated
denominator. Each row gives the chance of clearing that check at its boundary and at a design rate.
Overall probabilities include confirmation only after ambiguity.

| check | hits to clear at 1000 / 3000 | boundary, first / overall | design rate, first / overall |
|---|---|---|---|
| ordinary or fault repair | ≥942 / ≥2804 | .925, .0208 / .0422 | .95, .8894 / .99999 |
| thin, if all silent | ≥919 / ≥2733 | .90, .0231 / .0445 | .935, .9802 / >.99999 |
| fault main | ≤881 / ≤2667 | .90, .0278 / .0518 | .86, .9769 / >.99999 |

At .98 repair and .86 main with all fits shown, the chance of clearing both fault checks at 1000 exceeds .976
by the union bound, without assuming independence. Across ten such pairs the bound is .768 initially and >.99999 after confirmation.
A .90 repair clears the .925 check with probability
.00000136. These are per comparison. At 200 silent fits require 189 hits.
For roughly normal estimates and stable SEs the ratio's half-width near 1 is about .044 at 1000.
Even a ratio outside roughly .975–1.025 but inside the target range often needs confirmation.
[Ordinary ratios](evidence-review/screen.txt) were .989 (200 point fits) and 1.020 (1300 longitudinal).
At 1.020 the approximate chance of clearing on 1000 is .57, on a fresh 3000 .96. Use the bootstrap to decide.

[Development hits](evidence/fault.txt), root 39638971, i=0…119, 120 shown per comparison.
Each entry gives main / skew alone / repair. These draws have no vote in the screen.

| comparison | first split | median |
|---|---|---|
| targeted S | 100/101/120 | 101/101/120 |
| targeted .9S | 101/101/119 | 101/101/119 |
| one_step S | 97/100/118 | 98/99/117 |
| one_step .9S | 101/101/119 | 101/101/119 |
| hidden_side | — | 101/101/120 |
| two_stochastic | — | 85/87/120 |

[Ordinary and thin timings](probes/smoke.txt) give .94 CPU-hours. Fault draws took 1.023, 1.138, .175 and .340
CPU-seconds by j, adding .74 hours. Estimate 1.68 CPU-hours for 12 sets of 1000 and up to 5.05 more
for confirmation (6.74 total rounded up). Reserve twice that for timing variation and resampling.
One thread per set, at most two at once, peak measured 257 MiB each. Registered reruns cost zero.

## 6. Plots and assessment

No new public result class, method, engine, target family, estimand, support-key value, KINDS entry or plot matrix row. Existing estimate plots, refuters, validation and sensitivity keep
availability. Exercise a forest display, interval-dependent refuter, positivity sweep, summary and frame against the repaired limits. Curve diagnostics keep their inputs. No additional sweep exemption or plot capability is needed.

## 7. Docs

Update docs/technical-reference/inference.md:137–287, adaptive-iptw.md:207,491, method-evidence/{adaptive-iptw,adaptive-iptw-repeats,adaptive-iptw-pairing,repeated-cross-fitted-longitudinal}.md
and the median, covariance, contrast and variance-source docstrings. State assumptions, user responsibility for learner validation, limits and screen results. Remove stale
omission language. Explain the .3 boundary for eligible static arms, unchanged support, and why a repeated
ate can widen at unchanged SE. Give the first-split and benchmark comparisons in §2a.3 and the cost on thin data.
Show which subtraction retains the check and how a direct band uses the base.

## 8. Order and dependencies

Wait for independent reading of this plan and merge of X352. Use its common helper, signed slopes,
natural-course records, median provenance and transform readers. Leave tilt and scoring decisions to X352.
Build X396's AI records and X384's extension to implicit differences and several decisions together.
Test any part X352 already covers. X413 owns cautions. Review the implementation before launching the
screen. Withhold new coverage claims until the screen has a reading.
