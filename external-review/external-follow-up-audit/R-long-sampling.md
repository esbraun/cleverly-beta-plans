# R longitudinal sampling declaration

- Auditor: Codex, workstream R. Design only, 2026-12-19.
- Library: `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. No wheel check.
- Machine: no run. Record the environment for each released GCP assignment.
- Status: [pilot brief](briefs/R-long-sampling-pilot.md) awaiting independent review.
  [Probe](probes/R/long_sampling.py) exposes the excluded pilot only. No
  main, historical replay or confirmation execution is authorized here.

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| [X164-F5](../library-audit-2026-12-06/findings/X164-F5.md) | Open. Rerun q05 at the new default and both historical numeric bounds. | At n=8,000 specify the exact resolved pair numerically. Test whether interval selection changes while the estimate and diagnostic stay fixed. | — |
| [X165-F10](../library-audit-2026-12-06/findings/X165-F10.md) | Open. Preserve all original attempts. Estimate coverage conditional on receiving inference using an independent enriched stream. | Change only c to 4.0. The separate deterministic three-row recoding in [R-continuation](R-continuation.md) already has a witness. | R-101 for recoding only |

## X164 source, truth and instrument

Read the historical plans tree at `778d1171348a096761655f646b39b4fef8f806c3`,
`rows/X164/`. The probe transcribes `probes/_law5.py` (blob
`28a72db3b1d8cc6c21dc4c9eed03e11756f32da5`), `probes/q05_a1_gbounds.py`
(`583d03f01d67f4a352b68e0769914b3396432b68`) and the dense fits of
`studies/a1_driver.py` (`fbee11733f657486c9b4121dae9c7c9e0b6c3e28`).
Earlier q05 reported about 0.92 coverage on the never level under the old
default. Its five-fold diagnosis had 400 draws. The pin has since changed
the default and can withhold intervals. See
`docs/technical-reference/longitudinal-tmle.md:119–169` and
`src/cleverly/longitudinal/estimator.py:5336–5421`. The docs already
acknowledge poor 2k coverage and warn that a displayed interval is unvalidated.
Don't report those limits alone as new. The pinned study
`tests/studies/cumulative_bound_rate.py` and its committed readings supply
planning inputs only.

Use independent N(0,1) W per person, Y0=A0=0. For t=1,…,5 draw
conditionally independent Bernoulli innovations in this order, with
s the logistic inverse and g clipped to [f,1−f].

* L has probability s(.3 W + .6 Yprev − .4 Aprev − .2).
* A has probability g = clip(s(b + .5 L + .4 Aprev + d W)).
* Y has probability s(−.5 + .8 A + .5 L + .9 Yprev + .3 W).
* C means retained, probability 1−s(−3+.5 L). Hide this Y, future L,A,Y
  and set this and subsequent C to zero on departure.

A1 uses (b,d,f)=(−.2,−.3,.1). Dense always and dense never use
(1.8,−.3,0) and (−2.6,−.3,0), fitting only the favored regime. Rare
uses (.6,−.6,.06) as in the pin's `_cumulative_bound_rate_law.py`.
Record the true treatment × retention product among each regime's
uncensored followers, including their count, largest inverse and share
below .01. Don't assume an extreme weight occurs.

Target E[Y5] under all ones and all zeros with retention set to one, and
their difference in that order. Treatment and retention factors vanish
under intervention. Enumerate all 1,024 binary L,Y paths per regime
at each of 96 standard-normal Gauss–Hermite nodes. Verify total mass and
each mean to 1e−11 against a separate forward recursion on P(Yprev=1|W)
with composite 48-point Gauss–Legendre integration on ten equal panels
spanning [−10,10]. Omitted normal tail mass is below 2e−23. Removing
the Y lag in the outcome equation must shift the never mean by >.01.
No reliance on the old 4M-draw simulated truth.

Fit the historical Repeated(Y1…Y5), W baseline, L at each visit, C
retention, never reference when both regimes are fit. LogisticRegression
(max_iter=1000) for treatment, censoring and outcome and LinearRegression
for pseudo-outcomes. No simultaneous intervals. Fully cross LTMLE/SDR and
one/five folds in each row. Seed the fit as the frame. Pair arms on the
same generated data and split. Compare omitted g_bounds (auto), (.01,1)
(old), (1e−6,1) (small) and the numeric twin (explicit) of
auto = (min(.01,5/(√n log n)),1). Check the latter in the returned config.
Check small actually leaves all scored prefixes alone before calling it
nonbinding. Record every horizon-five label, reason, status, warning type,
point and plug-in SE and interval. Read public CI and SE where issued.
On withholding require CapabilityError from both accesses.

Reconstruct T1 as a raw-versus-bounded discrepancy on >5% of the scored
rows at any node of the horizon-five fit. Reconstruct T2 for auto when
a scored bounded prefix falls below .01 and the parameter's centered,
squared influence values have population SD divided by their mean and
√n above .125. A contrast reads either regimen and inherits either
level's withholding. Record other applicable statuses separately.
Auto and explicit must agree exactly in point and diagnostic SE and
limits, as must auto and old at n=2,000. An issuance difference under
T2 alone is expected. Check whether treating the diagnostic as issued
changes the counts on at least one withheld fit. A missing witness
leaves the withholding check inconclusive.

## X165 source, truth and sampling frame

Read [r04b](../library-audit-2026-12-06/evidence/X165/probes/r04b_snmm_weak_warned.py)
(blob `5f1dcc25cab4c9fb7d7396c099a15db137430c3d`) and
[the original floor plan](../library-audit-2026-12-06/evidence/X165/fixes/F10/plan.md).
Preserve its n=2,000, five folds, StructuralNestedMean with always a=1,
reference n=0, no node-one modifier, A1 at node two, Gaussian outcome,
GLM outcome and binomial GLM treatment learners. For independent standard
normal W,U,V and independent Bernoulli innovations draw in r04b order

* W, then A1 with probability s(W), L2=W+A1+U,
* A2 with probability s(.5 L2 + c A1), and
* Y=W+L2+A1+(.5+.7 A1) A2+V.

Weak is c=6.4, milder c=4, dense c=0. Setting the treatments to a,b
gives 2W+U+V+2a+.5b+.7ab. Thus the node-one blip at future reference,
node-two modification and intercept and a-vs-n contrast are 2,.7,.5,3.2.
Check by four potential outcomes at each of three noise vectors to 1e−13.
Evaluate against these original targets even when inference is selected.
This measures the shipped workflow under this law, without assuming
all intermediate GLM regressions are correctly specified.

Let K count A1=1,A2=0. For a saturated binary cell with counts u,v,
information equals uv/(u+v). Check both node-two cells and the node-one
marginal using the counts independently of the estimator. For K=1…5 the
weak cell has strictly less than five rows of information. A missing level
fails identification first. See `src/cleverly/longitudinal/structural.py:2844–2865,3032–3109`.
Hence any valid reported slope for the original two-level model requires
K≥6. This condition is necessary only. Keep every residual refusal, including
training splits, learner failures and other cells. Do not disable any floor.

An ordinary attempt has K~Binomial(2000,p) with
p=E[s(W)s(−.5(W+1+U)−6.4)]. Compute p by the two tensor quadratures
above, require agreement to 1e−14 and agreement of the binomial tail to
1e−12. Planning p≈.000515 and P(K≥6)≈.00068, so even 200 historical
attempts have expected eligible count below .14. The 47 earlier successes
predate this floor. Do not estimate coverage from them or try seeds until
enough fits succeed.

For a separate **tail** stream draw K from that binomial conditional on
K≥6 by normalizing its masses from 6 through 2,000. Draw iid original
histories in batches of 8,192. Keep the first K hits and first 2,000−K
misses of the cell indicator, shuffle uniformly and then draw fresh V.
Stop with an infrastructure error after 100 insufficient batches. Conditional
on the indicator vector the two lists are independent samples from their
respective conditional laws. The shuffle gives the uniform placement
conditional on K. Thus the stream samples the desired conditional law
to quadrature accuracy, without changing c, forcing A2 or selecting
learner success. For an issuance event I implying K≥6,
P(cover | I,K≥6)=P(cover | I) and P(I)=P(K≥6)P(I | K≥6).
Use the product also for supported issuance and acceptance when the same
implication holds. A counterexample below six invalidates this inference
and requires separate review. Never pool conditional and ordinary samples.

Compare the empirical K=6 share with its computed conditional probability
using an exact two-sided binomial check at .001 as an integrity flag.
A sampler stuck at six must fail this check. Use separate fixed K=5
and K=6 histories as boundary controls. The former must refuse by name
and the latter must exercise the estimable side. A minimum-count rule
u,v≥5 would incorrectly pass K=5 when the other cells are adequate.
Keep warning counts, especially PositivityWarning, and all four estimates
on each success. Earlier agent evidence R-101 concerns a different design.

## Proposed main sample, fixed in advance

No pilot observation enters these streams. Separate historical replays
are for fidelity only. Reuse the published q05 seeds 220000…220799 for
32k A1 auto, old and small under both estimators and folds, retaining
the first 400 five-fold LTMLE observations as a separate historical slice.
Do not judge that slice. Rerun the 200 original r04b attempts with fit
seed i and data seed 500+i, i=0…199. Report their flow counts and named
exceptions. No historical observations enter the fresh gates.

For the prospective independent rows below, i=0…R−1, data seed = base+i.
X165 fit seed is data seed + 1,000,000. For confirmations add 5,000,000
to both seeds and use i=0…4R−1. Rows have disjoint ranges. Do not pool
attempts across methods, folds, estimands, arms or stages.

| law | n | bounds or selection | R | base |
| --- | ---: | --- | ---: | ---: |
| dense always | 2,000 | auto, old | 2,000 | 30,000,000 |
| dense never | 2,000 | auto, old | 2,000 | 30,100,000 |
| A1 | 2,000 | auto, old | 2,000 | 30,200,000 |
| A1 | 8,000 | auto, old, explicit | 3,000 | 30,300,000 |
| rare | 8,000 | auto, old | 2,000 | 30,400,000 |
| A1 | 32,000 | auto, old, small | 4,000 | 30,500,000 |
| A1 | 128,000 | auto, old | 3,200 | 30,600,000 |
| SNMM weak | 2,000 | tail | 4,000 | 30,700,000 |
| SNMM milder | 2,000 | ordinary | 4,000 | 30,800,000 |
| SNMM dense | 2,000 | ordinary | 2,000 | 30,900,000 |

Historical study readings suggest about 79–81% auto issuance at 32k,
about 21–23% old there, 96–97% auto at 128k and only about 2% auto
at 8k on never. Rare may withhold almost everything. Those are design
inputs from the pin's `tests/canonical/cumulative_bound_rate/readings.csv`,
not observations on these streams. At the latter rungs assess refusal,
withholding, diagnostic calibration and RMSE even where public coverage
is unavailable. The numeric twin at 8k offers a direct T2 control.

## Readout, alarms and power

* Reconcile all planned IDs before looking at estimates. Distinguish
  attempted, named refusal, crash, returned, withheld, issued, supported
  issued and experimental issued per target. No silent drops or redraws.
  Nonfinite, missing or reversed intervals and unexpected exceptions
  require inspection before inference. Give warnings by class and by
  issuance. Use unrounded inclusive CI limits. Never count a withheld
  diagnostic as an issued interval. Show the same readings on all
  successful plug-in diagnostics, distinctly labelled, to compare with
  the original failure. Report strata by warning descriptively.
* For each rate with denominator m report count, estimate q, MCSE
  √(q(1−q)/m) and 95% exact binomial limits, including endpoints.
  Multiply tail-conditional issuance rates, errors and limits by P(K≥6)
  for unconditional issuance. **No coverage judgement or coverage rate
  below 500 independent eligible intervals**. Report the available
  denominator and gap. No claim of clearance on fewer than 1,600.
* Primary alarms use only supported issued intervals. Test never and
  contrast for each estimator and fold on A1 at 2k auto, 8k all arms,
  32k all arms, 128k both, and rare 8k auto. Test all four SNMM targets
  on tail and milder. This is 88 comparisons. At m≥500 let h be the
  largest success count with Binomial(m,.95) lower tail ≤.0002. Signal
  when successes ≤h. Near means within √(.95×.05/m) of h/m on either
  side. For every near result commission one separate reviewed fresh
  4R confirmation of the affected cell with its paired controls. Report
  both. For near results require the fresh test itself to signal. No
  third look, pooling or new targets from the confirmation. This bounds
  family false alarm probability by .0352 for two looks by union bound,
  conditional on iid attempts with the stated coverage null. Other
  strata, dense controls, always levels and old rare are descriptive.
  Compare any signal with point-of-use warnings and known limits before
  assigning severity.
* At m=500, 1,600 and 3,200, nominal MCSE is .00975, .00545 and .00385.
  The exact cutoffs are 455, 1,486 and 2,994. First-look signal
  probabilities at true .92 are approximately .226, .911 and .9996
  respectively. Under the .95 null each gate passes with probability
  ≥.9998 per look. These are statistical operating characteristics,
  not the chance that the route will issue enough intervals.
* Report bias (sample mean error), sample SD, mean SE, SE ratio
  (mean SE/SD), signed standardized bias and RMSE on the same subsets.
  Bias MCSE is SD/√m. For SE ratio, standardized bias, RMSE and their
  paired differences report bootstrap SD and percentile 99% limits
  from 10,000 resamples of whole attempts within each row, RNG
  default_rng(base+2,000,000), adding the same confirmation offset.
  Preserve pairing, reapply subset masks in each resample and flag
  undefined denominators. For paired coverage differences use SD of
  within-draw indicator differences/√m on the common subset. Never
  interpret a difference between selected groups as a paired effect.
* Separately tabulate the historical repair targets at 32k and 128k
  for never and contrast, namely coverage ≥.935, 99% SE-ratio limits
  inside [.93,1.07] and |bias|/SD ≤.1. Mark overlap of a target with
  uncertainty unresolved. At 2k, 8k and rare report paired diagnostic
  coverage and RMSE auto versus old, noting deterioration beyond two
  paired MCSE, and separately public coverage if estimable. These
  historical comparisons are descriptive, with no new inferential
  findings based on them alone.
* Controls for every otherwise reassuring reading use the same draws.
  Halve both CI distances to the estimate and halve each SE. Require
  the coverage alarm on this mutation and a 99% SE-ratio upper limit
  below .93. Add half an empirical SD to every point and require
  absolute standardized bias >.1 with a 99% interval excluding the
  acceptable band and greater RMSE. For paired RMSE double auto errors
  and require deterioration by >2 paired MCSE. At 32k require old
  plug-in SE ratio below small on never by >2 paired MCSE for each
  estimator/fold, with no clipping in small, to attribute a difference
  to the bound. Inspect dense and always comparators for a broader
  failure before attributing specificity. A control that cannot show
  its target failure makes that comparison inconclusive.

## Release and resources

Pilot gate, environment and stop rules are in the [brief](briefs/R-long-sampling-pilot.md).
Before a main release use the slowest pilot attempt per law, n, arm,
method and fold × planned count × 1.5, plus measured startup and
upload costs. For an 8-core VM allow at most seven single-threaded
fresh worker processes, limited further so 1.5 × worker high-water
RSS × concurrency plus supervisor and system footprint leaves ≥3 GiB.
Remeasure concurrent peak including children and guard available
memory before and during work. Verify launch and transfer overhead
and parallel throughput in a reviewed excluded preflight if needed.
Reserve the full fourfold confirmation cost per affected cell before
its dispatch. No budget-driven lowering of m or precision.

Freeze deterministic nonoverlapping attempt ranges sized to ≤45 minutes
projected wall per probe, cap at 55 minutes and leave lease and transfer
reserve. Use compact per-attempt records with all masks and a warning
dictionary. Upload immutable checksummed partials at least every five
minutes and each completed block. Commit and push checkpoints as they
arrive. Reconcile exact IDs, hashes, duplicates and failures before
resuming unstarted IDs after restart. Keep foreground sleep-and-check
polling every few minutes throughout execution. Separate reviewed briefs
must give frozen revisions, exact ranges and commands, output paths,
recovery and status checks. No registered regeneration or library edits.
