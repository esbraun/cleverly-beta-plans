# R dose · proposed main preregistration

**No launch.** Library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. Read
[the source record](../R-dose.md) and [excluded pilot](R-dose-pilot.md).
This design precedes any observations on the pin. Freeze the main driver,
reviewed decision code and operating brief after the pilot. Keep this file
and any later amendments separately identifiable. Historical data seeds
reproduce witnesses selected on earlier versions. Their replays measure
regression on those inputs and cannot serve as independent discovery
samples. The two new variants use paired draws or fresh data as specified.

## Inputs and independent truths

All draws are iid within a fit. W1 is standard normal, W2 independent
Bernoulli(0.4). A = 2.5 + b W1 − 0.5 W2 + independent N(0,1), b = 0.6
except in milder. Conditional binary Y has logit −0.5 + 0.6 sin(A) +
0.5 W1 − 0.4 W2. Clip A to [−1.5,6.5] before Y for F2 only. The
contrast exception below changes all three distributions.

F2 uses CausalStudy, continuous PointTreatment, covariates W1 and W2,
MSMProjection of MSM.linear with uniform weights and identity link, five
folds. Use the historical correct Q except for wrong, which takes
LogisticRegression(max_iter=5000) on A, W1 and W2. Each fit uses the
unchanged hazard_learner(2), a logistic regression with C=100, max_iter=3000
and standardized bin indicators, W, W² and their products with bin index
divided by 10. Compare intercept and slope, in that order. The target is
the least squares projection of E Q(a,W) on (1,a) integrated over [1.5,3.5].
Also report the old trapezoid projection for context. Only the integral
is a correctness target on this pin.

F6 uses DoseResponseTMLE with the original A1 oracle Q and near-oracle
classifier on the default data-derived bin edges. Compute each hazard as
one minus the conditional normal survival ratio across the bin, with
lower survival 1 for bin zero. Keep the default five folds, logistic
fluctuation, Epanechnikov kernel, floor, quadrature and band options.
Each primary interval is pointwise. The pair notation is (h,dose).

- Alarm and milder declare [0.5,4.5], doses 2.5, 3.5, 4, 4.25 crossed
  with h = 0.8, 1.2. Milder changes b only to 0.5 in both sampling and hazard.
- Contrast uses three independent standard normals W. Its A is normal with
  mean 2.5 + 0.7 tanh(W1) + 0.4 tanh(W2−W3) and SD 1.5. The conditional
  logit is −0.3 + 0.9 sin(1.1(A−1.5)) + (0.8+0.1 A)(0.7 W1−0.5 W3).
  Declare [0,5], doses 0.1, 0.25, 0.5, 4.5, 4.75, 4.9 crossed with
  h = 0.4, 0.5, 1. This is A1's contrasting law and oracle fit, with
  different n, grid, learners and seeds from the registered scenarios.

The [pilot truth routines](../probes/R/dose.py) average over both W2
values and integrate W1 by probabilists' Hermite quadrature. For contrast
integrate just the normal outcome index with variance 0.74. Integrate over
dose by Legendre quadrature. F6 takes z = (a−dose)/h and limits z to
[−1,1] intersected with the transformed support. On that interval integrate
K(z) = 0.75(1−z²) times z^j for moments M0 through M2. Integrate
E Q(dose + hz,W) against K(z)(M2−zM1)/(M0 M2−M1²) dz. Use order 160
for both dimensions with 80 as check, absolute discrepancy < 1e-10.
No estimator, library kernel or shipped truth values enter that calculation.

## F2 historical and independent draws

| cell | breakpoints | n | historical R | fresh R |
| --- | --- | ---: | ---: | ---: |
| coarse | 1.5, 2.5, 3.5 | 8,000 | 42 | 140 |
| wrong | same | 8,000 | 42 | 140 |
| fine | 41 equally spaced from 1.5 to 3.5 | 8,000 | 29 | 140 |
| uneven | 1.5, 1.55, 3.5 | 8,000 | — | 140 |

Zero-based i is common across cells. Historical data seed 5000+i and
random_state i recover the p06 command and two associated comparisons.
Fresh data seed 8160000+i and random_state 8161000+i. Use all attempts,
preserve failures and restrict paired differences to shared successes.
Report historical figures separately, matching p06's population SD for
that comparison only. **No coverage reads or claims for F2.**

On fresh complete cells let s denote sample SD of estimates and q mean
reported SE divided by s. Report bias, its MCSE s/√R and q with paired
delete-one jackknife MCSE J, the square root of (R−1)/R times the sum of
squared deviations of leave-one-out ratios from their average. The primary
historical-size spread failure screen is q + 3J < 0.80. Use the same
screen after shrinking reported SEs to one quarter. The control must fire.
At q near 0.55, under roughly normal errors with stable SEs J is about
0.033 at 140 draws, so this should separate a repeated twofold discrepancy
from sampling noise. Treat outlier-driven or degenerate jackknives as
inconclusive. Report bias relative to the integral. Flag |bias| > 3.5
MCSE, requiring a positive control replacing every estimate by the
estimate + 2s to trigger as well. Misspecified-Q bias alone cannot
diagnose the quadrature. Compare each fine and uneven oracle estimate
and SE to its same-seed coarse value, divided by the coarse SE. Report
paired mean differences and sample SD/√R. Inspect any absolute difference
above 0.01 SE per fit, checking convergence warnings. Add 0.1 coarse
SE to the changed grid's point or SE separately to verify sensitivity.
These are diagnostic screens. A nonalarm cannot establish equivalence.

