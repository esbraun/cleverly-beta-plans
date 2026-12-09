# X182-F8 study plan: in-sample clustered TMLE on the normal reference at 40 or more clusters

Rev 3 (remediated declaration; awaits the third design review of guide/studies.md step 2).
Finding: [X182-F8](../../../../external-review/library-audit-2026-12-06/findings/X182-F8.md) and
its triage. Declaration: cleverly-tmle branch `claude/x182-f8-study` at `882bc541` (Rev 1 was
`7ea4b395`, Rev 2 `5f74bb8b`; off main `90ae450c`). Runner brief: [brief.md](brief.md).
Reviews: [review-1.md](review-1.md), [review-2.md](review-2.md), [review-3.md](review-3.md) (clean; four minor brief fixes applied).

## Rev 3 changes

Each answers one line of [review-2.md](review-2.md).

- **R2-1:** The pilot now covers every law at J = 40, 60 and 100 with 6,000 draws per cell
  (54,000 keys, about 6 min on 4 workers). Every gated positive is sized at its own pilot
  reading, J = 60 included. The committed J = 39 readings now size only the primary. R is the
  smallest multiple of 400 at which the gated rule times the J = 100 band, both at the pilot
  readings, passes with **predictive** probability of at least 0.95. Predictive means each
  reading's pilot sampling error (coverage, bias, SE ratio at the cell's kurtosis) is integrated
  out by Gauss-Hermite quadrature, per guide/studies.md "Calibration budgets". This gives
  **R = 8,000**. `PLANNING_TABLE` holds the figures.
- **R2-2:** `unequal_crt` stays gated at J = 40. Its predictive probability of any red is
  0.00012 at R = 8,000. A red confined to `unequal_crt`, with no defect found and a low
  `t_reference` arm, now has a declared reading (below, and in the properties docstring). A new
  `LIMITS` line covers the cluster-randomized design.
- **R2-3:** brief.md pushes one checkpoint archive per push, split over 90 MB, and restores it
  with `cat` and `tar xzf`.
- **R2-4:** The brief's first-checkpoint arithmetic is redone for 74,000 keys. The brief stays
  NOT READY.

## Rev 2 changes

Each answers one line of [review-1.md](review-1.md).

