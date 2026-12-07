# X182-F8 study plan: in-sample clustered TMLE on the normal reference at 40 or more clusters

Rev 2 (remediated declaration; awaits the second design review of guide/studies.md step 2).
Finding: [X182-F8](../../../../external-review/library-audit-2026-12-06/findings/X182-F8.md) and
its triage. Declaration: cleverly-tmle branch `claude/x182-f8-study` at `5f74bb8b` (Rev 1 was
`7ea4b395`; off main `90ae450c`). Runner brief: [brief.md](brief.md). Review 1:
[review-1.md](review-1.md).

## Rev 2 changes

Each answers one line of [review-1.md](review-1.md).

- **M1, M2:** G1/G2 (T11's rule) gate every count; the calibration band is also gated at
  J = 100 (two declared `PROPERTY_RULES` clauses and `band_verdicts`). At 40 and 60 the band is
  reported only, with no route. The design test sizes R from the joint pass of both (R = 6,000).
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
- **M6:** A committed pilot (`pilot` stream, 1,500 draws per law at J = 40 and 100) sizes P2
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
- No resize, redraw, drop or relabel after a verdict is seen.

## Pilot (committed `pilot-summary.csv`)

1,500 draws per law at J = 40 and 100 on the `pilot` stream; 64 s on 4 workers.

| law, J | normal coverage | SE ratio | max abs bias (SD) |
| --- | --- | --- | --- |
| equal10_arms, 40 | 0.943-0.957 | 1.020-1.029 | 0.016 |
| equal10_arms, 100 | 0.949-0.957 | 1.003-1.017 | 0.026 |
| unequal_informative, 40 | 0.937-0.949 | 0.978-0.993 | 0.064 |
| unequal_informative, 100 | 0.951-0.955 | 1.000-1.017 | 0.034 |
| unequal_crt, 40 | 0.917-0.940 | 0.950-0.961 | 0.109 |
| unequal_crt, 100 | 0.940-0.948 | 0.979-0.991 | 0.056 |

- P2 at J = 40 tracks its law's P1 cells: log rr and log or cover 0.937-0.957.
- The maximum kurtosis is 3.499, below the sizing value 3.5 (tested).
- At J = 40 the cluster-randomized law reads the weakest coverage (0.917, `ey0`) and the smallest
  SE ratio (0.950). The band would not gate it there.

## Sizing (recomputed in the design test)

R = 6,000 per cell is the smallest multiple of 400 at which the joint gated pass is at least 0.95.

- **Gated family.** 45 positives, G1 x G2, treated as independent. Plug-in readings:
  - P1 on the two committed laws at 40 and 60: the committed J = 39 reading;
  - everything else at 40 and 60: the J = 40 pilot;
  - at 100: the J = 100 pilot.
- **Band family.** 15 positives at J = 100, at target: SE ratio 1 - 1/(4(J - 1)), coverage 0.95,
  kurtosis 3.5.

| R | 2,000 | 4,000 | 4,800 | 6,000 |
| --- | --- | --- | --- | --- |
| gated family | 0.243 | 0.781 | 0.882 | 0.961 |
| band family at target | 0.062 | 0.958 | 0.993 | 1.000 |
| joint | 0.015 | 0.748 | 0.876 | **0.961** |

- The band family plugged in at the J = 100 pilot readings passes with probability 0.953 at
  R = 6,000.
- C1 at the largest law ratio (0.745) passes with probability > 0.999 at R = 6,000.
- The primary passes with probability 0.912 at 1,000 and 0.9998 at 2,000.

## Cost (smokes, this branch)

- `--property-smoke 3` runs end to end in about 6 s: rows, summary with the band, one injected
  failure and its accounting, and the primary smoke.
- One draw-and-fit costs 0.016 to 0.019 s on one thread after warm-up.
- `--rate-smoke 200 --jobs 4` (1,800 keys, with checkpoints) ran in 14.0 s: **7,700 keys/min on
  4 workers**, about 1,900 per worker. Each key writes one checkpoint file of about 4 KB.
- Declared work:
  - 54,000 property keys, about 7 min on 4 workers;
  - 2,000 primary keys, under 1 min;
  - the summary of 810,000 rows, about 3 min (scaled from 90 s at 432,000).
- **Estimate: about 15 min wall on 4 workers, under 1 CPU-hour.**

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
            "At 40 and 60 clusters the normal-reference interval covered <measured range> with "
            "SE ratio <measured range>; the calibration band is gated at 100 clusters only.",
            # and the three LIMITS lines of tests/studies/clustered_in_sample_tmle.py:
            # no observed cluster-level covariate beyond the latent; sizes at most 18 with
            # mild imbalance (a dominant cluster or heavy-tailed sizes unmeasured); binary,
            # unweighted, estimated GLM propensity only.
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

## Open questions for review 2

1. Is a P(joint pass) of 0.961 at R = 6,000 enough, or should R rise to the next multiple of
   400 at which the band plug-in (0.953) also clears 0.95 by a margin?
2. `unequal_crt` at J = 40 is the weakest gated cell (pilot coverage 0.917). Its G1 pass
   probability is in the sizing table. Is a gate at 40 for a cluster-randomized design
   acceptable, or should the row's limit read it separately?