## F6 main and conditional confirmation

| cell | n | R | first data and fit seed | first fresh confirmation seed |
| --- | ---: | ---: | ---: | ---: |
| alarm-a-2000 | 2,000 | 4,000 | 20,000 | 8,200,000 |
| alarm-a-4000 | 4,000 | 4,000 | 40,000 | 8,220,000 |
| contrast | 2,000 | 4,000 | 60,000 | 8,240,000 |
| milder | 2,000 | 4,000 | 8,170,000 | 8,260,000 |

Add zero-based i to the declared seeds. Primary comparisons are each
supported and inferential pair at doses 3.5 and 4.0 at both bandwidths in
each alarm and milder cell, and (0.5,0.25), (0.5,4.75), (1,0.1) in
contrast. Keep all 15 comparisons, including zero-denominator groups.
Other pairs and all experimental readings are descriptive. Keep diagnostics
and issued intervals separate. Report refusals and warnings, supported
and issued counts over R, conditional hits/m and hits/R with nonissues
counted as zero yield. For proportions report √[p(1−p)/denominator]
and two-sided exact Clopper–Pearson 99% endpoints including 0/1.
A comparison requires at least 500 eligible draws. At nominal coverage
MCSE is 0.00975 at 500, 0.00398 at 3,000, 0.00345 at 4,000. A1's G1/G3
comparison also needs 3,000 supported draws. Preserve its below 0.92,
0.92 to below 0.93, and at least 0.93 descriptive bins separately.
Where history predicts no supported fits, the check is the actual
downgrade, with that dose at n = 4,000 and adjacent 3.5 as contrasts.
Never increase R to obtain eligibility.

Use the [R primary sampling](R-primary-main.md) nominal screen per
comparison. No familywise claim. Let U be the upper exact endpoint.

- With m ≥ 500 and coverage below 0.95, **U in [0.948,0.952] triggers
  exactly one new 4R = 16,000-attempt independent run of that entire
  cell**, even if a control needs inspection. Combine triggers in the
  same cell into one run. Reassess only triggering pairs. Keep both
  runs separate and report both. No further run if ambiguous.
- Require U < 0.948 and a working control for a clear alarm at either
  final read. When triggered, confirmation governs. Shrinking each
  endpoint's distance to the estimate by 75% must drop coverage by
  at least 0.05 and give U < 0.948 on the same denominator. Otherwise
  inconclusive. A nominal miss needs separate assessment against the
  documented 0.925–0.94 heavy-tail behavior and warnings before any new
  finding. Report experimental misses as limitations. Separate unresolved
  selection on prior seeds from independent confirmation.
- Report bias with sample SD/√m and a diagnostic 3.5 MCSE screen with
  the +2s control above. Also retain directions of misses. Pair the
  TMLE with the historical uncapped one-step on the same fits. Form
  row contributions by integrating oracle Q at the actual coarse nodes
  and adding w(A)(Y−Q(A,W))/g_hat(A|W). Average and use sample SD/√n
  as SE with a 1.96 multiplier. For the difference of one-step and TMLE
  hit indicators report mean and sample SD/√m. Report A1's original
  gap of 0.05 and one-step level of 0.93 as historical benchmarks only.
  Capping also differs, so a gap cannot alone identify the substitution
  as the cause.

Keep the pilot's oracle, density, re-target and Kish agreement checks.
Require median density error below 0.10 in every cell. On all successful
alarm-a-2000 draws at (0.8,2.5) require median absolute TMLE minus
one-step over its SE below 0.1 and both residual mutations at or above
0.1. For median checks report an exact sign-based 99% interval by order
statistics and the MCSE of the fraction below the cutoff. A straddling
interval leaves the instrument inconclusive. Investigate any fit failures,
inconsistent labels, nonfinite results, failed controls or unresolved
discrepancies before interpretation. No favorable replacement draws.

## Operating hold

No main or confirmation code is released. After pilot review, predeclare
the exact SHA, commands, checkpoint schedule and block boundaries for each
cell within the 60-minute probe budget. Require a complete-seed verifier
and planted tests of the decision and recovery paths. Keep one row per
attempt with compact numeric summaries, no subject data. Recovery must
reconcile partial records and resume only missing attempts at the frozen
SHA. The coordinator owns verified private snapshots, pushes and worker
cleanup. The runner polls in foreground until completion. A confirmation
requires a separate reviewed release even after a statistical trigger.