- **M1, M2:** G1/G2 (T11's rule) gate every count; the calibration band is also gated at
  J = 100 (two declared `PROPERTY_RULES` clauses and `band_verdicts`). At 40 and 60 the band is
  reported only, with no route. The design test sizes R from the joint pass of both (R = 6,000; Rev 3 makes it 8,000).
  The T12 limits quote the measured J = 40/60 readings.
- **M3:** Each row checks the reported SE against an independent hand computation,
  `sqrt(J var(bincount sums, ddof=1) / n^2)` (rel 1e-9). The design test checks that the hand
  SE equals the package convention. Two mutations must raise: a fit on shuffled cluster labels,
  and `cleverly.inference.cluster.cluster_sums` patched to return the row curve. A further
  test asserts that G1 rejects the IID arm on unequal `ey0` at J = 40.
- **M4:** New law `unequal_crt`, cluster-randomized, at 40, 60 and 100, with its own cells.
  The study module now carries `LIMITS` for what stays unmeasured.
- **M5:** Every red is a defect suspect. A red at any count means no row. The finite-sample
  route and the "largest red count" wording are gone.
- **M6:** A committed pilot (`pilot` stream, 1,500 draws per law at J = 40 and 100; Rev 3 extends it) sizes P2
  and the new law.
- **M7:** The design test computes the primary pass probability: 0.912 at R = 1,000 and
  0.9998 at 2,000, so the primary is now R = 2,000.
- **B1-B6:** brief.md is rewritten. **T12:** the row id.

## The gap

An in-sample clustered point TMLE (binary outcome, `id=`) has two labels across the threshold:

- At 39 clusters it reads `supported`: row `T11.in_sample`, `dependence="t"`, t(J - 2).
- At 40 it reads `experimental`: `dependence="clustered"`, normal reference. Only `T09` and
  `T10` (stacked, fold-evaluated) cover that dependence.

Its key is `family={P1}` (or `{P1, P2}` with `rr, or`), `splitting=("in_sample",)`,
`dependence="clustered"`, with no qualifiers.

## Study (new, separate)

- **Slug:** `clustered-in-sample-tmle`.
- **Modules:** `tests/studies/clustered_in_sample_tmle.py` (record, laws, fit, primary, limits)
  and `tests/studies/clustered_in_sample_properties.py` (cells, rows, rule, band, red-cell
  readings, pilot).
- **Artifacts:** `tests/canonical/clustered_in_sample_tmle/`. It holds the declared-run
  `regenerate.py` (also `--property-smoke`, `--pilot` and `--rate-smoke` forms) and the
  committed `pilot-summary.csv`.
- **Design test:** `tests/unit/test_clustered_in_sample_design.py`, tier `ONCE`.
- **Untouched:** `clustered-few-cluster-tmle` and its artifacts.
- **Registration:** not in `registered()` yet; registration follows the run.
- **Seeds:** 20261821 and 20261822, checked against every registered record.
- **Policy:** `reporting`.
- **Comparator:** none. The cluster survey in method-benchmarking.md found no pinned
  implementation that reports a cluster-robust in-sample TMLE with these nuisances on the normal
  reference.

**Subject.** In-sample `TMLE(cross_fit=False)` with `id="cluster"`:

- outcome `LogisticRegression(C=1e6)` in W1, W2;
- propensity `GLM(family="binomial")` in W1, W2. It is correct on the individually treated laws,
  where the propensity is expit(0.3 W1 + 0.6 W2), and it holds the constant 1/2 of `unequal_crt`
  (zero slopes);
- `g_bounds="auto"`;
- `ate, ey1, ey0` (P1) and `rr, or` (P2) from one fit.

This is `tmle_in_sample_estimated` of `few-cluster-arm-means`.

**Laws** (exact truths from `informative_truth`; ratios on the log scale):

| law | treatment | sizes | why |
| --- | --- | --- | --- |
| `equal10_arms` | per row | 10 each | equal clusters where every estimand carries the cluster effect (`equal10` leaves `ey0`'s control at ratio 0.89; kept as a mutation) |
| `unequal_informative` | per row | uniform 2 to 18 | the informative unequal law of T10/T11 |
| `unequal_crt` | whole cluster, p = 1/2, independent of everything | uniform 2 to 18 | cluster-randomized design; same truths as `unequal_informative` (design test) |

**Grid.** 3 laws x J in {40, 60, 100} x 5 estimands x 3 arms = 135 cells (45 positive), family
`few_cluster_reference`. Each draw is one fit, which writes 15 rows. Streams:

- `property` (declared);
- `pilot`;
- `smoke`.

They are pairwise disjoint (tested).

| arm | role | construction |
| --- | --- | --- |
| `normal_reference` | positive | the reported interval (`reference_df` asserted `None`); SE checked against the hand cluster-robust SE |
| `iid_normal_control` | control | same point and quantile, IID row SE |
| `t_reference` | diagnostic | same point and SE on t(J - 2), reported only |

**Primary.** `unequal_informative` at J = 40, `ey0, ey1, ate`, R = 2,000, nominal n = 400,
with the shared performance tests.

## Gated rule

| check | where | measures | can it fail? |
| --- | --- | --- | --- |
| G1: exact 99% lower end of coverage >= 0.90 | every positive | validity on the normal reference | yes: the IID arm covers 0.58 to 0.85 in the pilot, and the design test shows G1 rejects the weakest (unequal `ey0`, 0.851) |
| G2: bias inside +-0.25 empirical SD | every positive | finite-J bias | yes |
| C1: paired IID/cluster SE ratio, 99% upper end < 0.80 | every control | that clustering moves the variance | yes: law ratios are 0.41 to 0.745, recomputed on 10,000 clusters with tolerance 0.03 and ceiling 0.76 |
| C2: paired positive SE-ratio upper end <= 1.20 | every control | bounds an inflated cluster SE | yes |
| B1: 99% SE-ratio interval inside 0.93 to 1.07 | positives at J = 100 | calibration of the SE | yes |
| B2: exact 99% coverage interval inside 0.92 to 0.98 | positives at J = 100 | calibration of the coverage | yes |

**Reported only at 40 and 60:** B1 and B2. A miss there takes no route and moves no row. The
T12 limits quote the measured readings.

**Red-cell readings (declared).**

- Every red is a defect suspect. It is diagnosed first: paired arms on fresh seeds, and the curve
  and the cluster sums before anything else.
- A red G1, G2 or control at any count, or a red band at 100, means no support row comes from
  this run. X182-F8 stays open.
- A band red at 100 is then routed by guide/studies.md "Red cells".
- **Cluster-randomized reading.** Suppose these three things hold together:
  - every red cell is an `unequal_crt` cell;
  - the diagnosis finds no defect;
  - the same cell's `t_reference` arm also reads low (coverage below 0.95).

  Then the shortfall is read as the normal reference's at the number of clusters per arm
  (about J / 2), not as a defect of the fit. X182-F8 stays open, no row is registered, and a
  roadmap item covers the reference interval for cluster-randomized arm means (clusters per arm).
- No resize, redraw, drop or relabel after a verdict is seen.

## Pilot (committed `pilot-summary.csv`)

6,000 draws per law and count on the `pilot` stream, disjoint from the declared stream; about
6 min on 4 workers. Normal-reference positives:

| law, J | coverage | SE ratio | max abs bias (SD) |
| --- | --- | --- | --- |
| equal10_arms, 40 | 0.942-0.954 | 1.008-1.012 | 0.030 |
| equal10_arms, 60 | 0.940-0.949 | 0.980-0.982 | 0.010 |
| equal10_arms, 100 | 0.949-0.954 | 1.004-1.011 | 0.012 |
| unequal_informative, 40 | 0.934-0.942 | 0.975-0.977 | 0.063 |
| unequal_informative, 60 | 0.937-0.945 | 0.978-0.987 | 0.065 |
| unequal_informative, 100 | 0.943-0.951 | 0.992-1.008 | 0.032 |
| unequal_crt, 40 | 0.926-0.942 | 0.963-0.968 | 0.119 |
| unequal_crt, 60 | 0.928-0.941 | 0.972-0.978 | 0.096 |
| unequal_crt, 100 | 0.940-0.947 | 0.980-0.989 | 0.056 |

- On `unequal_crt` the weakest cell is `ey0`: coverage 0.926 at 40, 0.928 at 60 and 0.940 at
  100. Its `t_reference` arm covers 0.934, 0.933 and 0.944. The t(J - 2) reference recovers
  under one point, so the shortfall at 40 is not the normal quantile alone.
- The IID arm covers 0.566 to 0.859; unequal `ey0` at 40 covers 0.846, and G1 rejects it
  (tested).
- The maximum kurtosis is 3.34, below the sizing value 3.5 (tested).
- The 1,500-draw readings of Rev 2 are superseded. Draws 0 to 1,499 are the same seeds.

## Sizing (recomputed in the design test)

R = 8,000 per cell. All probabilities treat the cells as independent.

- **Gated family.** 45 positives, G1 x G2, each at its own pilot reading.
- **Band family.** 15 positives at J = 100, B1 x B2, each at its own pilot reading. The run's
  SE-ratio interval is taken at kurtosis 3.5.

| R | 4,000 | 6,000 | 7,600 | 8,000 |
| --- | --- | --- | --- | --- |
| gated family, predictive | 0.991 | 0.999 | 1.000 | 1.000 |
| band family, predictive | 0.502 | 0.865 | 0.949 | 0.959 |
| **joint, predictive (the sizing rule)** | 0.497 | 0.864 | 0.949 | **0.959** |
| joint, plug-in at the pilot readings | 0.768 | 0.984 | 0.998 | 0.999 |
| band family at target (information) | 0.958 | 1.000 | 1.000 | 1.000 |

- The band binds. Its weakest cell is `unequal_crt` `ey0` at 100, with a predictive pass of
  0.987 at R = 8,000 (plug-in 0.9994).
- The predictive probability of any red on `unequal_crt` at J = 40 is 0.00012; any gated
  G1/G2 red anywhere, 0.00013.
- C1 at the largest law ratio (0.745) passes with probability > 0.999 at R = 8,000.
- The primary passes with probability 0.912 at 1,000 and 0.9998 at 2,000, at the committed
  J = 39 readings.

## Cost (smokes and pilot, this branch)

- `--property-smoke 3` runs end to end in about 6 s.
- `--rate-smoke 200 --jobs 4` (1,800 keys, with checkpoints) ran in 14.0 s: **7,700 keys/min on
  4 workers**. Each checkpoint file is about 0.7 KB, and 1,800 of them archive to 1.3 MB.
- The pilot (54,000 keys and their summary, no checkpoints) took about 6 min on 4 workers.
- Declared work:
  - 72,000 property keys, about 9.5 min on 4 workers;
  - 2,000 primary keys, under 1 min;
  - the summary of 1,080,000 rows, about 4 min.
- **Estimate: about 20 min wall on 4 workers, under 1.5 CPU-hours.** The checkpoint archive
  should be about 55 MB.

## The support row (registered after the run, never on the declaration branch)

```python
rows.append(
    point_row(
        "T12",
        ["clustered-in-sample-tmle"],
        families=("P1", "P2"),
        splitting=("in_sample",),
        dependence="clustered",
        cells=["few_cluster_reference"],
        limits=[
            "Measured at 40, 60 and 100 clusters on equal clusters of 10, informative unequal "
            "sizes (2 to 18) and the same law cluster-randomized; binary outcome, unweighted, "
            "estimated GLM propensity.",
            # one line per law at 40 and 60 clusters (review 3): the lowest measured
            # coverage and SE ratio, naming the weakest cell, e.g.
            "Cluster-randomized, 40 and 60 clusters: normal-reference coverage from <lowest> "
            "(<estimand>, <J> clusters), SE ratio from <lowest> (<estimand>, <J> clusters); the "
            "calibration band is gated at 100 clusters only.",
            # plus a line for any J = 100 cell that passes the band but reads below 0.94.
            # and the four LIMITS lines of tests/studies/clustered_in_sample_tmle.py:
            # no observed cluster-level covariate beyond the latent; sizes at most 18 with
            # mild imbalance (a dominant cluster or heavy-tailed sizes unmeasured); binary,
            # unweighted, estimated GLM propensity only; cluster-randomized only at
            # p = 1/2 with sizes 2 to 18 (stratified or matched CRTs not measured).
        ],
    )
)
```

The kinds are `_WALD`. The same change makes these additions:

- the record in `registered()`;
- the page `docs/technical-reference/method-evidence/clustered-in-sample-tmle.md`;
- the cell descriptions, the grid row and the matrix link;
- a witness test: a J = 40 fit of `ate, ey1, ey0, rr, or` reads `supported` by T12, and J = 39
  still reads `supported` by T11.in_sample, with a mutation in which the row is removed and
  J = 40 reads experimental.

Out of scope:

- P2 below 40 clusters stays experimental (T11 is P1 only);
- weighted in-sample clustered fits;
- continuous outcomes;
- cross-fitted variants;
- the known-mechanism configuration.

## Review 3 answers

1. Quote `unequal_crt` `ey0`, not as one line per cell under 0.94 (about 13 pilot cells read
   below it). The limits carry one line per law at 40 and 60 clusters with the lowest coverage
   and SE ratio and the weakest cell, plus any 100-cluster cell under 0.94 (see Registration).
