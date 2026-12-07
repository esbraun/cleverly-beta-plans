# X182-F8 study plan: in-sample clustered TMLE on the normal reference at 40 or more clusters

Rev 1 (declaration draft; awaits the design review of guide/studies.md step 2). Finding:
[X182-F8](../../../../external-review/library-audit-2026-12-06/findings/X182-F8.md) and its
triage. Declaration: cleverly-tmle branch `claude/x182-f8-study` at `7ea4b395` (off main
`90ae450c`). Runner brief: [brief.md](brief.md).

## The gap

An in-sample clustered point TMLE (binary outcome, `id=`) reads `supported` at 39 clusters (row
`T11.in_sample`, `dependence="t"`, t(J - 2)) and `experimental` at 40 (`dependence="clustered"`,
normal reference), because only `T09` and `T10` (stacked, fold-evaluated) cover that dependence.
Checked on the branch: a GLM fit of `ate, ey1, ey0` at J = 39 reads "Row T11.in_sample covers
this configuration"; at J = 40 "No registered study covers this configuration. Nearest row:
T01.binary (canonical-tmle), differing on dependence"; its key is `family={P1}` (or `{P1, P2}`
with `rr, or`), `splitting=("in_sample",)`, `dependence="clustered"`, no qualifiers.

## Study (new, separate)

Slug `clustered-in-sample-tmle`; modules `tests/studies/clustered_in_sample_tmle.py` (record, laws,
fit, primary) and `tests/studies/clustered_in_sample_properties.py` (cells, rows, rule, red-cell
readings); artifacts `tests/canonical/clustered_in_sample_tmle/` (declared-run `regenerate.py`
with a `--property-smoke` form); design test `tests/unit/test_clustered_in_sample_design.py`
(tier `ONCE`). `clustered-few-cluster-tmle` and its artifacts are not touched. Not in
`registered()` yet: registration follows the run. Seeds 20261821 / 20261822 (the design test
checks them against every registered record); policy `reporting`; no comparator (no pinned
implementation reports a cluster-robust in-sample TMLE with these nuisances on the normal
reference; the cluster survey in method-benchmarking.md).

**Subject.** In-sample `TMLE(cross_fit=False)` with `id="cluster"`: outcome
`LogisticRegression(C=1e6)` in W1, W2; propensity `GLM(family="binomial")` in W1, W2, correctly
specified (the law's propensity is expit(0.3 W1 + 0.6 W2)); `g_bounds="auto"` (the default;
inactive on these laws); estimands `ate, ey1, ey0` (P1) and `rr, or` (P2) from one fit. This is
`tmle_in_sample_estimated` of `few-cluster-arm-means`, whose committed J = 39 cells are the
nearest readings. The outcome regression cannot be the true mean (hidden cluster latent; on the
unequal law the size too); the propensity is correct, so the fit is consistent and its curve
variance is the variance the row licenses. The known-mechanism configuration is not run (a
declared mechanism adds the `known_mechanism` qualifier and needs its own row; not asked).

**Laws** (both `clustered_unequal_laws.draw_informative`; exact truths from `informative_truth`;
ratios on the log scale):

| law | source | sizes | why |
| --- | --- | --- | --- |
| `equal10_arms` | few-cluster-arm-means (latent -4, arm-by-latent 8, no size terms) | 10 each | equal clusters where every estimand carries the cluster effect |
| `unequal_informative` | the registered informative law (delta 1, gamma -3, latent 0.6) | uniform 2 to 18 | the informative unequal law of T10/T11 |

The ATE law `equal10` of clustered-few-cluster-tmle is not used: its untreated arm carries almost
no cluster dependence, so the `ey0` control's law ratio is 0.89 (and `rr` 0.77) and could not
fail (X54 plan 5.2 F1 made the same move; the design test keeps this as a mutation).

