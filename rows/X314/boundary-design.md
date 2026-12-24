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

## Freeze one rule, then test it independently

Use only the development block for selection. The following screen is deterministic.
All requirements apply to EY1 and ATE separately.

1. Require observed sparse reason frequencies at least .995 on S at 8,000 under
   **each** policy and SW, incremental frequencies at least .60 beyond old plus
   calibrated minimum on both S policies, clear yields at least .995 on D and W,
   and at least .75 on the canonical foldwise both-correct 1,500 fit. Require
   99% lower limits of at least .99 on loose S inactivity and on simultaneous
   inactivity and sparse detection there. Check the shipped S contingency table.
   The tendency to flag in the absence of a bound warning must be measurable.
   If that stratum is empty under the shipped policy, limit that claim to loose S.
2. Screen for leakage. Across the grid, S ladder and ordinary both-correct cells,
   investigate every clear subset whose 99% upper endpoint is below .93 for
   either inference-scale ratio or below .92 for coverage. Reject a rule with a
   confirmed material shortfall left clear. Require the D, W, moderate and upper
   boundary calibration point readings inside their respective bands on all
   and clear draws. Below 3,000, treat coverage signals as unresolved and require
   fresh confirmation before relying on them. Report both the observed ratios
   and their precision in **every** bin, including ones without a resolved deficit.
   Never infer that an individual interval was short from a group error.
3. Find broad table cells below and above $C$ using each target's observed median
   $z/C$ in $[.60,.90]$ and $[1.10,1.50]$ respectively. Require observed
   frequencies at least .90 for the low detection and .85 for the high yield
   defined below, and .70 for each near-boundary switch. Among eligible pairs
   minimize the sum across targets of absolute departures of the low and high
   medians from .75 and 1.30. Break ties by smaller low then smaller high $d$.
   Freeze the two **laws**, never a selected subset of future draws. Show the
   corresponding error and coverage gradients, the same readings on the S grid
   and the fits lost or rescued by each mutation.
4. Take the smallest surviving $C$ in each family. This maximizes clear yield
   among nested feasible candidates. Prefer F. E requires additional evidence
   from a compact setting with measured median $c$ within 20% of the broad low
   cell's median. Require E's clear yield at least .85 there and a paired 99%
   lower bound of .10 on its gain over the best feasible F. If no F survived,
   compare against every F satisfying step 1's stress detection requirements.
   Require calibration point readings inside the bands on all, E-clear and
   the E-clear group additionally warned by F at E's $C$. Require the separation
   test below in development. Choose the compact cell with the largest minimum
   gain across targets and comparators, breaking ties by smaller $d$. Freeze
   this comparison for fresh gated confirmation. A classification difference
   alone gives no reason to prefer E.

If F is chosen, still report matched compact and broad disagreement and errors
against E, .07 and the full grid of plain floors. A tie supports simplicity,
with no claim that the selected constant is uniquely optimal. If no candidate,
boundary pair or required discriminator qualifies, stop for a reviewed redesign.
Do the same for unresolved numerical failures, contradictory evidence or a material
clear-group shortfall. Do not pick a runner-up from confirmation or registry results.

## Registered gates after independent pilots

Use both targets and all attempted draws for every unconditional rate. All limits
are two-sided 99%. Calibration requires coverage interval within [.92,.98] and
both inference-scale mean and median SE/SD intervals within [.93,1.07].
Keep the plan's exactness, identity, truth, control, red-cell and failure rules.

