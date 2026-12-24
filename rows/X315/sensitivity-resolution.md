# X315 calibration and execution sensitivity amendment

**Historical only.** Superseded by [plan rev 4](plan.md). No run authority.

Rev 1, 2026-12-24. Proposed before any independent extension or acceptance
draw. **Hold acceptance.** Lock a stricter design from archived pilot
inputs alone under fresh review. An infeasible or unresolved design stops
before extension. No draw, new search result or clearance is recorded here.

## Evidence and disposition

Read [plan §5](plan.md), [pilot](safety-pilot.md), [reading](pilot-reading.md),
[execution risks](execution-risk.md) and [residual analysis](residual-analysis.md).
Plans d871b125f279, library f56f55498c6 before X313. Library paths below
are in `tests/diagnostics/x315_safety/` unless stated otherwise.
The [saved forecast](sizing/forecast.json) payload digest starts e1853a93afee
and links to the [pilot summary](sizing/pilot/summary.json) 063ca47ffe0a.
Preserve both unchanged. Use law order 11–17, 21, 22 throughout.

The initial minimum-time vector V0 is (2400,3200,2400,2400,6000,2000,2000,4000,6400).
Its forecast assumes correct calibration and the declared symmetric
changed-pair alternative, with residual rate 5 × 10⁻⁷. These are lower
design bounds from `selected.comparison`, rounded for display.

| Ratio calculation at V0 | Calibration family | Whole safety |
| --- | ---: | ---: |
| Measured dispersion, normal quantile | .95512 | .92019 |
| Measured dispersion, finite bootstrap | .95212 | .91731 |
| Log ratio | .97495 | .93930 |
| Empirical lower tail | .97013 | .93465 |
| Common dispersion .90 | .76535 | .73737 |
| Each measured dispersion raised 10% | .87665 | .84459 |

The centered predictive screen has no vector meeting even the individual
floors. For example the best joint ordinary values on law 12 are .81568
and .82550. The reported zero for this screen means an empty qualifying
set. Its fixed-center counterpart exceeds .99998 jointly with finite B.
Keep the pilot fallback for all ten calibration targets. This decision uses
the uncertainty at the target and is independent of observed departures.
At V0 the observed fixed-center calibration product is .99743 and the
unrestricted predictive product .44398 before stochastic stops. The
predictive product with stops is zero. These union bounds do not estimate
the actual probability of a failed run.

The dispersion c is the bootstrap SD times √n on supported pilot draws.
The last column gives the weaker ordinary plug-in reading at V0.

| Law | c ATE | c EY1 | Smaller plug-in |
| --- | ---: | ---: | ---: |
| 11 | .72689 | .71682 | .99995 |
| 12 | .88546 | .86252 | .99864 |
| 13 | .75911 | .76173 | .99997 |
| 14 | .73437 | .75405 | .99999 |
| 15 | .71116 | .70556 | 1.00000 |

The common stress especially affects short rungs. On law 11 both
readings go to .96136, so their summed misses alone exceed .05.
The 10% stress also matters on law 12, whose two ordinary stressed
readings are .98065 and .98577. Its pilot ratios 1.00847 and 1.00504
with lower ends .8981 and .9079 indicate imprecision around the target.
The empirical standardized lower tails across the ten readings range
from 2.11 to 2.51 versus 2.57583. They give no reason to discount
dispersion risk. The separate optima in `calibration_checks` use one
scenario each. They establish neither simultaneous feasibility nor
finite-bootstrap robustness. **V0 fails the sensitivity checks.**
Keep the EY2, ATT and ATC imbalance flags, excess ATT discordance and
both mandatory law 22 extensions (.02338 and .88554 plug-in) regardless
of the amended calculation.

## Design to lock before extension

Apply this prospective amendment to sizing only. Preserve all laws,
rungs, thresholds, publication rules, witnesses, planned denominators,
prefix counts, seeds and stops. Compute on GCP after implementation and
design clearance. Evaluate the entire original `forecast.py:21–24` grid
with pilot costs and the original tie order. Use only the verified
400-draw inputs. No extension, registered or acceptance data enter.

1. Preserve every rev 2 forecast. For each target add
   **c★ = max(.90, 1.10 c)** using unrounded c. Compute both original-scale
   normal and finite-B passes for c★ with ratio 1 and exact .95 cover,
   integrating the same qualifying support counts. Use B=2000 and
   Beta(10,1991) with the existing integration bracket
   (`forecast_clauses.py:13–60,106–172`). At each N the two ratio
   integrands are Φ(.08√N/c★ − 2.57583) and
   Φ(.08√N/c★ + Φ⁻¹(U)). Each decreases in c★. Thus this envelope
   protects even a mixture of the two stressed dispersions across
   readings including finite B. It is a sensitivity range, without a
   confidence interpretation. Retain separate benchmark and inflated
   results and the log and empirical-tail diagnostics. Resolve any
   feasibility reversal or adverse discrepancy under review.
