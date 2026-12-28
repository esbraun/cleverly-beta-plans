# X314 frozen check of the targeting repair
Rev 6, 2026-12-27

Prospective decision for [review 2](independent-plan-review-2.md),
[review 3](independent-plan-review-3.md) and
[review 4](independent-plan-review-4.md). Preserve all prior probe
results as diagnostics. This is a regression check. Passing it cannot establish
calibration, set a support threshold, replace independent studies or clear
the [hold](../../guide/process.md#holds). No launch under hold. Pin the chosen
method, bounds at each stage, candidate and reader commits, environment and
independent review before comparing outcomes. A change after looking needs
a recorded defect, a new review and disclosure of the prior results.

## Read ordinary and explicit fits first

**Order.** Subject to the hold and separate authorizations, first reproduce
the diagnostic cases, then read the two ordinary cells, then all three
canonical cells. Require passage before opening the repaired S4000 and S
acceptance results. Never choose a rule using those results. A reviewer
probe on a pushed commit is separate from a runner brief or acceptance
reading. This document authorizes none of them.

**References.** Use complete fits of the reviewed candidate C and the
unchanged shipping library D at `eccc61e254dce3543b2926218b3b6694e913a477`
(base of `a0e7ec11fe2`), with the same requested settings. For probe
reproduction also use the review's `e8935ffeb594` and identify differences
from D, including warnings and availability. Resolve discrepancies before
judgment. The automatic ordinary reference is D with auto, the explicit
reference is D at the registered pair. Never benchmark an ordinary fit
against L. Its long SE tail is a known failure. Keep the S references below.

Use Python 3.13, single-thread BLAS and OpenMP, isolated package roots,
the same recorded dependencies and the `e8935ffeb594` study harness.
Verify modules, requested and resolved configurations, data, row order,
fold vectors, raw predictions and truths by key before pairing. Preserve
warnings and failures even where the probe suppresses output.

**Required outside repeat before further route controls.** On the pushed
candidate compare with the original `e8935ffeb594`. Use the probes at
plans `8e279133f6bf:rows/X314/`, `NOGATE` unset, fresh files per version
and scenario and identical inputs, folds, learners and settings.

* [Fit probe](fit_probe.py) on M1000 auto [15,16) and M2000 auto
  [165,166). Both fits must return. Verify (10) independently at its
  returned outcome solve against the actual column scales and tolerance.
  Record the worst column and score on each key, including the formerly
  premature stop at 165. Read final (9) and convergence separately.
* [Route probe](route_probe.py) with 40 draws, indices 0–39 **each**
  for `mar`, `multimar`, both composite scenarios, all three canonical
  regimes and `ord_g_only` and `ord_Q_only`. Expect 360 unique pairs.
  Verify identical draw and fit definitions in the two package roots.
  Record every refusal, including the first failed step. Require zero
  new fit losses by key and kind. The first point alone cannot verify
  availability of all requested outputs.

**Separate availability check before further fixtures.** Preserve the
same pairs and instrument the readout for warnings and all outputs.
Require zero new losses of a fit, point, SE or interval by route,
key, target, dependent output and union. Preserve expected refusals.
Investigate any discrepancy, missing or duplicate key or changed
eligibility. Recheck a changed route before extending its fixtures.
Apply [the same requirement](plan.md#required-coupled-updates-on-shared-paths)
to each further affected registration, setting and size before its own
controls. The nine kinds do not cover AdaptiveIPTW or all callers.

Only the focused outside repeat above is requested for the fourth review
while the treatment step is unchanged. It does not authorize a panel run.
Before acceptance
verify D as above. Retain the wider diagnostic requirements below for
the separately authorized comparison. Count overlapping witnesses once
per specification and keep all probes out of the five acceptance cells.

| Cell in reading order | Diagnostic indices i | Acceptance indices i (inclusive) |
| --- | --- | --- |
| M1000, M2000 separately, automatic | 0–199 each | 200–999 each |
| outcome_correct, treatment_correct, both_correct separately, n=3000, (.01,.99) | 0–19 each | 800–1599 each |

* For M use `e48ebdc75465:rows/X314/fit_probe.py`, `sample` and the full
  `job` call with `NOGATE` unset. In draw order use `default_rng(930000+i)`,
  three independent standard normals W, binary A with logit
  $W(.8,.4,-.4)^T$, then binary Y with logit $-.3+.5A+W(.6,-.4,.3)^T$.
  Use the probe's 150-node normal quadrature (variance .61), EY1 and ATE,
  fold seed 940000+i, both logistic learners (C=10000, max_iter=1000),
  both reduced linear regressions, cross-fitting and foldwise univariate
  reductions. Keep constructor defaults as in that call.
* For each canonical regime use `tests/studies/canonical_drtmle.py`,
  `draw_scenario(scenario,3000,i)` and unchanged `fit_cleverly(frame,scenario)`.
  Use its quadrature truths, EY0, EY1 and ATE, regime-specific interactions,
  supplied ten unstratified folds (replicate seed + 1), pooled univariate
  reductions, Q and g guards, drtmle order, both caps 100 and tolerance
  $10^{-10}$. `tests/studies/evidence/seeds.py` permits indices beyond
  the registered 800. Verify draw seeds and fold assignments, including
  checking for seed collisions with the registration. Preserve any overlap
  and disclose it. This comparison cannot renew the registration.

For diagnostic review start with i=0–9 per cell, then complete the listed
prefixes. Require no new losses on these witnesses too. Separately reproduce
the ordinary M2000 explicit stress probes (.01,.99) i=0–39 and
(.0001,.9999) i=0–199 to localize stopping and clipping effects. Report
all losses and investigate regressions. These stress variants do not
set interval margins. Keep the three S sentinels separate from the full
panel decision. No probe contributes keys to the new five-cell summaries.

**Former-rule endpoint.** At each reached production or carry decision use
that population’s actual incoming logit x and the full proposed increment
He from the new production solve. Compute r = expit(x + He) preserving
exact zero increments. Set h = r on auto, otherwise clamp r only to the
requested numeric pair. Neither the cumulative envelope nor the segment
fraction enters h. Compare r with h for old clipping, then apply the strict
increment test on changed rows. Use h for the old group ratios against
the frozen effective entries, including binary complements formed after
this operation. Separately retain projected wall contacts and actual
committed ratios. This describes local tests on a changed trajectory,
without reconstructing an old fit.

Count first hits only at decisions the old checks would inspect. Exclude
optimizer trials and unused rows. Mark unformed or invalid proposals,
including skipped zero-fraction carries and unavailable saturated values,
unevaluable with reason. Do not impute passes. Report such counts and
the denominator separately. A singleton at .01 with odds multiplied
by four has r = .04/1.03. Auto gives a ratio above three and no old
clipping. With explicit (.005,.025), h = .025 gives ratio 2.5 and only
the increment test fires. The automatic wall .03/1.02 cannot replace h.
Also pin entry .1 and r = .5, where auto ratio five and no clipping
contrast with the wall at .25. With (.05,.2) the ratio is two and the
increment test fires. Mutating the reader to substitute the new wall
or committed value must break the auto cases.

**Attribute losses.** At each reached treatment decision on these panels
and S, independently evaluate both old tests on the same proposed state,
before short-circuiting. Record (i) active clipping with absolute proposed
logit increment strictly above $\log 3$, (ii) cumulative group probability
ratio outside [1/3,3] using the original fixed-entry groups at
`a0e7ec11fe2:src/cleverly/fluctuation/_treatment_path.py`, and their
intersection. Include tiny groups and equality counts. Distinguish clipping
from entry projection and a logit increment from a log probability ratio.
Cross-tabulate neither, each alone and both by key and step, separately
for rejected trials, accepted updates and terminal decisions. Give counts,
expected and observed arm mass, group sizes, first and worst values,
production versus training slab, fold, arm, round and closing. Keep score
pass with failed correction test, numerical failures, revised safety action
and actual loss reason separate. Flag unreached states explicitly.
On completed paths show the keys and paired coverage and SE summaries
that each old veto alone and their union would have removed at first hit
with the path otherwise fixed. These are descriptive deletions only.
They cannot identify later outcomes after an actual abort. Never disable
a safety check to produce an acceptance value.

## Five-cell decision against D

Use all 800 keys per cell. Count failed fits, missing or unusable points,
SEs or intervals and new withholding by key, target and union. Keep every
warning and retain convergence and exit transitions. Require no more losses
than D, **zero** newly lost keys in either a target or the union and
complete paired readings for the interval gates. A missing D result too
requires investigation and blocks a complete-panel decision. No exchange
of lost for recovered keys, conditioning on convergence or survivor analysis
for passage. With zero losses in 800 the exact two-sided 99% upper limit
is $1-.005^{1/800}=.00660$. A 1% new-loss probability with independent
keys gives $1-.99^{800}>.9996$ probability of detecting at least one.
This is stringent even for rare losses. At .001 the probability of seeing
none is only .449 per cell. The requirement is preservation of these
specific fits, with no assurance of zero population risk.

For every cell and target compare C with D on the full cell using the H
and three B definitions and both columns of the matched interval table
below, extending EY1's scale to EY0. Also apply the full-panel gross vetoes
below to both C and D. Report all original-scale diagnostics below and
investigate every new SE over twice its full-cell median. Reconstruct
scores and decisions as below. Neither isolated low SEs nor a gain on one
target can excuse a miss elsewhere. Use exact two-sided 99% rate intervals
and the same paired percentile procedure as below, now drawing 800 indices
per resample. In table order number the five cells j=0,…,4. In increasing
i order use `Generator(PCG64(950000+j)).integers(0,800,size=(10000,800),dtype=int64)`
once per cell. Share indices across targets and fits. Apply the same
invalid-reading rule. Test that a singleton new loss, paired coverage
drop of .10 and one-sided SE rescaling by .70 or 1.40 each fail.

**Final scores and counts.** Use [the movement-limit definition and
budget](movement-limit.md). On all keys read the actual outer exit,
closing cap, final convergence, failure, public score check and support
separately. Cross-tabulate D against C by cell, target and union. Split
nonconvergence into witnessed movement limits, free caps and other reasons. D has
no new segment disposition. Count all losses and gains separately,
including score-check failures and exits from clear support. Give exact
two-sided 99% rate intervals and paired differences with the same indices
as above. Show the signed scores, both shares, (9) subtotal, maximum,
quantiles and worst keys, and paired interval results on the held keys.
Keep empty incidental strata explicit. Do not select the full-cell
decision on the basis of any of these strata.

In **each** 800-key cell require all three conditions.

1. Every C nonconvergence must have a verified movement limit or
   free cap under movement-limit rev 2, even when D also failed.
   Report both counts and transitions separately. Use condition 3
   for both. A matched D miss cannot excuse an unexplained C miss.
2. Require **more than half** of the full cell to converge on **both**
   fits (at least 401 keys). A method that typically loses the original
   solved fit cannot pass on the strength of small residuals alone.
   This is a finite-panel minimum for retaining a typical solved pair,
   independent of the observed size of the held group. It supplies no
   population guarantee and does not replace the stricter later
   [clear-yield requirements](boundary-design.md).
3. Zero C nonconvergences over the 0.10 SE budget on either share for
   any required target. An unavailable required share also fails. Count
   held and free-cap fits within budget as **nonconverged**. Retain all warnings,
   experimental qualifications and existing withholding.

Test 400 versus 401 jointly converged pairs, a swapped loss and gain,
a fabricated held exit and one over-budget arm despite an in-budget
difference. The count comparison permits more raw nonconvergences only
under these conditions and all availability and interval gates.

**Resolution.** For context, the nine Cleverly rows in
`eccc61e254dc:tests/canonical/drtmle/summary.csv` have coverage .929–.958
and reported mean SE ratios .977–1.038 (rounded). The review's M2000
auto coverage was .945 and .925. These historical summaries make the
gross vetoes plausible but do not establish current paired behavior.
If coverage discordance has probability q and net
difference d, the paired standard error is $\sqrt{(q-d^2)/800}$. At
q=.04, d=0 this is .0071, giving an approximate 99% half-width .0182.
The .03 point gate is over four standard errors away. A loss of .05
at q=.08 crosses that gate with about 98% probability by a normal
approximation. For B, the log ratio subtracts the paired log SD change
from the paired log SE-summary change. Under joint normal points with
correlation .95 the log SD difference has approximate standard error
$\sqrt{(1-.95^2)/800}=.0110$ by the covariance of squared normals.
If the paired log SE-summary change has standard error at most .005,
the sum bound gives .016 and a 99% half-width .041, inside even
$\log(1.07)=.0677$. A 15% upward scale error then exceeds the point
gate by over four standard errors. These are planning examples, conditional
on pairing strength and tail behavior. Report actual discordance, point
correlation and bootstrap variation of both components for every summary,
including the median and RMS. No normal assumption enters the decision.
Exact identity passes every paired margin. There is no joint power claim.

## S4000 and S fixed pairs and positive controls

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
* On S and S4000 separately retain the same final disposition, share
  and transition tables for O, L, C and P. Apply the 0.10 SE budget to
  **every** C and P nonconvergence, including those outside solved masks.
  Diagnose every other exit. Keep the original solved-mask minima below.
  The ordinary majority comparison uses D only. O's known defect makes
  it unsuitable as a convergence standard.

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
