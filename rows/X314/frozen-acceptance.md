# X314 frozen check of the targeting repair
Rev 2, 2026-12-24

Prospective decision for [finding 1](independent-plan-review-2.md). The old
outcomes informed the design. There are no candidate readings. This is a
regression check on difficult known inputs. Passing it cannot establish
calibration, set a support threshold, replace independent studies or clear
the [hold](../../guide/process.md#holds). No launch under hold. Pin the chosen
method, bounds at each stage, candidate and reader commits, environment and
independent review before comparing outcomes. A change after looking needs
a recorded defect, a new review and disclosure of the prior results.

## Fixed pairs and positive controls

Take exactly the 400 pilot keys 00000–00399 **separately** for S (8,000)
and S4000 (4,000) from plans `11b74042d4ff:rows/X314/pilot-data/pilot/`.
Verify row digests and the original schedule, draw and fold seeds from
`phase_jobs("pilot")` at library `e8935ffeb594` under `tests/studies/drtmle_sparse_support.py`.
Keep the `drtmle_sparse_support_laws.py` sample, covariates, learners, ten folds,
guard, order, stopping and truths. Pair all four full fits by (schedule cell, draw). Verify the
filename, run digest, full metadata and n against the schedule. Both rows use
law S, but their cells are S and S4000. Reject a fixture swapping equal draw
numbers across sizes.

| Fit | Automatic bounds as shipped by that version | Explicit (.0001, .9999) |
| --- | --- | --- |
| Original harness e8935ffeb594 | O | L |
| Chosen targeting fix on the reviewed solver (base 613d6582743) | C | P |

Use the same ordered inputs, fold assignments and raw initial predictions.
Verify hashes, package roots and settings. Save actual limits, contact and
path clipping separately for each stage. Do not substitute a retarget,
reclip a completed fit, assume L inactive, or apply the proposed support
screen in the decision. Compare the original numerical report before its
pilot warning. Preserve the delivered intervals and all existing restrictions.
Verify O against every archived point, SE, endpoint, truth, split count,
round, exit, convergence and score (discrete fields exact, floating fields
with the tolerances in [the trace](trace_frozen.py)). Investigate discrepancies
before any decision. No exclusions, replacements, pooling or expansion.

Require reproduction of the adverse controls. O on S has 204 stalls, 108
final nonconvergences and 107 ATE SEs above twice its original-scale
median. Its first 100 have 44 final low-region mean ratios above three
as defined below. O on S4000 has 44 tolerance exits with 28 EY1 and 29 ATE
intervals covering. Preserve keys 7, 35 and 44 on S and the first offending
step in the paired record. A reader must reject O in place of C. Test that
it also rejects a missing key, an empty tolerance group, a changed reference,
a displaced solved fit, an SE rescaling by .70 or 1.40 and a coverage loss
of .10 even if both candidate arms change together.

## Mechanism and score gates

For each region v=0,1 and arm a=0,1 use **all** rows of that region.
Let g be the actual bounded probability used in the corresponding score,
clipping the binary treated column before complementing. Record at entry,
each accepted update (including closing) and the returned curve

$$
R_t=\overline{g_t}/\overline{g_{\rm entry}},\qquad
K_t=\overline{1(A=a)/g_t}.
$$

Also show raw initial and final means, the observed arm fraction, true
probability, rowwise log changes and quantiles, pinned fractions and the
first and worst excursions. Use the original fitted prediction bounded
under the fit's own targeting policy as entry throughout. Report the change
from the raw fit to entry separately. Check the final state independently
from `reported_mechanism` and the curve. Retain rejected proposals as traces.
The review's witness is R for v=0, a=1. K measures whether the corresponding
inverse weights reconstruct the region's mass. Both may depend on outcomes
through the fitted updates.

* Require **zero** C or P keys with R above 3 or below 1/3 at any accepted
  or final state, including stalls, caps and solved fits. Report equality
  and counts outside [1/2,2] too. Three is the review's gross excursion,
  applied symmetrically. A later return cannot erase use of a bad update.
* Prevent smaller systematic drift. In each region and arm require both
  the median and 95th percentile (linear interpolation) of final |K−1|
  for C and P to be at most
  the corresponding L statistic plus .05 on the full panel. Report paired
  changes, maxima, and all |K−1| at least .5 with their L and O values. This
  allows five percentage points of additional mass error while retaining
  rare-region sampling variation in the reference. Diagnose any new loss
  of half the mass or more before acceptance. Verify the production
  diagnostic independently on every fit where applicable. The v partition
  is a study witness only. No production decision may use simulated truth.
* Recompute (8)–(10), scales and both stopping decisions at their respective
  states using the original relative **or** absolute test for each equation
  (`src/cleverly/estimators/targeting.py`, `_solved` at 613d6582743). Trace failures,
  caps, warnings and contract changes as in [bound analysis](bound-analysis.md).
  False success, a missing required diagnostic or an unexplained numerical
  failure blocks acceptance. A smaller score cannot offset displacement.

## Matched interval decision

For fit X let T(X) mean outer tolerance exit and F(X) mean final convergence
after closing. For **each target and size** use the following masks, applying
every mask identically to all four reports, irrespective of their own exits.

1. All 400, T(O), F(O), T(C), F(C), and T(C) intersected with F(C).
2. Also T(P), F(P) and their intersection. Require at least 100 keys in
   each candidate mask and at least 40 in each original mask. These minima
   retain a quarter of the panel for the new solved comparisons and keep
   the 44 original S4000 witnesses binding. At nominal .95 the binomial
   standard errors for 100 and 44 are .022 and .033. At 44 one additional
   net miss costs .023 and two cost .045. A smaller group is unresolved
   and blocks passage. Never rescue it by combining exits.

Show matched changes on the O-displaced keys, T(L), F(L), the fit-specific
exit by convergence tables and every transition, including lost tolerance
exits. Tabulate each version's own conditional results separately. Differences
between differently selected populations do not measure the paired effect.
Empty incidental strata stay empty. Investigate any remaining large errors
there. No interval may be dropped because it carries a warning.

Coverage H uses the actual inclusive 95% endpoints against the arm truth
or difference truth. On each mask compute the sample SD (divisor m−1) of
each version's **own** points and divide that version's mean, median and
RMS SE by that SD, giving three B statistics. Use logit points and truth
and SE / [point × (1−point)] for EY1, identity for ATE including
MOVER. Repeat descriptively on original scales. Report bias/SD, SD, SE and
width quantiles and maxima, counts over twice each full-panel SE median,
both directions of coverage discordance, point shifts and SE changes.

For **every required mask** compare C against L, C against P and P against L.
L is fixed so common changes to both candidate arms cannot set the benchmark.
For each ordered pair X,Y require all the following on the inference scale.

| Statistic | Observed gate | Entire paired 99% interval within |
| --- | --- | --- |
| H(X) − H(Y) | [−.03,.03] | [−.06,.06] |
| B(X) / B(Y), each of mean, median and RMS | [.93,1.07] | [.86,1.14] |

The point margins use the [development design](boundary-design.md)'s
three coverage points and seven percent scale tolerance as maximum changes.
The outer limits reject uncertainty spanning twice those changes. RMS
keeps a tail visible even if mean and median offset it. Report the same
contrasts against O. On S require C to have fewer final low treated
R above three and fewer original-scale ATE SEs above twice its own
full-panel median than O. Retaining O's coverage by inflating SEs
would leave the original defect.

On all 400 and on the three candidate C masks also require H at least .85
and mean and median B in [.75,1.25] for C and its matched L. These broad
vetoes guard against a shared gross failure (including the review's .77
example). A ten-point loss from .95 or a quarter-scale discrepancy is
large relative to the paired margins even at 100 keys. These checks
license no claim about smaller deficits. If C and P are
identical by construction, verify that identity and state it. They supply
one reading, with the frozen L and adverse O comparisons still mandatory.

Give exact two-sided 99% binomial intervals for each rate, including
discordance and zero-event counts. Use the original pilot bootstrap seed
for each schedule cell, `phase_jobs("pilot")[1][cell]` with cell S or S4000,
and sampling order from `drtmle_sparse_support_metrics.py`
at e8935ffeb594, 10,000 paired resamples of 400 complete keys with replacement,
same indices for every fit and target. Reselect masks, recompute all SDs,
ratios and differences, then take linearly interpolated .005 and .995
quantiles. Any missing, nonfinite or invalid required reading, zero SD or
undefined required resample blocks passage. Identical pairs can give a
point mass at zero difference or unit ratio. Report the exact discordance
upper limit alongside it. Even zero events in 44 keys permits about 11%
at the upper end. Near-identity of coverage on those keys is intentional for
this regression check. One discordance passes the observed margin but normally
fails the interval gate. Conditional on 44 selected copies, three repeats
of the discordance give 3/44 above .06. See the [paired calculation](frozen-acceptance-review.md).
Test zero and one discordance with fixed indices showing both the point
and interval decisions. A failure triggers diagnosis and implies no population
difference on its own. These are finite-panel stability checks with pointwise
uncertainty, never population equivalence or evidence for nominal coverage.

## Disposition

All gates are conjunctive. Preserve each failure and key. Stop for diagnosis
and independent review in X314 on a miss, unresolved gate or unexplained
adverse trace. Recheck the affected evidence against the actual shipping
diff. Do not change a margin, select a different subset, widen intervals
or use sparse labels to pass. If a sound repair cannot support an interval,
withhold it on the implicated fits, including dependent contrasts and
bands. Give the reason and retain stronger restrictions. A withholding
path requires separate reviewed trigger, propagation, availability and
retained-interval checks. It cannot pass this repair test by deleting cases.
Only the independent reviewer can decide clearance.
