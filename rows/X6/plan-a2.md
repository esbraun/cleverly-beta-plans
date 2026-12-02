# X6 (a2) plan: a corrected interval at the first quartile

Rev 1, 2026-12-02.

Planner: cloud thread "Continue X6 part (a2)" (h3vi15). Code cited at cleverly-tmle `3950cfd5`
(main after #974). This file is the plan of part (a2) only; `rows/X6/plan.md` (rev 8) holds the
rest of X6 and its diagnosis of part (a) (2.1.2 to 2.1.6), which this plan does not repeat.
**[derivation]** marks this plan's own reasoning.

## Summary

The default interval of a `ContinuousSurvivalTMLE` risk or risk difference becomes a Student t
interval on its shipped scale (logit for a risk, identity for a difference, log for a ratio,
range-logit for a restricted mean), at the moment degrees of freedom of the estimate's own
influence curve, $\nu = \max(\texttt{small\_sample\_df}, 5) = \max(2/r^2, 5)$ with
$r$ = `variance_rel_sd`. The standard error does not change (still the switched variance). On the
36,000 committed fits of `continuous-survival-variance` it brings every first-quartile coverage
outside the heavy-weight cell inside the calibration band (24 of 24 rows, against 21 of 24 for
the shipped interval), and harms no median or upper-quartile row (57 of 60 inside the band,
against 54). Those fits chose the candidate, so a new study on held-out laws decides whether it
ships, and the records that read the default interval are recomputed or regenerated.

| step | what | where it runs |
| --- | --- | --- |
| PR A2 code | the t reference on the range-logit, identity, log and restricted-mean paths of a continuous-survival estimate; `effective_df` reported | cloud |
| study | new `continuous-survival-early-interval`: held-out laws, the 4,000-unit cell, ship rule, share-floor read | cloud or local per `guide/studies.md` after the pilot sizes it |
| recompute | `continuous-survival-variance` readings and floors from its committed `variance-rows.csv.gz` (it stores $r$ per fit) | cloud, minutes |
| regenerate | records that store no $r$ (5.3) | local queue (largest), cloud for the rest |

## 0. Sources and evidence read

- Code (first-hand at `3950cfd5`): `src/cleverly/inference/influence.py` (`satterthwaite_df`
  902-950, `ParameterEstimate._small_sample_df` 1388-1395, `effective_df` 1406-1420,
  `interval_scale` 1423-1440, `_range_scale` 1442-1465, `_interval_limits` 1751-1790);
  `src/cleverly/inference/sparse.py` 1-50 (`variance_rel_sd` $=\sqrt{(\hat\kappa-1)/n}$);
  `src/cleverly/inference/delta.py:420-480` (`skew_widened_ci`);
  `src/cleverly/survival/result.py:1000-1070` (`build`, `make_estimate` per target).
- Docs: `docs/technical-reference/continuous-time-survival.md` 186-292 (the switched variance,
  "Why the early-time interval under-covered"); `docs/technical-reference/inference.md` 39-220
  (small-sample scale, skew-widened t, MOVER, the asymmetric-wald study);
  `docs/technical-reference/method-evidence/continuous-survival-variance.md` 155-245 (the
  calibration rule and the eight first-quartile rows outside it); roadmap X6 (a2) row
  (`docs/roadmap.md:779`).
- Committed data: `tests/canonical/continuous_survival_variance/variance-rows.csv.gz` (per fit:
  estimate, IC, PV and oracle SEs, `variance_rel_sd`; 5 cells, 6,000 fits each, 18 rows per fit);
  `continuous_survival_bootstrap/early-time.csv` and
  `continuous_survival_bootstrap_cross_fitted/calibration.csv` (first-quartile bootstrap readings).
- Literature, as `docs/references.md` records it (read first-hand by earlier threads; not re-read
  here): Fay and Graubard (2001) Appendix A, the moment degrees of freedom that `small_sample_df`
  computes; Kauermann and Carroll (2000, SFB 386 DP 189) Theorem 2, the coverage loss of the
  normal interval from the noise of a sandwich variance; Brown, Cai and DasGupta (2001), the
  logit interval of a proportion; DiCiccio and Efron (1996) display 6.6, the acceleration.
  References.md states that no source derives the moment df for an influence-curve estimator.
  That gap is this plan's too: the t reference is **[derivation]** by analogy with a sandwich
  variance, and the study is its evidence (2.3).

The exploratory scripts and outputs are in `rows/X6/exploratory/a2/` (run against a cleverly-tmle
checkout at `3950cfd5`; `pip install scipy pyarrow`).

## 1. Scope

### 1.1 What ships, if the study's ship rule passes (4.2)

- Every estimate of a `ContinuousSurvivalTMLE` result that reports an interval from its influence
  curve (risks, risk differences, `contrast()`, `ratio()`, `rmtl()`, `rmst()`) takes the t
  reference at $\nu = \max(\texttt{small\_sample\_df}, 5)$ on the scale it uses today. A risk keeps
  the logit scale (its interval moves inside $(0, 1)$ as now), a restricted mean keeps the
  range-logit scale, a ratio keeps the log scale, a difference keeps the identity scale.
- `std_error`, `variance_source`, the switched variance and the support rule's inputs do not
  change. `effective_df` reports $\nu$, `to_frame()` carries it, and `summary()` prints the df
  column as it does for `skew_t` estimates.
- The test inverts the interval, as on every asymmetric interval (`inference.md`, "On both
  asymmetric intervals the test inverts the interval").
- `variance="influence_curve"` takes the same t: the reference reads the curve's noise, not the
  choice of variance.
- A bootstrap interval (`bootstrap_interval=`) is unchanged.
- If the study also lets the share floor fall (4.3), `SHARE_FLOOR_DEFAULT` falls from 0.40 to the
  value it reads, and the first-quartile risks and differences that meet every other floor read
  supported.

### 1.2 Out of scope

- The heavy-weight shortfall (V2). The t lifts V2's first-quartile rows by 0.02 to 0.04 but leaves
  three of them near 0.88 to 0.91, with the oracle SE covering 0.95 to 0.98: the standard error
  itself is 15% low there, which no reference distribution repairs. (a2) measures it again on a
  held-out heavy-weight cell (reported, 4.1) and the roadmap entry keeps it open with the new
  number. No label detects heavy weights.
- Other estimators (`ContinuousLongitudinalTMLE`, the discrete-grid survival fits). The same
  argument may apply; each needs its own evidence.
- The band. Its critical value and half-widths are unchanged (3.3).

## 2. Theory and the screen

### 2.1 What the committed fits say the failure is

On the 6,000 fits per cell of `continuous-survival-variance`, at treated cause 2 at the first
quartile (about 9.5 to 16 expected events), with the switched SE $s$ (`explore2.out`,
`explore3.out`):

- With the true SD in place of $s$, the identity-scale Wald interval covers 0.949 to 0.952 in every
  cell but V2. The estimate's sampling law is close to normal at that row.
- With $s$, the identity interval covers 0.870 to 0.903, and the misses are one-sided (estimate
  too low: 0.08 to 0.11 against 0.02 to 0.05 above). The estimate and its SE are correlated
  (0.68 to 0.77): a draw with few early events has both a low risk and a low SE.
- The shipped logit interval covers 0.920 to 0.931 with $s$, and 0.914 to 0.932 with the true SD.
  The logit map repairs part of the correlation but overshoots the normal sampling law.

So the remaining shortfall is the studentization: the variance estimate is noisy
(median `variance_rel_sd` 0.37 to 0.47 at that row, a Kish count near 10) and moves with the
estimate. This is the case Kauermann and Carroll's Theorem 2 describes for a sandwich variance,
and the case the moment df of Fay and Graubard addresses **[derivation]**: a t with
$\nu = 2/r^2$ matches a scaled chi-squared law to the first two moments of the variance estimate,
and $r^2$ is that estimate's squared relative SD (`sparse.py:16-18`), so $\nu$ is the same
quantity `satterthwaite_df` already computes for the skew-widened t (`influence.py:902-917`).

### 2.2 Candidates screened on the committed fits

Read under the variance study's calibration rule (SE ratio's 99% interval inside (0.93, 1.07),
coverage's inside (0.92, 0.98)), with the SE ratio of a t interval read at its effective width
$q_\nu s / z$ in the first two count columns (`explore5.out`); the third column reads the coverage
clause alone (the t does not change $s$, whose SE-ratio clause is the shipped row's):

| candidate | first-quartile rows passing, excluding V2 (24) | passing, all 30 | coverage clause alone, excluding V2 | median/upper rows passing (60) |
| --- | ---: | ---: | ---: | ---: |
| shipped (switched SE, logit levels, identity differences) | 19 | 21 | 21 | 54 |
| influence-curve SE, shipped scales | 10 | 10 | | 37 |
| switched SE + t($\nu$), shipped scales (**chosen**) | 9 at effective width | 10 | **24** | 47 at effective width; 57 on the coverage clause |
| influence-curve SE + t($\nu$) | 8 | 10 | | 47 |

The identity-scale t for risks, the Wilson inversion at an effective sample size with MOVER
differences, and the logit interval at the true SD were read row by row, not counted under the
rule; their readings are below.

Readings that decide the choice (`explore4.out`, `explore5.out`, `explore6.out`):

- **Chosen: switched SE + t.** Treated cause 2 at the first quartile covers 0.943 to 0.955
  (was 0.920 to 0.931); every other first-quartile row outside V2 covers 0.934 to 0.972. The
  interval widens by $q_\nu/z - 1$: 3% to 10% at most first-quartile rows, 14% to 29% at treated
  cause 2, 1% to 6% at the median and upper quartile, and by at most 3.8% where an estimate reads
  supported today ($r \le 0.2458$, $\nu \ge 33$).
- The t is needed on the logit scale for a risk: on the identity scale treated cause 2 covers
  0.906 to 0.929, because the misses stay one-sided.
- Read at its effective width, the t interval fails the SE-ratio clause (1.06 to 1.13 at the
  sparsest rows). That clause measures the variance estimator, and the t leaves the variance
  estimator unchanged; the plan reads the SE-ratio clause at $s$ and the coverage clause at the t
  interval (4.3). Over-coverage is bounded by the coverage clause's ceiling of 0.98; the highest
  row reads 0.972 (V3 control cause 2), inside it.
- Wilson inversion at an effective sample size moves the misses to the other side (treated cause 2
  0.908 to 0.927, now short above) and is no better than the logit interval; MOVER differences
  built from it fall to 0.896 to 0.934. Rejected.
- The skewness shift (plan.md 2.1.4) gained nothing on exploratory fits; the skew-widened t's
  acceleration term needs each fit's curve, which the committed rows do not hold. It is read in
  the pilot as a reported variant (4.1), and enters only if the pilot shows a gain.
- The full-refit BCa interval (part (d)) covers treated cause 2 at 0.950 in sample (3,198 fits)
  and cross-fitted (998 fits), but 0.927 to 0.931 at control cause 2 and the cause-2 difference
  cross-fitted, at 500 refits a fit. It stays the experimental option it is.

### 2.3 What is claimed

Asymptotic validity is unchanged: $\nu \to \infty$ at rate $n$, so the t interval approaches the
Wald interval. Nothing derives the second-order coverage of a t interval at the moment df for a
TMLE influence curve **[derivation, unproven]**; the claim is the study's measured coverage on
held-out laws, and the label it sets.

## 3. Code (PR A2)

### 3.1 The reference

`ParameterEstimate._range_scale` returns `None` when `reference_df` is set
(`influence.py:1461`), and `_interval_limits` passes `df=None` on the range-logit path
(`influence.py:1767-1773`). A t reference on a risk therefore needs a change in the shared core.
To keep every other estimator bit-identical:

- A new frozen field on `ParameterEstimate`, `curve_t_reference: bool = False`
  (name to settle in implementation review). When true, `effective_df` returns
  `max(small_sample_df, 5)` (None when the curve is missing, as now), and `_interval_limits`
  passes that df on every path: range-logit, identity, log ratio and transform.
  `_range_scale` keeps the range-logit scale under it. `interval_scale` keeps its names
  (`"range_logit"`, `"identity"`, `"log"`), and the frame's `effective_df` column says the t.
- The p-value path (`influence.py:1597-1625`) reads the same df.
- `survival/result.py` `build` (1027-1049) passes `curve_t_reference=True`; `contrast()`, `ratio()`,
  `rmtl()`, `rmst()` and the rebuilt switched estimates (1261-1272, 1884) carry it, with the df
  of the derived estimate's own curve.
- `interval_reference` (sensitivity limits) and the E-value read the interval rule as they do
  today; each gets a test that it reads the t.

### 3.2 Support

No change in PR A2 to `support()`; the floors change only through the study (4.3) and the
recomputed variance-study floors (5.2), as constants checked against `floors.csv` by
`tests/unit/test_continuous_survival_variance_design.py`.

### 3.3 The band

The band's critical value $\hat c$ and half-widths stay. The band slice contains the pointwise
interval only when $\hat c \ge q_\nu$; at the sparsest first-quartile rows $q_\nu$ reaches 2.2 to
2.3, above a typical $\hat c$. `continuous-time-survival.md` states that non-nesting, as
`inference.md` does for `skew_t` members (1196-1212). Whether the band should take
$\max(\hat c, q_{\nu,j})$ row by row is open question 8.2.

## 4. Study `continuous-survival-early-interval` (new)

Design here is a sketch for the plan review; the declaration and its design review follow the
implementation, as for every study ([guide/studies.md]).

### 4.1 Cells, declared before any fit on them

None of V1 to V7 is reused: they chose the candidate.

| cell | law | why | role |
| --- | --- | --- | --- |
| W1 | base law with cause-1 rare (cause-1 intercept lowered so the treated cause-1 count by the first quartile is about 10), times re-read as that law's quartiles | a sparse cell in the other cause, and the other arm's weights | gated: first quartile under 4.3; later rows under the harm clause |
| W2 | base law with a steeper early hazard (Weibull shape change) and heavier administrative censoring | a different sparsity profile over time | gated, as W1 |
| W3 | base law at 4,000 units (plan.md rev 4's V6) | does the gain vanish as it should, and does the t do no harm where $\nu$ is large | gated |
| W4 | W1's law at 500 units | the size floor | gated |
| W5 | a held-out heavy-weight law (treatment probability nearer the bound than V2's) | measures the out-of-scope shortfall again (1.2) | reported |

Each fit is the default cross-fitted fit at n = 1,000 unless stated. Reported variants on the same
fits: the shipped interval (normal reference), the influence-curve SE with t, and the skew-widened
t (the acceleration term on top of the chosen interval).

### 4.2 Ship rule

- **Benefit:** at one first-quartile row at least, the paired 99% bootstrap interval of
  $|\mathrm{cov}_{\text{shipped}} - 0.95| - |\mathrm{cov}_{t} - 0.95|$ lies above 0.
- **Harm:** at no row of W1 to W4 does the t interval's coverage interval lie wholly above 0.98
  while the shipped interval's does not. (The SE is unchanged, so no SE-ratio harm clause.)
- **Controls:** the t at $\nu$ halved must fire the harm clause somewhere or be shown unable to
  (a power statement in the pilot); the normal reference must fail the benefit clause against
  itself (an identity control of the instrument); the SE times 0.85 under the t must fail the
  calibration rule at every gated median row.

### 4.3 The share floor

The share floor falls from 0.40 only if every first-quartile row of W1 to W4 passes the
calibration rule with the coverage clause read on the t interval and the SE-ratio clause read on
$s$, the same clauses as `continuous-survival-variance` with no margin changed. On the committed
fits that rule's SE-ratio clause already fails at treated cause 2 in three cells (switched SE
ratio 0.933 to 0.947, whose 99% lower bounds fall below 0.93), so the plan predicts **the share
floor stays at 0.40** and the gain ships as a better experimental interval. Lowering the SE-ratio
clause, or reading support from coverage alone, would be a change of rule after seeing data, so
it is not proposed (8.1).

### 4.4 Sizing and cost

A pilot of 1,000 fits per cell sizes the run under the variance study's rule (the larger of the
family-wise pass count of the calibration rule at 0.95 and the ship rule's power, smallest multiple
of 400). The variance study ran 6,000 fits per cell at about 90 CPU-h for five cells at 1,000
units; W3's 4,000 units cost about 4 to 5 times a 1,000-unit fit. Estimate before the pilot: 150 to
250 CPU-h. Where it runs follows `guide/studies.md` once the pilot measures it.

## 5. Records that read the default interval

The t changes the default interval of every continuous-survival estimate, by at most 3.8% where it
reads supported. A registered row's verdict reads coverage on the interval the record stored, so
each record below is recomputed or regenerated in the PR that ships the t:

| record | stores $r$ per fit? | action | cost |
| --- | --- | --- | --- |
| `continuous-survival-variance` | yes (`variance-rows.csv.gz`) | recompute readings, ship rule and floors with the t; the floors may move (`MEASURED_REL_SD`, `SHARE_FLOOR_DEFAULT`) | minutes |
| `continuous-time-survival` | no | regenerate (same law, cells, seeds) | about 100 CPU-h, local queue (plan.md 5.2) |
| `continuous-survival-causes` | no | regenerate | to measure; cloud or local |
| `continuous-survival-functionals` | no | regenerate | about 16 CPU-h, cloud |
| `continuous-survival-bootstrap`, `-cross-fitted` | no | gated rows are bootstrap intervals and stay; the Wald readings are reported and take a stated note "under the normal reference", no rerun | none |
| `continuous-survival-concrete` | check | the comparator phase compares point estimates and SEs; if any row reads the interval, regenerate the Python side only | to check |
| `refuter-calibration-continuous-survival` | check | the refuters read tests built on the interval; recompute if the record holds $r$, else regenerate | to check |

Recomputation in place of regeneration would need $r$ per fit. A cheaper route that adds $r$ (or
`effective_df`) to the stored columns does not help the committed records. Each regeneration is a
result-determining change, so it follows the study rules (design review of the unchanged
declarations is limited to confirming the new interval is the only change).

## 6. Tests (fast tier)

- Exact law: on an exact continuous-survival law, the reported interval equals the range-logit
  interval at $t_{\nu}$ with $\nu = \max(2m/(\hat\kappa-1), 5)$ computed by hand from the stored
  curve, for a risk, a difference, a ratio and a restricted mean, to $10^{-12}$.
- Nonzero witness: a fit whose curve has $\nu < 30$ at one target and $\nu > 10^4$ at another;
  the first interval is wider than the normal one by the hand ratio, the second equal to 6
  decimals. A mutation control: passing `df=None` on the range-logit path fails it.
- The floor of 5: a hand curve with $\nu < 5$ reads $t_5$.
- Other estimators unchanged: a golden test on a `TMLE` binary mean, a clustered mean and a
  `skew_t` estimate shows bit-identical `ci` before and after.
- p-value inverts the interval; `effective_df` in `to_frame()`; `summary()` df column.
- Shared tests expected to move: any golden of a continuous-survival `ci` or p-value; the study
  design tests of each regenerated record. Each edit is listed in the PR body with its reason
  (shared-test rule).

## 7. Docs and the roadmap

- `docs/technical-reference/continuous-time-survival.md`: "Inference" states the t reference,
  its df, what it repairs (the studentization at sparse rows, 2.1) and what it does not (heavy
  weights); "Why the early-time interval under-covered" gains the reading; the band's non-nesting
  (3.3).
- `docs/technical-reference/inference.md`, "Small-sample scale": the continuous-survival case of
  a range-logit interval with a t reference.
- New method-evidence page for the study; `index.md` and `evidence.md` rows.
- `docs/user-guide/survival.md`: one sentence that early-time intervals use a t with fewer
  degrees of freedom where few events carry the estimate, and widen there.
- Roadmap: X6 (a2)'s row is replaced by the result. If the share floor stays at 0.40 (predicted),
  the row's remaining text is the first-quartile SE shortfall at the sparsest cell and the
  heavy-weight shortfall; X6 then holds only that row and becomes its own roadmap item when the
  part closes, as plan.md section 6 says.

## 8. Open questions

| # | question | recommendation | whose call |
| --- | --- | --- | --- |
| 8.1 | Should support at the first quartile read the coverage clause alone for a t interval? | No. The calibration rule was declared with both clauses; changing it after seeing these fits is a change of rule after data. The SE shortfall at treated cause 2 (about 5%) is real and propagates to every derived estimate's SE | planner; plan review |
| 8.2 | Should the band take $\max(\hat c, q_{\nu,j})$ per row so it contains the pointwise interval? | Not in this part: it changes the band's level, which `continuous-survival-functionals` gates; state the non-nesting | planner; plan review |
| 8.3 | Apply the t everywhere, or only where the switch fires ($r > 0.125$)? | Everywhere. A threshold would put a jump in the interval at $r = 0.125$ and saves no regeneration: supported rows reach $r = 0.246$ either way | planner |
| 8.4 | Regenerate `continuous-time-survival` (about 100 CPU-h, local) in this part? | Yes. Without it the registered record describes an interval the library no longer reports | Eric, through the study queue |
