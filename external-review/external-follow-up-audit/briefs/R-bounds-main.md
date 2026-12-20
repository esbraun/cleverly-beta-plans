# X182-F5 p13 historical and fresh sampling protocol

**Preregistration only. Hold for independent review, excluded pilot acceptance,
worker smoke and a separate operational release.** Library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Freeze a full plans SHA
with these declarations, accepted pilot records and worker for all production
stages including recovery. Keep [the earlier smoke](../R-bounds.md) separate.
No p12, registered studies or library edits.

## Historical replay

Invoke the original p13 script once per archived argument pair in subprocesses
using the pinned environment's Python, cwd library and PYTHONPATH=. In order,
with P set to the absolute path of
`external-review/library-audit-2026-12-06/evidence/X182/probes/p13_g_bounds_smoke.py`

~~~bash
PYTHONPATH=. "$py" "$P" 0.3 correct
PYTHONPATH=. "$py" "$P" 0.3 wrong
PYTHONPATH=. "$py" "$P" auto correct
~~~

Each process is one indivisible historical checkpoint. Each uses n=2,000,
R=200, data seeds 1000…1199 and random_state 0…199. The original approximates
truth from two million independent standard normals at seed 7, prints population
SD / √200 for bias MCSE and √(p̂(1−p̂)/200) for coverage MCSE, suppresses
warnings and reports labels as a set. Preserve stdout, stderr and status,
including every failure. Compare against each archived line with the labels
shown separately. Report any value change, without requiring an unchanged
numeric output after library changes. No alarm or statistical judgment at
R=200. Supply the independent integration check and the historical truth's
own MCSE √(Var[Q(1,W)−Q(0,W)]/2,000,000). Use quadrature to compute that
variance. Historical draws never enter a fresh result.

## Common law and target

Draw 2,000 independent W ~ N(0,1). Given W draw A ~ Bernoulli(expit(2W)).
Draw Y conditional on A,W with success probability
Q(A,W)=expit(.5 A + 1.5 W − .8 W²). Draw the three vectors in that order
from NumPy default_rng. Use CausalStudy, PointTreatment, identify ATE
(reference=0), estimate with cross_fit=False and two fresh sklearn
LogisticRegression(C=np.inf,max_iter=500) instances. All other arguments
as in the archived script. No weights or grouping. Correct uses W and W².
Wrong leaves W alone for both regressions. Only the outcome logit loses a
necessary term.

The population ATE is the difference between the standard normal integrals of
Q(1,w) and Q(0,w), independent of the fitted bounds and adjustment list.
Integrate the two risks separately, using SciPy expit and Gauss–Legendre
quadrature on six length-four panels over [−12,12]. Tail mass <4×10⁻³³.
Check normalization to 1e−12. Require the two risks and the second moment of
the conditional difference at orders 64 and 128 to agree within 1e−11.
Use order 128, without rounding. No library fit, empirical truth or clipping
enters this calculation.

| cell | g_bounds | adjustment | purpose |
| --- | --- | --- | --- |
| tight | (.3,.7) | correct | original extreme bound |
| omit | (.3,.7) | wrong | historical outcome misspecification |
| auto | auto | correct | historical default |
| autoomit | auto | wrong | change only bound from omit |
| mild | (.05,.95) | correct | change only bound from tight |

Each fresh cell has R=4,000 attempts. Use zero-based i, data seed 18,262,000+i,
fit seed 18,362,000+i. A separately released confirmation uses exactly 16,000
attempts for that whole cell with data seed 18,270,000+i and fit seed
18,370,000+i. The [excluded pilot](R-bounds-pilot.md) has disjoint seeds.
Share seeds across cells within stage for comparability. No pooled counts
across cells, claims of independent corroboration, or decisions from differences
between cells. The sample size is fixed by p13. This replay cannot determine
consistency or an asymptotic rate.

## Eligibility and controls

For every fresh attempt preserve the fit and estimate inference statuses,
supplies_inference, support row, label, reason, warnings and failures. Inspect
the public ATE CI and SE, finite psi, level .95 and ordered finite endpoints.
Distinguish a withheld interval (verify explicit refusals on both properties)
from an invalid return or fit failure. Use [the audited ATE reader](../probes/R/primary_main.py).
Flag a zero SE, degenerate CI or CI excluding its center. Preserve any anomalies
and their original labels for review. Never replace a failed draw or silently
discard it. Hold interpretation on unresolved data, instrument, selection,
status or warning issues. Check each T01.binary fixed result for experimental
support with the actual bound and first-order and double-robustness explanation.
Inspect each auto result for other limits, including sparse arms. A supported
fixed fit on these two bounds warrants direct inspection regardless of coverage.
The auto control must actually demonstrate supported issuance. Flip live
labels and replace fixed reasons in the pilot to test the flag reader.
Separately test the count logic with synthetic errors, withheld intervals,
invalid returns and a mix of issued labels.

For **every** cell, primary comparisons are all issued intervals (pooled)
and issued intervals labeled supported. These groups can coincide. A supported
group empty by design receives no statistical verdict. Experimental and
unclassified summaries are descriptive. Report attempted R, selected/R,
issued/R, issued/selected, covering/R, state counts and miss directions.
For each selected issued denominator m, report coverage hits/m, mean
error psi−truth with MCSE = sample SD / √m and descriptive RMS reported
SE / sample SD. A bias signal requires m≥500, positive MCSE and absolute
mean error >3 MCSE. Require shifting every psi by +.05 and separately −.05
to trigger that rule in both directions, otherwise withhold a bias conclusion.
Judge bias only in fresh main. A conditional error can reflect eligibility
selection. A signal by itself cannot establish a numerical bug.
Every rate uses √(p̂(1−p̂)/denominator) and two-sided 99% Clopper–Pearson
limits, including all and none. Report undefined at zero denominator.

## Coverage decision and planning

Use [the fixed reader](../probes/R/bounds_stats.py). No coverage conclusion
for m<500. At .95 coverage MCSE is .00975, .00487, .00345 and .00172
for m=500, 2,000, 4,000 and 16,000 respectively. At m=4,000 and true .920
the gap to nominal is about seven alternative SEs. At SD .031 the bias MCSE
is .00049. The pilot prints exact binomial probabilities of a direct and a
near screen, before controls, conditional on all four m values at true
coverage .84, .885, .92, .93, .94 and .95. Read those and realized eligibility
before interpreting power. Per-comparison screens only, no familywise guarantee.

1. For m≥500 let U denote the upper exact 99% endpoint. A clear alarm
   requires U<.948. Move both CI endpoints 75% toward psi on exactly these
   draws. Require shortened U<.948 and a coverage loss of at least five
   percentage points, measured as paired lost hits/m. Otherwise unresolved.
2. If the estimate is below .95 and U lies in [.948,.952], request one
   independent 4R run of the entire cell **even if the control fails**.
   Combine that cell's triggers in one release. Judge only the triggering
   groups on confirmation with the same rule and controls. Report both runs
   separately. A failed first control still needs adjudication. A second
   near result is inconclusive. No more draws or top-ups.
3. No alarm does not establish equivalence. Read a supported miss against
   existing weak-overlap limits. A warned experimental miss goes to the
   scorecard. Inspect label, reason, warnings and the mix of issued results
   before assigning any severity. A pooled miss cannot be attributed to
   supported intervals without the separate supported comparison.

The [worker brief](R-bounds-worker.md) defines checkpointing, reservations,
the exact commands and recovery. Its production release requires actual pilot
timing and suitability review.