| Setting | Required reading |
| --- | --- |
| S at 8,000, each bound policy | Sparse component lower limit ≥ .99 and nested increment beyond old plus calibrated minimum ≥ .50. Loose additionally requires lower limits ≥ .99 for inactivity and for joint inactivity and sparse detection. Show paired status and error changes. |
| S at 4,000 and 16,000 | Paired policy ladder, descriptive at 3,200 per rung. Report active, inactive and unresolved groups. Investigate every resolvable clear shortfall. |
| SW | Sparse detection lower limit ≥ .99. This tests concentration under a wrong propensity. It supplies no short-interval witness. |
| D and W | Clear lower limit ≥ .99 and calibration on all and clear. W and the exact laws carry the wrong-propensity inference check. |
| Canonical both-correct foldwise at 1,500 | Clear lower limit ≥ .70 and calibration on all and clear. This requires useful ordinary inference at a size where .07 triggered frequently. |
| Broad low | Lower limit ≥ .85 on actual sparse detection jointly with inactive bound and no superseding status. |
| Broad high | Clear lower limit ≥ .75 and calibration on all and clear. |
| Both broad cells | Inactivity lower limit ≥ .99. Require the switch gates below. |
| Compact if E | Same gates as broad high plus the floor separation and rescue gates below. |
| Dprimary, Dnegative, L, DA | Retain [sizing](sizing.md)'s scales, gates and counts, including Dnegative covariance replay and L's standardized ATE bias upper limit below −.25. |

On S at 8,000 under either policy, SW and the broad low cell, require clear
calibration if at least 3,000 eligible observations remain. Detection passing
precludes activation through 20,000 draws since even .85 lower confidence requires
strictly more than .85 observed. Below 3,000 keep sparse-regime limitations explicit.
Publish all-fit errors even when a stress gate passes. The paired S arms test detection
and bound behaviour. Claim a residual deficit only to the extent demonstrated by the
loose arm's own ratios and coverage. No SD or calibration assumption about shipped S
enters a detection gate.

**Switch gates.** On low require a lower limit ≥ .55 for the joint event
$.5C\le z<C$, B clear, bound inactive, actual sparse warning and the $C/2$ mutation
clear. On high require the same limit for $C\le z<2C$, actual clear and the $2C$
mutation newly sparse. Compute the two mutated decisions independently through
the final status logic with all other checks intact. Each mutation must fail the
corresponding **original** low detection or high yield gate on the complete draws.
The switch mass alone forces that failure and prevents a vacuous code comparison.
For E also mutate the actual $T$ cutoff by half and double, equivalent to $4C$
and $C/4$. Require those failures too by nesting. Keep all-flagged and never-flagged
controls. Pin exact equality and just-inside and just-outside cases in unit tests.

**Floor separation if E wins.** Let $u$ be the minimum raw $c$ across the two
diagnostic sources and contributing arms. Freeze a split $a$ from the integer values
20 through 160 maximizing the smaller development frequency of the following events
across both targets, ties to the smaller integer. Require both observed frequencies
above .45 in development and both registered lower limits above .30.

- Broad low has $u\ge a$, B clear, inactive and no overriding status.
- Compact has $u<a$ and is actually E-clear.

Every plain floor at or below $a$ misses the first set, failing .85 detection.
Every higher one flags the second, failing .75 yield. This comparison covers
**all** constants on the same two vectors and B, independently of the grid.
Require also a lower limit ≥ .30 on compact E-clear and F-at-E's-$C$ flagged,
and calibration on that rescued subset. This last test checks the intervals
E would retain. Size for its random denominator. Show paired gains versus the
frozen development comparator too. If F wins, no separation claim about E is needed.

## Sizing and stop rules

Freeze the rule and cells before an independent sizing pilot. Use 9,600 fresh
complete draws per new or changed gated setting including paired S at 8,000,
with the same draws for all rules and indicators in a cell. At .70 eligibility
and dispersion .80 this gives pilot log-ratio SD about .0098. For a rescue gate
use at least 16,000 pilot draws in the compact cell, giving about .0116 at .30.
Retain earlier pilots only after proving identical fit, scale, eligibility and
audit semantics and independence from selection. Otherwise draw fresh blocks.
Smoke, design review and staging apply even to pilots. Price the full matrix from
observed timings before dispatch, accounting for paired fits, bypasses, bootstrap
work, audit refits, disk and backups. No automatic extension.