**Grid.** 2 laws x J in {40, 60, 100} x 5 estimands x 3 arms = 90 cells, family
`few_cluster_reference`, one fit per draw (15 rows), stream
`stream_seed(STUDY, "property", f"{law}/J{J}", r)`; smoke stream `"smoke"` (disjoint, tested).
Nominal n = 10 J.

| arm | role | construction |
| --- | --- | --- |
| `normal_reference` | positive | the reported interval: cluster-robust SE, normal quantile (the fit's `reference_df` is asserted `None`) |
| `iid_normal_control` | control | same point and quantile, IID row SE `sqrt(influence_variance(curve))` |
| `t_reference` | diagnostic | same point and SE on t(J - 2): what the sub-40 rule would report, reported only |

Each row also asserts that the curve's cluster-robust variance gives the reported SE (rel 1e-9),
so a broken cluster sum stops the run rather than passing as calibrated.

**Primary.** `unequal_informative` at J = 40, `ey0, ey1, ate`, R = 1,000, nominal n = 400,
shared performance tests (bias, coverage floor, SE screen).

## Gated rule and what each check measures

The registered rule of the clustered interval, `few_cluster_reference_verdicts` (the rule T11
rests on), with no change:

| check | cell | measures | can it fail? |
| --- | --- | --- | --- |
| G1: exact 99% lower end of coverage >= 0.90 | positive | the interval's validity on the normal reference at J | yes: a variance that ignored clustering covers about 0.58 to 0.86 here |
| G2: bias 99% interval inside +-0.25 empirical SD | positive | finite-J bias of the in-sample fit (J = 39 reads -0.03 to 0.06 SD) | yes |
| C1: paired IID/cluster SE ratio, 99% upper end < 0.80 | control | that the law's clustering moves the variance, so the positive's pass is not trivial | yes: law ratios 0.41 to 0.745 (design test recomputes on 10,000 clusters, tol 0.03, and requires < 0.76) |
| C2: paired positive SE-ratio upper end <= 1.20 | control | bounds an inflated cluster SE that would make C1 pass on any law | yes |

Why the validity rule rather than the calibration band as the gate: it is the rule the row being
extended (T11.in_sample) rests on, so the label reads the same evidence standard on both sides of
40, which is what the finding's promise asks. The committed J = 39 normal-reference readings of
this exact fit (6,000 draws each: coverage 0.9307 to 0.9398, SE ratio 0.969 to 0.982) say the
calibration band would read red at J = 40 for some cells by finite-sample shortfall alone, the
reason the package uses t below 40. **Design-review question:** gate the band instead (then
expect J = 40 reds routed as finite-sample and a row that starts at 60), or keep it reported as
declared here.

**Reported calibration reading** (declared, not gated): each positive's 99% SE-ratio interval and
exact coverage interval against the band (0.93 to 1.07; 0.92 to 0.98), read by guide/studies.md
"Red cells": calibrated / finite-sample / conservative / defect suspect.

**Red-cell readings (declared before any run).** Every red is a defect suspect, diagnosed first
(paired arms on fresh seeds; curve and cluster sums first). A G1 red whose SE-ratio interval holds
1, whose coverage upper end reaches 0.95 and whose diagnosis finds no defect reads finite-sample:
published red, and the row covers only counts at or above the largest red count (none if J = 100
is red). A red control is a study defect (the law ratio excludes it): repair under a fresh
declaration. No resize, redraw, drop or relabel after a verdict.

## Sizing (recomputed in the design test)

R = 4,800 per cell: the smallest multiple of 400 at which both hold.

1. **Gated family** (30 positive cells, G1 x G2, independence, which understates a positively
   dependent joint pass): plug-in at each (law, estimand)'s committed J = 39 coverage and bias at
   every count (more clusters only help); the log ratios take their law's worst. Family pass:
   0.209 at R = 1,200, 0.903 at 2,000, 0.978 at 2,400, 1.000 at 4,800. Per cell at the worst
   reading (coverage 0.9307): 0.78 at 1,000, 0.990 at 2,000, 1.000 at 4,800.
2. **Calibration reading at target** (so the reported reading is informative): SE ratio at the
   calibrated value 1 - 1/(4(J - 1)), coverage 0.95, kurtosis 3.5 (the law's cluster totals have
   excess kurtosis -1.6 to 0.8 per cluster, so about 0 at J = 40; 3.5 leaves room for the log
   ratios), SE-ratio SD r sqrt((kappa - 1)/(4R)), exact 99% coverage interval. Family pass over
   30 cells: 0.884 at 4,000, 0.947 at 4,400, **0.976 at 4,800**; per cell at J = 40: 0.9988.
   At the weakest committed J = 39 cell (SE ratio 0.969, coverage 0.931) one cell reads
   calibrated with probability about 0.47 (0.83 x 0.57): a finite-sample reading there is the
   expected outcome, not a defect signal.
3. **Controls:** C1 at the largest law ratio (0.745, unequal `ey0`): P(pass) > 0.99999 at 4,800.
   C2: positives' SE ratios are near 1, far below 1.20. The coverage gap the control buys is
   about 0.09 to 0.37.

Pass probability of the gated study (every gated cell green) at R = 4,800: about 1.00 at the
committed readings. Any gated red is therefore a signal, not chance.

## Cost (smoke, this branch)

`--property-smoke 2` and `3` ran end to end (rows, summary, one injected failure and its
accounting, primary smoke) in about 6 s. Timed after warm-up, one replicate (draw, fit of five
estimands, 15 rows) costs 0.017 to 0.020 s at every (law, J) on one thread. Work: 28,800 property
fits (about 9 CPU-min) + 1,000 primary fits (under 1 min) + summary of 432,000 rows (about 90 s,
measured on synthetic rows at full R) + driver overhead (per-key checkpoints). Estimate: under
30 min wall on 4 cores, under 1 CPU-hour.

## The support row (in this plan only; registered after the run)

Per method-benchmarking.md "Adding a method row" a row is earned by registering the study, so no
row is added in code on the declaration branch. The registration change adds, in
`src/cleverly/_support_rows.py` beside the `T11` rows:

```python
rows.append(
    point_row(
        "T-clustered-in-sample",
        ["clustered-in-sample-tmle"],
        families=("P1", "P2"),
        splitting=("in_sample",),
        dependence="clustered",
        cells=["few_cluster_reference"],
        limits=[
            "Measured at 40, 60 and 100 clusters on equal clusters of 10 and on informative "
            "unequal sizes (2 to 18), binary outcome, unweighted, GLM nuisances with a "
            "correctly specified propensity.",
        ],
    )
)
```

with kinds `_WALD` (point, wald, and derived for P1 + P2), counts restricted by the red-cell
reading above if a count reads red. The same change registers the record in `registered()`, adds
the page `docs/technical-reference/method-evidence/clustered-in-sample-tmle.md` (family "clustered
data"), the descriptions of the new cells, the grid row and the matrix link, and a witness test
that the J = 40 GLM fit of `ate, ey1, ey0, rr, or` reads `supported` by this row and J = 39 still
by T11.in_sample (with a mutation: the row removed, J = 40 reads experimental). Out of scope and
noted: P2 at J < 40 stays experimental (T11 is P1 only), so `rr`/`or` reads `supported` from 40
up and `experimental` below; an in-sample clustered fit with non-constant weights (the finding's
last sentence) stays uncovered (weighting="fixed" needs its own cells); continuous outcomes,
estimated cross-fitted variants and the known-mechanism configuration are not covered.

## Open questions for the design review

1. Gate the calibration band, or keep it reported (above)?
2. Is `equal10_arms` acceptable as the equal-size law (the task named "equal-size clusters"),
   given `equal10` leaves the `ey0` control unpowered?
3. The row id (`T-clustered-in-sample` vs a `T11.*` sub-id) and whether to also cover
   `dependence="clustered"` for the known-mechanism configuration later.
