# X314 boundary design and decision rule
Rev 3, 2026-12-24

Prospective response to [findings 2–4](independent-plan-review-2.md). The
[hold](../../guide/process.md#holds) remains. The [supplied traces](frozen-traces.md)
motivate the [plan](plan.md)'s targeting change. Only a reviewer can permit the
separate [frozen comparison](frozen-acceptance.md). Passing that comparison,
reviewing the actual solver and its evidence impact, independent clearance of
the combined design and lifting the hold precede any standing audit, development
or pilot here. Each phase needs pinned design tests, clean review and a separate
run-only brief. Keep frozen diagnostics, standing audit, development, sizing and
registration streams disjoint. The historical D/W extension, forecasts and
briefs cannot qualify these fits. Measure D EY1 afresh.

Freeze the solver, diagnostics and precedence first. In the complete-data
automatic Q-guard scope use free logistic treatment targeting after initialization.
Explicit treatment limits remain binding. Keep the reduced gr1 limits separate.
Record actual initialization, update and reduction contacts and distances by
stage, separately from hypothetical contact with the former automatic update
limits. Inactivity requires verified absence of contact under the applicable
contract. A hypothetical threshold has no vote. Mere contact carries information
only. Safety failures withhold affected inference under every count policy.
Keep all stronger restrictions. If any required all-draw calibration or shortfall
endpoint is unavailable, stop for review of the estimand and availability gate.
Never substitute returned fits or impute coverage for withheld intervals.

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

Historical counts mean the existing count decisions applied on this **same**
solver. Preserve those decisions and additionally apply the 20 cross-fit or
160 in-sample minimum to both vectors for comparator B. A missing or invalid
required input cannot clear. F and E each add to B. On every required arm, draw
and vector compare
$C\in\{24,28,32,40,48,56,64,72,80,96,112,128\}$.

- F warns for $c<C$. Its score in count units is $z=c$.
- E warns for $T>1/\sqrt C$. Its score is $z=1/T^2$, with infinity for flat
  nonzero weights. Compare squared values in code. Equality clears the extra rule.

Take the minimum $z$ across all contributing vectors and arms for each target.
The grid spans both sides of the Gaussian 7% working example and counts near the
upper end of the pilot's sparse region. Include historical counts, historical plus calibrated minimum
only, B, the .07 rule, each vector alone and both families on **the same fits**.
Keep the same safety actions under every mutation. No count candidate
changes a leverage adjustment, bound or numerical interval. A small flat arm can trigger F. Its text
should give the small effective count without asserting unequal weights or a known deficit.

Record actual sparse and safety reasons, contact-only cases, strongest status,
support class, experimental and withheld shares, intersections and transitions
from historical counts. Use all attempts for unconditional rates. Detection
requires the actual sparse reason even under a stronger status. Neither contact
nor a safety action earns detection. Count clear directly as a shown eligible
interval with no sparse or superseding qualification. Report paired yield loss
by reason and errors on both sides of every decision. In each table setting
isolate historical-clear fits lost under B, B-clear inactive fits and switch groups.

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
configuration stability. Publish historical, .07 and candidate rates, incremental rates,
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

**Ordinary use.** Use the canonical
both-correct pooled and foldwise fits at 1,500 and 3,000, and the independent review's
normal law at 1,000 and 2,000. For the latter use independent standard normals,
treatment logit $.8W_1+.4W_2-.4W_3$, outcome logit
$-.3+.5A+.6W_1-.4W_2+.3W_3$, correctly specified logistic fits with
$C_{\rm fit}=10^4$, linear signed reductions, logistic reduced treatment, shipped
foldwise defaults and automatic bounds on the chosen solver. Designate the normal
2,000 setting M. Use 6,400 development attempts for M and canonical foldwise
1,500 each, 3,200 each elsewhere. The normal 1,000 rung is descriptive for
yield and calibration, subject to the ordinary safety screen. Verify both logistic-normal arm truths by
independent quadrature orders as for S. Retain canonical numeric bounds and fold
protocol for the canonical fits.

**Count grid.** Use D's Bernoulli table fit with both guards, $P(v=1)=f$,
treatment probabilities $(p,b)$, risks $(.2,.8)$ in both arms, EY1 $.2+.6f$
and ATE zero. Use numeric bounds $(10^{-4},1-10^{-4})$. For
$(n,f,b)=(4000,.30,.75)$ and $(2000,.025,.60)$ take
$d=20,24,28,32,36,40,48,56,64,72,80,96,112,128,160,200,300,400$ and solve for $0<p<b$ with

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

Use 6,400 independent development attempts per table setting. Add 3,200 per
setting for S with its original
allocation, fit and outcome at 8,000 under the same loose numeric bound, solving
for the low propensity at $f=.3,b=.9$ for $d=32,48,64,96,128,200,400$.
This checks transfer beyond the two-bin fit. Require measured treated median
counts spanning 20–40, 40–80, 80–140, 140–250 and 250–450 in both table designs
and actual mass on both sides of any retained cutoff. Verify every contract.
Require a 99% lower bound of .99 on inactivity in each table setting used for
selection. Keep exceptions in all-fit results and show inactive subsets separately.

**Stress and controls.** Use 3,200 new paired S draws at each of 4,000, 8,000
and 16,000 with the chosen automatic policy and fixed loose numeric bounds on identical
samples, folds and learner seeds. Use 3,200 each for SW, D and W at 8,000 under
their applicable automatic policy. Keep the plan's original parameters.
Cross-tabulate paired contract transitions, truncation shares, final scores,
point differences, log SE ratios between fits, widths, coverage, stalls, extremes
and component reasons. Report paired changes overall and by contract transition.
This compares bound policies. Conditioning on exits cannot isolate causal effects.
Bypass identity compares fits **within** one bound policy. A fit under the other
policy can change its estimate.

## Freeze one rule, then test it independently

S and SW are descriptive throughout the count study, including the ladder,
loose grid and both policies. Report actual reasons, inactivity and all, clear
and flagged errors with paired comparisons where possible. No detection quota,
leakage rejection, conditional calibration or sizing charge applies there.
A credible safety signal, including a material clear shortfall on these laws,
pauses the whole proposal for diagnosis in X314. It cannot rank or disqualify
a particular cutoff. Independent solver acceptance still binds.

Apply every screen separately to EY1 and ATE. Require at least 3,000 eligible
draws per required calibration or shortfall group in development, sizing pilot
and registration. These groups are all and clear on D, W, canonical foldwise
1,500, M under each count policy and broad high, all and switch on broad low,
and all, E-clear and rescued on compact if E. Broad low clear has the separate
activation rule below. Never pool groups. Development calibration requires
delivered coverage in [.92,.98] and both inference-scale mean and median SE/SD
in [.93,1.07] by point estimates. Define a material shortfall by a two-sided
99% upper limit strictly below .93 for median SE/SD, .93 for mean SE/SD or
.92 for coverage, in that order. A ratio alone says nothing decisive about
undercoverage.

Use development only. Apply this deterministic screen.

1. For each family and $C$ save every geometrically eligible broad table
   low/high pair before reading errors. On both targets require observed median
   $z/C$ in $[.60,.90]$ below and $[1.10,1.50]$ above, verified inactivity
   lower limits ≥ .99 on both, observed joint low detection ≥ .90, high clear
   yield ≥ .85 and both switch rates ≥ .70 using the events below.
2. For each target freeze the first endpoint in the stated order showing a
   material shortfall on **both** all low draws and low switch draws. Reject
   the pair if either target lacks such an endpoint. Require high calibration
   on all and clear. Require the same calibration on D, W, canonical foldwise
   1,500 and M. Require observed clear yields ≥ .995 on D and W and ≥ .75 on
   canonical and M. Test M under historical and proposed counts separately.
   Historical failure requires investigation even if a warning masks it.
   At .75 of 6,400 there are 4,800 clear. D and W also need at least 3,000
   of 3,200 (.9375) before calibration can be read.
3. Across broad and compact tables and ordinary both-correct cells reject a
   candidate for a material clear shortfall with ≥ 3,000 eligible draws.
   Investigate thinner signals before proceeding. Show full error curves,
   reversals, discordant groups and group-specific uncertainty. Among passing
   pairs minimize the sum across targets of absolute departures of low and
   high median $z/C$ from .75 and 1.30. Break ties by smaller low then smaller
   high $d$. Freeze laws and endpoints, never a subset of future draws.
4. Take the smallest qualifying tested $C$ per family. Prefer F. E requires
   a compact setting with median $c$ within 20% of the broad low median,
   clear yield ≥ .85 and a paired 99% lower bound ≥ .10 on its clear gain
   over the best qualifying F. If no F qualifies, compare with every F
   meeting broad low detection and shortfall requirements. If that set is
   empty compare with F at E's $C$. Always require the separation test below,
   calibration on all, E-clear and rescued, and ≥ 3,000/6,400 = .46875
   rescued per target. Choose the compact cell maximizing minimum gain over
   targets and comparators, breaking ties by smaller $d$. Freeze
   this comparison for fresh gated confirmation. A classification difference
   alone gives no reason to prefer E.

Report matched compact and broad disagreements and errors for both families,
.07 and all tested floors. For each selected policy show discordance in both
directions against the adjacent smaller tested policy in its family (B at
the bottom) by law and target, with counts, coverage, ratios, each group's
own SD and uncertainty where estimable. These comparisons are descriptive.
Geometry can exclude near-20 floors and select on errors. Different treatment
probabilities change the law. Even a replicated switch deficit might lie
entirely in $[.5C,.7C)$. Neither a crossing at $C$ nor an error among just the
additional warnings over the adjacent policy follows.

**If no policy qualifies**, retain historical counts on the independently
chosen solver with its safety actions. Do not install B, F, E or .07 by default.

- Complete grid, no demonstrated material deficit above 20 and no unresolved
  required reading permits reporting that negative finding on tested settings.
- Without a demonstrated deficit, a thin, missing, degenerate or threshold-
  straddling required reading leaves uncertainty. Stop and investigate.
- Any demonstrated material deficit without a qualifying rule, even on one
  target, requires diagnosis and reviewed redesign in X314.

No searched result excludes harm, including on historical-clear draws lost
under B. None of these outcomes delivers F44(f). Safety concerns always pause
progression. Freeze the choice before sizing. A failed forecast or confirmation
stops the proposal. Never substitute another cutoff, endpoint or law.

## Registered gates after independent pilots

Use both targets and all attempted draws for every unconditional rate. All limits
are two-sided 99%. Calibration requires the coverage interval within [.92,.98] and
both inference-scale mean and median SE/SD intervals within [.93,1.07].
Keep the plan's exactness, identity, truth, control, red-cell and failure rules.

| Setting | Required reading |
| --- | --- |
| D and W | Clear lower limit ≥ .99 and calibration on all and clear. W and the exact laws carry the wrong-propensity inference check. |
| Canonical both-correct foldwise at 1,500 | Clear lower limit ≥ .70 and calibration on all and clear. This requires useful ordinary inference at a size where .07 triggered frequently. |
| M, separately under historical and proposed counts | Clear lower limit ≥ .70 and calibration on all and clear with identical solver and safety actions. |
| Broad low | Lower limit ≥ .85 on actual sparse detection jointly with inactive bound and no superseding status. Require the frozen shortfall endpoint per target on all and switch separately by the same strict upper-limit test. |
| Broad high | Clear lower limit ≥ .75 and calibration on all and clear. |
| Both broad cells | Inactivity lower limit ≥ .99. Require the switch gates below. |
| Compact if E | Same gates as broad high plus the floor separation and rescue gates below. |
| Dprimary, Dnegative, L, DA | Retain [sizing](sizing.md)'s scales, gates and counts, including Dnegative covariance replay and L's standardized ATE bias upper limit below −.25. |

A single missed leg fails. Require broad low clear calibration whenever at
least 3,000 clear remain. Through 20,000 attempts passing detection implies
strictly more than .85 detected and hence fewer than 3,000 clear. Recompute
activation risk if the ceiling changes. Report all-fit errors regardless.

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

## Availability before sizing

This overrides [sizing](sizing.md)'s conditioning on numerical reports.
Freeze an output list by independent stream and draw **before** the sizing
pilot. For each draw mark one loss if **any** mandatory output is unavailable.
Combine both targets, required points, intervals, scales, covariance replays,
paired fits, policies and audits on that draw. Include withholding, invalid
numbers and any other draw-dependent failure to supply a required reading.
A shown but warned interval can still supply all-draw calibration. A withholding
cannot. Record all reasons even on a joint loss. One actual loss stops the
phase for diagnosis and review. No replacement, imputation, conditioning of
the verdict on return or removal of a mandatory output. The separate frozen
comparison retains its own zero-loss rule on every required key.

Inventory D, W, M, canonical, both broad settings and compact if E at R.
Include the independent Dprimary and Dnegative streams at 1,200 each, L at
3,200 and every mandatory report or audit on DA, paired S rungs and SW at
3,200 each. A descriptive setting adds no count gate. It still contributes
any losses that would stop the study. Enumerate the first 20 bypass pairs
where required. Keep disjoint streams separate even when laws agree.

### Predictive charge

For identical independent attempts at a fixed law, sample size, solver,
seed protocol and required output list, loss is a Bernoulli event. Use the
same Jeffreys prior as for the other binary gates. It accounts for uncertainty
at the boundary without evidence borrowed across settings. With $x$ losses
in $P$ pilot attempts, $a=x+1/2$, $b=P-x+1/2$, charge for $N$ future attempts

$$
q(P,x,N)=1-\frac{B(a,b+N)}{B(a,b)}
         =1-\prod_{j=0}^{N-1}\left(1-\frac{a}{P+1+j}\right).
$$

This integrates the probability of **at least one loss** over the posterior.
Evaluate small tails with a log product and expm1. Report nonzero $x$ for
diagnosis only. Never treat zero observed losses as zero risk. In place of
the model accept an independently reviewed analytic upper bound $u$ on
per-draw loss for the exact implementation and law, charging $\min(1,Nu)$.
A zero charge requires a proof of impossibility. Include rare
samples, folds, fallbacks and numerical exits in any such proof.

For requirements on a fixed prefix, factor the same per-draw event into
ordinary loss and, given ordinary success, failure of the extra checks.
Use all $P$ ordinary attempts and a prespecified representative prefix of
$P_b\le P$ paired attempts for the extra checks. Size $P_b$ separately.
Under independent Jeffreys priors for these two conditional
stages the stream charge is $1-(1-q_{\rm ordinary})(1-q_{\rm extra})$,
using $N$ and $\min(20,N)$ respectively for bypass. With bounds use the
capped sum. No second charge for an already failed draw. Price the required
pilot pairs separately. A deterministic identity proof can cover a check
only if it also covers availability given ordinary success.

Forecast the other legs conditional on ordinary availability throughout
their stream. Model that conditional distribution separately from the loss
probability, as for the eligibility and coverage stages. Use only complete
clean pilots. This is the law of the remaining readings when **every** draw
returns. Preserve all attempted denominators and every rate requirement.
Add the stream charge once to the sum of those conditional miss bounds.
This is conservative even when a bypass failure depends on the readings,
since a statistical failure with all checks available is contained in a
statistical failure with ordinary outputs available. Do this separately
within each dependent cell, the calibration family and the whole study,
deduplicating streams within each sum. Include availability in both
predictions, at target and in the plug-in sensitivity even with all successes.
Carry fixed-size charges unchanged into limiting checks. For fixed finite
$P$, the Jeffreys charge tends to one as $N$ grows. Preserve bootstrap-count
risk and account separately for any other stochastic gate, including
degeneracy across draws. Unmodelled risks block sign-off.

### Precision and feasibility

For $x=0$, bounding each factor by an exponential and bounding the product's
complement by the sum of individual misses give

$$
1-\exp\{-N/[2(P+N)]\}\le q(P,0,N)\le N/[2(P+1)].
$$

Thus even one ordinary setting with $P=9{,}600$ and $N\ge3{,}000$
costs more than .11 under this model. Smaller R cannot supply the required
groups. Even $P=16{,}000$ at 3,000 costs more than .07. **The nominal
pilots alone cannot qualify this search.** This result concerns forecast
precision. It does not estimate an actual defect rate.

Before dispatch, reserve loss allowances by stream and stage
inside the remaining .10 cell, .05 family and .10 joint miss budgets after
other projected misses. For each modelled stage and proposed N invert
$q(P,0,N)\le\epsilon$ for the smallest integer P at its positive allowance.
A sufficient size is $\lceil N/(2\epsilon)\rceil-1$. For example the bound
would suffice at 1,199,999 clean attempts for a .005 allowance at 12,000,
for this leg alone. This is a scale illustration, with no presumption of clean draws
or affordable cost. Report sensitivity to positive loss rates $p$, including
$10^{-5}$, showing $(1-p)^P$ for pilot survival and $(1-p)^N$ for future
availability. A forecast conditional on a clean pilot gives no assurance
of reaching registration.

Require independent review of a feasible fixed precision design and costs
before launching a sizing pilot. Show at least one candidate meeting all
projected budgets jointly under explicit planning assumptions, then repeat
with actual pilot inputs before declaration. If neither pilot precision nor
proof can support the joint forecast within budget, stop for reviewed
redesign in X314.
Never enlarge a pilot after seeing its losses, suppress a safety action,
drop a gate or replace an all-draw question with a returned-fit question.

## Sizing and stop rules

Freeze the rule and cells before an independent sizing pilot. Subject to
the availability requirements above, the conditional statistics need at
least 9,600 fresh attempts per new or changed gated setting,
with the same draws for all rules and indicators in a cell. At .70 eligibility
and dispersion .80 this gives pilot log-ratio SD about .0098. For a rescue gate
use at least 16,000 pilot attempts in the compact cell, giving about .0116 at .30.
Stop for review if any required group falls below 3,000. Retain earlier pilots only after proving identical fit, scale, eligibility and
audit semantics and independence from selection. Otherwise draw fresh blocks.
Smoke, design review and staging apply even to pilots. Price the full matrix from
observed timings before dispatch, accounting for paired fits, bypasses, bootstrap
work, audit refits, disk and backups. No automatic extension.

Replace the old inventory before any forecast. Generate one row per setting, target,
denominator, event, direction and threshold. Independently test its completeness.
Pin the availability calculation against direct integration, zero and one
loss, the adjacent pilot sizes at each precision cutoff, a single missing
target or paired output, shared versus independent streams, prefix checks
and the fixed-size controls. Fail omission or duplication of a charge.
Apply [sizing](sizing.md)'s pooled and unpooled predictions, at-target, plug-in,
precision, tail and limiting checks to this full inventory with these changes.

- Inventory both M yields and clear groups, charging identical all-draw endpoints
  once per target. Include both low groups with their frozen endpoint, every
  unchanged gate and no S or SW count legs. A paired event uses one indicator per
  independent draw, including conjunctions and switches. Never treat paired policies
  as independent arms or subtract their marginal rates for a joint event. Pool only
  the justified independent D/W pairs. Use separate unpooled log centres and measured
  dispersions for every other ratio in both predictions. Keep .80 as a lower bound,
  never a substitute for a measured heavy tail. Inspect extremes, skew and stability
  separately by policy and exit. If the normal projection is inadequate, stop for
  reviewed sizing with the paired empirical distribution.
- Invert exact binomial cutoffs separately for each rate and use its own Jeffreys
  predictive tails. For every required random calibration or shortfall group
  with a rate gate take the larger of 3,000 and the smallest count passing
  its lower-limit test at R. Charge failure of this joint event once. Include
  low switch (.55) and compact rescue (.30). High switch and separation alone
  carry no calibration count. Maximize conditional coverage and ratio misses over
  every admitted count through R using that subset's pilot, dispersion and
  bootstrap-count risk. Keep complete-draw resampling with paired reselection.
  Charge broad low clear activation if possible under an expanded ceiling.
- Keep existing target alternatives for unchanged events. For .99 rates use
  .999, for both M yields and canonical .85, high and compact yields .90,
  low detection .95, switches .75, separation and rescue .50. Use nominal
  coverage and unit ratios for calibration. For the deficient endpoint in
  both low groups use .85 for either ratio or .88 for coverage as a power
  alternative only. Check joint feasibility against pilot tables. The low and
  high switch events already imply mutation failure. Never charge the same
  deterministic implication twice.
- Search a common R for D, W, M, canonical foldwise 1,500 and boundary settings
  in 400 steps through 20,000. Sum marginal miss bounds without independence
  assumptions. Require each calibration cell ≥ .90, the full calibration family
  ≥ .95 and the whole study ≥ .90 under **each** binding prediction. Include every
  new cell, subset, control, availability charge, bootstrap-count risk and
  deterministic audit. Report
  the first qualifying step, all predecessors, 4,400 and the ceiling. At R=12,000
  with at least .70 clear and .80 dispersion, the nearer log-ratio boundary at
  target is about 7.75 sampling SDs away before a 2.576 interval allowance.
  This describes a single ratio only. With .30 rescued, R=20,000 gives about 6.55.
  Recompute exact thresholds, empirical spreads, bootstrap order uncertainty
  and every family bound in design tests. A projected failure, unmeasurable group
  or failed diagnostic blocks declaration under the existing review rules.
  Never resize using registered outcomes.

## Implementation and claims

Use historical `fc4b3f216c0` for file anchors. Adapt the .07 prototype in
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
Report SW concentration and errors without a detection claim. A boundary switch demonstrates a
decision difference. Only the separate interval readings can support a calibration
or shortfall statement. No nuisance certification, automatic status promotion,
universal guarantee or claim of a unique optimal cutoff follows.