Replace the old inventory before any forecast. Generate one row per setting, target,
denominator, event, direction and threshold. Independently test its completeness.
Apply [sizing](sizing.md)'s pooled and unpooled predictions, at-target, plug-in,
precision, tail and limiting checks to this full inventory with these changes.

- Each bound policy contributes its own legs. A paired event uses one indicator per
  independent draw, including conjunctions and switches. Never treat paired policies
  as independent arms or subtract their marginal rates for a joint event. Pool only
  the justified independent D/W pairs. Use separate unpooled log centres and measured
  dispersions for every other ratio in both predictions. Keep .80 as a lower bound,
  never a substitute for a measured heavy tail. Inspect extremes, skew and stability
  separately by policy and exit. If the normal projection is inadequate, stop for
  reviewed sizing with the paired empirical distribution.
- Invert exact binomial cutoffs separately for each rate and use its own Jeffreys
  predictive tails. For conditional calibration maximize coverage and ratio misses
  over every admitted count up to R, using that subset's pilot, dispersion and
  bootstrap-count charge. Charge yield once. For the rescue gate require at least
  3,000 observations as well as its lower limit. Include this count requirement
  in the acceptance set. Keep complete-draw resampling with paired reselection.
  Charge any possible stress activation as in [sizing](sizing.md) if expanding R.
- Use the previous target alternatives for unchanged events. For new .99 events
  use .999, for moderate and upper yield .85 and .90 respectively, low detection
  .95, switches .75, separation and rescue .50. Check coherence against the
  joint pilot table. Use nominal coverage and unit ratios at target. The low and
  high switch events already imply mutation failure. Never charge the same
  deterministic implication twice.
- Search a common R for S pairs at 8,000, SW, D, W, moderate and boundary settings
  in 400 steps through 20,000. Sum marginal miss bounds without independence
  assumptions. Require each calibration cell ≥ .90, the full calibration family
  ≥ .95 and the whole study ≥ .90 under **each** binding prediction. Include every
  new cell, subset, control, bootstrap-count risk and deterministic audit. Report
  the first qualifying step, all predecessors, 4,400 and the ceiling. At R=12,000
  with at least .70 clear and .80 dispersion, the nearer log-ratio boundary at
  target is about 7.75 sampling SDs away before a 2.576 interval allowance.
  This illustrates feasibility only. With .30 rescued, R=20,000 gives about 6.55.
  Recompute exact thresholds, empirical spreads, bootstrap order uncertainty
  and every family bound in design tests. A projected failure, unmeasurable group
  or failed diagnostic blocks declaration under the existing review rules.
  Never resize using registered outcomes.

## Implementation and claims

At `fc4b3f216c0` replace the .07 constant and decisions in
`src/cleverly/estimators/_arm_leverage.py:791–885` only after selection.
Retain the independent vector audit in `drtmle_sparse_support_readings.py:17–116`,
passing actual auto versus numeric bounds instead of inferring bounds from L.
Extend `drtmle_sparse_support_laws.py:31–83,141–186,212–298` for truth, pairs
and diagnostics. Replace fixed schedules and assumptions in
`drtmle_sparse_support.py:46–78,172–246`,
`drtmle_sparse_support_metrics.py:18–84,234–331` and
`drtmle_sparse_support_predictive.py:25–107,251–354,358–504,525–582`.
Audit reasons independently of final status and check rule nesting only where
mathematically required. Pin missing cells, changed bounds, shared seeds, dropped
exits, wrong subset SDs, omitted legs and every mutation as failures.

Publish actual rate tables beside numerical results. In both reader pages explain
that a clear check cannot detect bias from conditioning on an estimated index.
L deliberately tests this failure. Its initial pilot showed about −1.09 SD ATE bias
with one flag in 400. Reserve undercoverage wording for independent confirmation.
Describe SW as concentration detection only. A boundary switch demonstrates a
decision difference. Only the separate interval readings can support a calibration
or shortfall statement. No nuisance certification, automatic status promotion,
universal guarantee or claim of a unique optimal cutoff follows.