2. Require both original design calculations and both envelope
   calculations simultaneously, each at p = 5 × 10⁻⁷ **and** 10⁻⁶.
   The second rate is the next prespecified adverse stress, doubling the
   residual allowance because several mechanisms remain conditional.
   It is no upper confidence limit. Also require any larger independently
   justified credible rate fixed before search. A rate newly indicated
   later must qualify on the locked vector or progression stops.
   Keep .95/.004/0 on changed pairs, all count predictions, controls
   and full readings. Preserve the full adverse scenario table, observed
   predictive with and without stops, fixed-center plug-in and all
   departure checks. Diagnose every relevant discrepancy separately.
3. For a law at R use E = R plus 20 on each of 11–15, another 2000 on
   11 and 6000 on 15. A draw includes all versions and targets once,
   except for these explicit additional exposures. From the within-law
   lower bound after summing misses subtract E(10⁻⁹ + p) and truncate
   at zero. Charge common count failure once per reading. Multiply only
   across independent laws. Include 16 and 17 execution. Require .90
   per calibration reading, .95 calibration product and .90 whole
   product as in `forecast_search.py:27–102`. Apply the original 10⁻⁸
   numerical margin. The minimum of complete calibration products over
   required calculations times the common remaining product at the
   largest rate suffices by monotonicity. Check each result individually.
   This permits the existing cost frontier. Never multiply correlated
   target successes or average scenarios.
4. Minimize predicted fit seconds then total draws then lexicographic
   law-order R. Compare conservative and optimistic numerical brackets
   for both feasibility and winner identity. Ambiguity stops. Store
   the full factorized tables, minima, binding clauses, exposure totals,
   sensitivity results and every one-rung predecessor. Test reduced-grid
   enumeration against the optimizer, including a mixture where the
   separate stress products clear and the envelope fails, reversed
   bracket decisions, and a case passing only at the lower hazard.
5. Preserve V0 and every original trigger. Publish and hash the single
   amended vector V★ and complete comparison **before** independent
   draws. Check all plug-in, control, adverse and uncertainty triggers
   at both vectors. Any newly triggered calibration extension needs
   separate review and declaration before proceeding. No optimization on these diagnostics. The [extension](precision-extension.md)
   must independently re-evaluate both fixed vectors as declared for
   laws 21 and 22, retaining the original calibration inputs and all
   risk charges. Qualification requires V★ to clear the amended design
   also with the new count predictions. V0 remains a diagnostic
   reference with its original sensitivity failure. Apply the extension
   disposition even when V★ clears. No search after extension.

### Execution margin

At V0 the calibration exposure is 24,500 and total exposure 38,900.
The original p_max = 5.90361 × 10⁻⁷ is the last rate meeting the original
design floors. At 10⁻⁶ its products fall to .94041 and .89945.
The independent zero-stop illustration .96185 at that rate omits the
other gates. For every vector support reconstruction of original and
amended p_max separately. Test all floors at zero, record infeasible
if these fail, else bisect [0,1] for 60 steps retaining the feasible
endpoint with the same numerical margin. Use the smaller complete
product and all required reading floors. Print the seven pilot rates
with both products and (1−p)^(ΣE) for comparison. Recompute on both
fixed vectors with extension counts. Never infer p from p_max.

### Analytic design fixture only

Use the [pilot hypothetical fixture](safety-pilot.md) unchanged except
for 6000 on each calibration law, input c = .975/1.10 and therefore stressed dispersion .975 on every
reading and p = 10⁻⁶. Keep the fixture's 398/400 support, controls,
360/400 full and 120/400 changed on laws 21/22 at R=16000 each.
This checks the arithmetic independently of the actual search.

At N ≥ 5700 the working finite-B ratio miss is at most
P(Bin(2000,.001) ≥ 10) + Φ(3.091 − .08√5700/.975)
< .00004584 + .00095547. Allow .001005 including integration error.
Coverage miss is below .000005 by the .065 miss-fraction argument
in the pilot, since exp(−5700 KL(.065 || .08)) < .000095 and
exp(−5700 KL(.065 || .05)) < .0000042. Retain the pilot support,
control and changed-count tail bounds. Calibration miss is below
38100 × .000001001 + 10(.001005 + .000005 + .00000021) + 4 × 10⁻⁹
< .04825. Whole miss is below .04825 + 36000 × .000001001 +
22(.000402) + 4(.000296 + .00036) + 7 × 10⁻¹⁰ < .096.
This is a conditional feasibility witness for a design test only.

