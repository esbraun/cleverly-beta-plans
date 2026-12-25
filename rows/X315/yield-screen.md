# X315 pre-pilot yield check

This is a planning specification. No authorization to run. Read
[plan §5](plan.md) and [independent review 2](independent-plan-review-2.md).
The proposed correction must make a credible repair, not merely change
some weights. The historical 160 pairs diagnose the mechanism. No
previously read samples or registration seeds enter this fresh test.

## Endpoint hurdles

At 19982e5de59 use tests/canonical and the [multi and case](rerun-multi-case.md),
[two-phase](rerun-two-phase.md) and [OVB](rerun-ovb.md) designs. Re-read from
the pinned records before declaring, reject drift and check against original
verdict code. Entries below are upper endpoints U0, taking the maximum over
complete and prescribed failure readings. For OVB use the limit minus signed
slack in property-failure-accounting.csv. Else use properties.csv or for
multi-arm performance-tests.csv. No rounding in decisions.

| Owner | U0 | Limit b |
|---|---:|---:|
| Design I J=1 EY0 | 1.0974745213815214 | 1.07 |
| Design I J=1 log RR | 1.0759567569971629 | 1.07 |
| Design I J=3 EY0 | 1.0836553341071022 | 1.07 |
| Binary unbalanced ATC lower end | 1.073845460739601 | 1.07 |
| Binary unbalanced ATC upper end | 1.077706883379701 | 1.07 |
| Medium vs high ATE | 1.2029321085339306 | 1.20 |
| Medium vs high OR | 1.203055912900522 | 1.20 |
| Medium vs high RR | 1.2031247978508175 | 1.20 |
| Low vs high RR | 1.200416487915199 | 1.20 |
| Augmented case-cohort declared | 1.072158411877822 | 1.07 |
| Augmented case-cohort parametric | 1.0715293400704184 | 1.07 |
| Augmented case-cohort booster | 1.0701570894030963 | 1.07 |

Compute d=log(U0/b) per owner. This is the log SE reduction needed
under pure scaling, a necessary planning hurdle by policy. It is not a
mathematically necessary or sufficient condition for an arbitrary change
to pass the fixed-seed verdict. In particular OVB complete endpoints
1.0689668673611146 and 1.0707413442503486 understate the task.

## Paired test

Run the same five owner laws, seven routes, n, nuisance settings and
outcome designs as [development](diagnostic-design.md) on independent
keys. Keep the three sampling options on the same cohort sample, all
contrasts on their shared draws, and the two ATC ends together. Let X
be the study estimate and h0,hP the positive numeric SEs on its actual
scale. Use the log ratio scale when the reader does and the unscaled
two-sided end SE for OVB. No substitution of the one-sided package
limit. Keep sparse numeric values, zero movements, NAs and refusals
under the original policies. On m numeric pairs compute

    D_i = log(h0_i/hP_i)
    W_i = h0_i − exp(d) hP_i
    L(Y) = mean(Y) − t_.99,m−1 sd(Y)/√m.

Require L(D)>d **and** L(W)>0 in each cell. W tests arithmetic
mean scaling. Use the linked numerator difference, never a ratio
of unpaired means. Constant differences give the exact constant
only for verified structural identity. Investigate degeneracy.
Require a studentized whole-pair bootstrap sensitivity at the same
one-sided level, checked for influence and skew. Freeze the numerical
bracket and treatment of degenerate resamples before dispatch. These
are approximate sampling limits. All twelve must clear, so this is an
intersection-union decision. Do not select passing owners afterward.
No multiplicity-free simultaneous interval claim.

Per owner show the planned and numeric denominators, excluded keys,
fallback, unchanged, narrowed and widened shares with intervals and
both signs, quantiles, extremes, leave-one-out movement and MCSE. Report
supported pairs separately. Include law 24 in the widening report at
the safety stages. Never equate any movement with a benefit.

## Check the scaling assumption before sizing

Publish paired endpoint projections **before** safety sizing.
Freeze an approximation and error budget in the development declaration.
Preserve complete-case and adverse clauses separately. Estimate how
much the upper/center multiplier changes. With a common point fit and
common masks, for a complete ratio R=mean(h)/sd(X) the log influence is

    h/Eh − 1 − ((X−EX)²/Var(X) − 1)/2.

The paired difference cancels the point term for the center. With
σ the SD of this influence, the first-order log fall in upper endpoint
is log(mean h0/mean hP)+z_.995(σ0−σP)/√m_reg. Inspect tails and
report the paired effect on actual bootstrap endpoints too. A maximum
over fills, tiny SD or failed regularity invalidates an influence-only
projection.

Use independent whole-key resampling of development records to propagate
uncertainty in the fitted draw distribution. Within each such law use
synthetic samples at registration sizes with paired versions, treatment
of refusals and shared resampling as in the original readers. Compare
log upper endpoints baseline minus proposed within each synthetic
sample using matched bootstrap indices. Translate the fixed U0 by that
paired change. Similarly translate the lower edge and paired changes in
actual coverage counts, reading exact limits and both adjacent integers
if interpolation is needed. Require every proposed central owner
projection inside its band on complete and adverse readings, and
predeclare diagnosis of any plausible new failure. Report 99% predictive
ranges, conditional joint prospects, edge sensitivity and break-even
movement. Do not call a new-stream pass probability the probability
of a known fixed replay.

For OVB hold the pattern of 20 common refusals in 10,000 fixed in the
registered projection, cap 100. Check 9,980 numeric, the actual linked
masks, reasons, witnesses and range logic. Recompute se_ratio_sets on
each version including maximum-SE/mean and minimum-SE/every split of
point extrema, then take each worst endpoint separately. Do not scale
only the winning fill. Stress retention of the historical maximum as
the center moves and show the adverse maximum that flips the reading.
Check transport of minima and tails as well. Empirical maxima from a
small sample cannot establish the relevant extremes. Separately include
new-law failure count and witness uncertainty with exact binomial and
Jeffreys predictive sensitivities. No unexplained failure or mask
discrepancy, unverified tail assumption critical to passage or unresolved
projection disagreement permits progression.

## Design and stops

Before data specify plausible margins and dispersions, exact allocation,
bootstrap precision, run time and failure/mover alternatives. Conditional
on m, under a working normal contrast with distance a above its required
bar and SD s, the single t-test power is the noncentral t survival at
t_.99,m−1 with noncentrality √m a/s. Verify all tests jointly by law,
including dependence or a union bound, count floors, controls and both
numerical readings. Report smallest detectable effects. At equality
there is no high-power design. Historical SDs are scales to stress,
never evidence a proposed effect is achievable. Check realistic
alternatives under independent design review. Stop for redesign if
the planned screen cannot resolve the relevant distinctions.

Any miss halts progression before the safety pilot. Preserve all
results and distinguish insufficient information, insufficient effect,
mechanism failure and adverse safety. A failing method does not prove
impossibility for a class. Keep every red and every threshold until
the scope criteria and original reporting rules are met.
