# X314 boundary design and decision rule
Rev 1, 2026-12-24

Prospective design for findings 2–6 of the [independent review](independent-plan-review.md).
Resolve the bound and solver review first. Obtain independent review and clearance of the
[hold](../../guide/process.md#holds) before any new launch. Each phase needs a pinned
design, design tests, clean review, independent streams and a separate run-only brief.
No old forecast, pilot or shard brief qualifies a new design.

## What a count can measure

For one observed arm let $x$ be its signed corrected coefficient $k$ or the separate
calibrated inverse weight $h$ from the plan. Write $m$ for arm size,
$\pi_i=x_i^2/\sum_j x_j^2$, $c=1/\sum_i\pi_i^2$ and $T^2=1/c-1/m$.
Freeze the design and coefficients. Suppose the errors $e_i$ have conditional mean
zero, common positive variance $\sigma^2$, common fourth moment $\kappa\sigma^4$
and independent squares. The uncentred contribution $V=\sum_i x_i^2 e_i^2$ satisfies

$$
E(V\mid x)=\sigma^2\sum_i x_i^2,\qquad
\frac{\operatorname{Var}(V\mid x)}{E(V\mid x)^2}
=(\kappa-1)\sum_i\pi_i^2=\frac{\kappa-1}{c}.
$$

Linearizing the square root gives relative SD about $\sqrt{\kappa-1}/(2\sqrt c)$
for this component of the SE. The difference of the weighted and flat averages of
$e_i^2/\sigma^2$ on the **same rows** has variance
$(\kappa-1)\sum_i(\pi_i-1/m)^2=(\kappa-1)T^2$. Thus $T$ omits the flat
sample's own uncertainty. At $\kappa=3$, $c=20,64,100,200$ give about
16%, 8.8%, 7.1%, 5% relative SD. For Bernoulli risk $p$, summing the two centred
fourth powers gives $\kappa=1/[p(1-p)]-3$. At $p=.2$ or $.8$ the 7% working
count is about 115. At $.5$ the squared true residual is constant. None of these
calculations equates SD to bias, a 7% ratio band or a coverage guarantee.

With heterogeneous independent errors the relative variance becomes
$\sum_i(\kappa_i-1)(x_i^2\sigma_i^2/\sum_j x_j^2\sigma_j^2)^2$.
Fitted residuals, shared training folds, estimated coefficients, centring, leverage,
covariance and other curve terms can all change the answer. Only $k$ multiplies the
residual in the delivered curve. The $h$ check looks for support hidden by the fit.
It has no direct variance interpretation for that curve. Neither check detects
arbitrary bias or a failed constrained solve.

## Fixed candidates and readings

Retain every old decision and apply the existing 20 cross-fit or 160 in-sample
minimum to both vectors, handling unavailable inputs explicitly. Call this base B.
On every required arm, draw and vector compare two additional rules with
$C\in\{48,56,64,72,80,96,112,128\}$.

- F warns for $c<C$. Its score in count units is $z=c$.
- E warns for $T>1/\sqrt C$. Its score is $z=1/T^2$, with infinity for flat
  nonzero weights. Compare squared values in code. Equality clears the extra rule.

Take the minimum $z$ across all contributing vectors and arms for each target.
The grid spans both sides of the Gaussian 7% working example and counts near the
upper end of the pilot's sparse region. Include old, old plus calibrated minimum
only, B, the .07 rule, each vector alone and both families on **the same fits**.
Keep the independent bound flag under every mutation. No candidate changes
a leverage adjustment, bound or interval. A small flat arm can trigger F. Its text
should give the small effective count without asserting unequal weights or a known deficit.

Record actual sparse and bound reasons, strongest status, support class, experimental
and withheld shares, intersections and transitions from the pre-change report.
A component counts as detected only when the user receives its reason, including
under a stronger status. A bound reason alone earns zero sparse detections. Clear
means a shown eligible interval with no sparse, bound or superseding qualification.
Never count all remaining fits by subtraction.

Use both scales, delivered coverage, signed bias/SD, widths, quantiles, mean, RMS
and median SE divided by the **same subset's** empirical point SD. Show all, flagged,
clear and discordant groups. Tabulate $c$ and $1/T^2$ separately at
20, 40, 60, 80, 100, 140, 200, 300, 400 with left-closed bins and a separate flat
bin for $T$. Split by law, arm, source, $m$ below 150, 150–499 or at least 500,
contract, exit and final convergence. Show marginal tables before intersections.
Report within-law spread of log SE and median absolute log deviation of SE from
the law's all-draw SD. Never pool laws' points for a sampling SD.

Use exact two-sided 99% binomial intervals for individual rates and nested gains.
For other differences resample complete independent draws in 10,000 paired replicates
within each law, retaining both bounds, targets, rules and every exit. Reselect
subsets and recompute both spreads at each resample. Keep common indices for paired
contrasts including differences of ratios and coverage. Show both directions of
discordance. Degenerate or empty readings stay unresolved. Missing required readings
fail. Never narrate undercoverage from fewer than 3,000 independent eligible draws.
Development intervals are pointwise diagnostics after searching.

## Development before selection

Commit the full matrix of generators, fits, guards, bounds, truths, sizes, streams
and analysis first. Use new nonzero fixed-length keys by stage, cell, draw, fold
and bootstrap. Check collisions against earlier streams and the independent review.
Only deliberate pairs share samples. Smoke at least two per group. Count all attempts,
record failures and investigate before selection. No redraws or trimming.

**Standing impact audit.** On 400 new draws per distinct affected specification
of the eleven records in [the audit](evidence-audit.md), reproduce each registered
law, size, fit settings, target and scope including property ladders and misspecification
cases. Worst binomial SE is .025. Freeze a crosswalk from registry to specifications
and back. Deduplicate only identical fits, retaining downstream targets, bands and
contrasts. For D2 include original, placebo and stale-row refits. Report per-trial
rates and resample whole trials for refit shares. Verify selection, suppression and
configuration stability. Publish old, .07 and selected rates, incremental rates,
clear yield and uncertainty by specification. Investigate eligibility losses of
at least ten percentage points and any change to a verdict under the rerun rule.
These new development measurements leave historical records intact.

At library `fc4b3f216c0` check at least the following sizes. Paths below are under
`tests/studies/` unless stated otherwise.

| Registry group | Sizes and anchors |
| --- | --- |
| Canonical binary and both binary foldwise records | 500, 1,000, 1,500, 2,000, 3,000, 4,500 and 6,000 as applicable. See `canonical_drtmle.py:45–60`, `drtmle_properties.py:22–57`, `drtmle_foldwise_properties.py:166–173` and `drtmle_foldwise_n1500.py:95–114`. |
| Canonical and foldwise multi-arm and stratified records | 2,000 plus applicable 4,000 and 8,000 ladders. See `canonical_multi_arm_drtmle.py:36`, `multi_arm_drtmle_properties.py:79`, `multi_arm_drtmle_foldwise.py:86`, `canonical_stratified_drtmle.py:50` and `stratified_drtmle_foldwise.py:107,194`. |
| One-wrong, small-sample Wald, default bands, point refuter | 1,000, 4,000 and 16,000 where applicable on L, Wald DR at 2,000 and 4,000, bands at 3,000 and 2,000, D2 at 2,000. See `drtmle_one_wrong_properties.py:84–90`, `small_sample_wald.py:368–377`, `default_bands.py:129–143` and `refuter_calibration_point.py:113–134`. |

**Ordinary use.** On 3,200 distinct development draws per setting use the canonical
both-correct pooled and foldwise fits at 1,500 and 3,000, and the independent review's
normal law at 1,000 and 2,000. For the latter use independent standard normals,
treatment logit $.8W_1+.4W_2-.4W_3$, outcome logit
$-.3+.5A+.6W_1-.4W_2+.3W_3$, correctly specified logistic fits with
$C_{\rm fit}=10^4$, linear signed reductions, logistic reduced treatment, shipped
foldwise defaults and automatic bounds. Verify both logistic-normal arm truths by
independent quadrature orders as for S. Retain canonical numeric bounds and fold
protocol for the canonical fits.

**Count grid.** Use D's Bernoulli table fit with both guards, $P(v=1)=f$,
treatment probabilities $(p,b)$, risks $(.2,.8)$ in both arms, EY1 $.2+.6f$
and ATE zero. Use numeric bounds $(10^{-4},1-10^{-4})$. For
$(n,f,b)=(4000,.30,.75)$ and $(2000,.025,.60)$ take
$d=20,32,40,48,56,64,72,80,96,112,128,160,200,300,400$ and solve for $0<p<b$ with

$$
d=n\frac{\{(1-f)/p+f/b\}^2}{(1-f)/p^3+f/b^3}.
$$

This is the treated inverse-weight count at expected frequencies. The derivative
is positive since $3[(1-f)/p+f/b]>2p^2[(1-f)/p^3+f/b^3]$.
Check each root and both arms independently. Expected treated sizes are
$n(1-f)p+900$ and $n(1-f)p+30$. The compact design has 20 expected high-stratum
controls, 18 and 16 in the training complements. Record all splits, crossings and
fallbacks. The broad design varies $c$ with little flat subtraction. The compact
one can give similar $c$ but much smaller $T$.

Use 3,200 independent development draws per setting. Add S with its original
allocation, fit and outcome at 8,000 under the same loose numeric bound, solving
for the low propensity at $f=.3,b=.9$ for $d=32,48,64,96,128,200,400$.
This checks transfer beyond the two-bin fit. Require measured treated median
counts spanning 20–40, 40–80, 80–140, 140–250 and 250–450 in both table designs
and actual mass on both sides of any retained cutoff. Verify every contract.
Require a 99% lower bound of .99 on inactivity in each grid setting used for
selection. Keep exceptions in all-fit results and show inactive subsets separately.

**Stress and controls.** Use 3,200 new paired S draws at each of 4,000, 8,000
and 16,000 with shipped automatic and fixed loose numeric bounds on identical
samples, folds and learner seeds. Use 3,200 each for SW, D and W at 8,000 under
their shipped automatic bounds. Keep the plan's original parameters.
Cross-tabulate paired contract transitions, truncation shares, final scores,
point differences, log SE ratios between fits, widths, coverage, stalls, extremes
and component reasons. Report paired changes overall and by contract transition.
This compares bound policies. Conditioning on exits cannot isolate causal effects.
Bypass identity compares fits **within** one bound policy. A fit under the other
policy can change its estimate.