## Applicability of the residual assumption

The [category bounds](execution-risk.md) cover training loss, existence
of the penalized fits and the unpenalized law 22 rank and separation
exception (<1.84 × 10⁻¹¹). The [reviewed arguments](residual-review.md)
address finite targeting optima, nonconstant iid curves under the
stated conditions, bounded weights and normal-input tails. Keep these
analytic exceptions inside the 10⁻⁹ charge per exposure. Include the
remaining risks in one residual union per exposure.

* On 11–15 the cross-fit predicate fixes the branch. On 16, 17, 21 and
  22 the two-way veto preserves the tested sparse and concentration
  flags when their inputs agree. Neither identity ensures all statuses
  or successful numerical execution. Require exact discrete comparisons,
  mechanism reconstruction, both directions of transitions, exact S
  replay and every prefix check. Agreement on unsupported draws is allowed.
* Large training cells, regularized slopes on inherited fits, bounded
  predictors on 22 and positive weights support a stable-solver design.
  Keep optimizer failures, near-boundary prediction, targeting tolerance,
  degeneracy including cancellation of cluster sums on 15, undefined
  corrections, unanticipated refusal movement, control no-ops and numeric
  disagreements in the residual. A software defect independently stops
  the design. It cannot be averaged into a small stochastic hazard.
* The pilot's zero stops imply a one-sided 99% upper rate .01145
  at 400 joint draws per law and .20567 at 20 forced prefix checks.
  The two 400-draw controls each have the former bound. They share
  samples with primary fits. Never pool exposures for this argument.
  Neither these data nor the historical counts quantify the residual
  union at the required scale. At either design rate interpret only
  conditional power under stable execution. Require independent review
  of each mechanism and its diagnostics before relying on that premise.

### Law 16 with some interleaving

Full fitted separation of regions suffices but is stronger than needed.
An alternative sufficient condition in exact arithmetic uses the fitted
logistic coefficient b of v and vector u of six Gaussian slopes on the
original scale. Assume b > 8‖u‖ and a score cut preserving strict order
across it. Cut on the logit at intercept + 3.5‖u‖, ties to the left.
Only low rows with ‖W‖ > 3.5 can be on the right, and only high rows
with ‖W‖ > 4.5 can be on the left. This implication holds for data-dependent
coefficients. The exceptional events below use unconditional counts
given the fixed regions, without conditioning on the fitted coefficients.

Write q(r) = exp(−s)(1+s+s²/2) with s=r²/2, the χ²₆ tail at r².
Apply exp(−n KL(k/n || p)) to Bin(n,p) upper tails.

| Event | n | p | k | Bound |
| --- | ---: | ---: | ---: | ---: |
| Low rows with norm > 3.5 | 5600 | q(3.5) | 1001 | < 10⁻²²² |
| Treated low rows with norm > 3.5 | 5600 | .0065 q(3.5) | 20 | < 1.10 × 10⁻¹² |
| High rows with norm > 4.5 | 2400 | q(4.5) | 31 | < 4.88 × 10⁻¹² |

Also exclude ≥91 treated low or ≤1999 treated high as in
[residual analysis](residual-analysis.md). The five tails sum to
< 6.3 × 10⁻¹². Otherwise the left prefix has at least 4600 rows
and at most 120 treated. The right has fewer than 20 low treated.
Every final arm-1 block holds at least 20 treated. If the first block
ends in the prefix, its rate is at most the prefix rate. Indeed it
ends at an original isotonic boundary, and every following original
block, including any initial segment through a tie boundary, has rate
at least that first rate. If the first block ends beyond the cut and
there exists an all-low block, that block must be first because later
blocks cannot hold 20 low treated. Its rate is then at most 90/4600.
Either way 120/4600 < 2000/(8 × 8000), forcing a veto whenever an
all-low block occurs. See `src/cleverly/estimators/_propensity_calibration.py:96–225`
and `fits_guard.py:282–313`.

Thus a miss costs at most those tails **plus** failure of the fitted
margin or cut condition. The latter remains inside the residual
assumption. The population logit gap is about 7.23 with zero noise
slopes. At truth the expected information per Gaussian slope is
5600(.0065)(.9935)+2400(.9)(.1) ≈252. This gives a first-order
norm scale √(6/252) ≈ .154 versus a gap divided by eight of about .90.
This scale comparison motivates inspecting the fit. It supplies no
rare-tail estimate. The archived records contain region score ranges,
without fitted coefficients. No inference of b or u from those ranges.

## Read-only archive audit on GCP

Before locking V★, require a machine-readable audit of the original
records on the reviewed sizing worker. Restore the verified checkpoint
branch at 83d6c18c0e22. Keep source archives immutable. No fits,
new bootstrap draws or regenerated data. Use the pinned manifest,
summary and forecast in this row and the original reader semantics
(`run.py:135–156,182–205`, `records.py:29–181`). Validate digests,
payload links, unique keys, exact inventory and phase, including the
law 17 repair. Inspect the 3600 complete records **before** compaction.
Report all counts by law and version with keys of extrema. Use original
continuous tolerances and exact discrete checks. Missing evidence or
failure of any required integrity check stops progression.

1. Recheck stored errors, targeted convergence by group, all recorded
   g and Q convergence messages, iteration ranges and every train and
   validation count by fold. Require the original fold sizes, expected
   groups, no recorded convergence warning or failed fit and all required
   finite fields. Show zero-count cells and clipped-row counts by region,
   maxima of nuisance errors, raw g and Q ranges, weight and effective
   count extrema, minimum positive available SE, pre-calibration variance, shift,
   correction and df ranges with infinite df separately. Flag ≥2000
   iterations, predictions equal to 0 or 1, empty training arm-outcome
   categories and the minimum positive variances for review even on
   concordant fits. Preserve intentionally
   empty validation regions. These records capture selected warning
   categories and targeting convergence, without individual score
   residuals (`fits_nuisance.py:20–37,138–192`, `fits.py:75–78`).
2. For 16 compare the maximum low and minimum high raw arm-1 scores
   (`nuisance.cells` low and high for arm 1), report their minimum gap,
   count ties and reversals, and cross-tabulate by separated-low,
   screen reason and branch. Recompute each level's one-eighth screen
   from mass, carrier mass and overall frequency. Reconcile all 400
   vetoes including 335 separated-low draws. Investigate any overlap
   and the smallest absolute screen margins by arm. A separated-low escape,
   inconsistency with recorded levels, guard or status discrepancy stops.
   Overlap alone requires diagnosis, including applicability of the
   argument above. Never count an unobserved fitted-margin condition as
   verified. For all laws tabulate near-threshold counts, concentration,
   both support directions, refusal and status, including unrestricted
   160 separately where fitted. Reconcile the published tables.
3. For each control and target independently reconstruct finite h pairs
   from keyed endpoints and their critical values, M1 bypass records
   and derived uncal widths, same centers, positive stored raw
   pre-calibration variance where applicable, positive shifts and
   retained clustered midpoint and df. Recheck the original no-op
   tests, every pair and joint support count. The fit-time check of
   after/before is in `fits_readings.py:155–175`. The stored fields
   retain before and shift, so do not claim an independent second
   measurement of after. Recompute the ratio of sums, influence SD,
   skew and leave-one-out extrema against `aggregate.py:142–183`.
   Check all 2000 stored ratio replicates per target for the calibration
   readings and recover c, log c, quantiles and empirical tail. For
   controls verify the signed-off summary fields for bootstrap n, SD,
   mean and extrema. Individual control bootstrap replicates are absent.
   Compare SD with d/√400, and report extreme influence keys and shifts.

| Control | Target | Ratio | Bootstrap SD | Largest bootstrap ratio | Largest deletion ratio | Shift range on shipped fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 11 M1 | ATE | .84292 | .002820 | .85292 | .84352 | 1.126–2.438 |
| 11 M1 | EY1 | .83783 | .002878 | .84678 | .83845 | 1.130–2.513 |
| 15 derived | ATE | .84351 | .002674 | .85064 | .84417 | 1.092–2.511 |
| 15 derived | EY1 | .83835 | .002806 | .84789 | .83903 | 1.096–2.610 |

These [saved summaries](sizing/pilot/summary.json) show negative
influence skew (−1.56 to −1.50), bootstrap SD within 2% of d/√400
and a worst single deletion below .845. The signal is large against
.95 even with the most adverse observed resample. Keep every draw.
Investigate any discrepancy, unstable control or anomalous extreme.
An absent signal, unverified evidence, original integrity stop or
unresolved statistical flag blocks advancement.

## If qualification fails

Retain the failed tables and exact cause. Stop for reviewed redesign
if execution assumptions remain unsupported, a credible higher risk
fails, the common vector is infeasible or the extension leaves an
unresolved trigger. Do not revert to V0, choose a favorable sensitivity,
expand the grid automatically, buy draws after a result or alter a
gate. Any later revision requires a new scientific justification and
review before use. Keep phase 4 closed and all owners in place until
separate acceptance design, implementation, applicability and resource
reviews clear, including reconciliation with X313 and intervening changes.
