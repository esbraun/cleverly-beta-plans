from pathlib import Path

p = Path("docs/technical-reference/inference.md")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:100]
    s = s.replace(old, new)


start = s.index('| `"unequal_cluster_plugin"` |')
end = s.index("\n", s.index('| `"few_cluster_plugin"` |')) + 1
s = (
    s[:start]
    + '| `"few_cluster_plugin"` | a `TMLE`, `DRTMLE`, or `LTMLE` fit with `id=` and fewer than 4 '
    "clusters with positive weight mass in the fit or one reported baseline stratum. `LTMLE` takes "
    "`id=` in sample only. [Clusters](#clusters) gives the reason | raise `CapabilityError` with the "
    "reason of the status | `normal-reference se` | "
    "[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) |\n"
    + s[end:]
)

start = s.index("Two clustered settings of `TMLE` and `DRTMLE` report no interval.")
end = s.index("## Transformed parameters")
s = (
    s[:start]
    + r"""The estimand is the row-weighted mean $\mu_I$ of Wang, Park, Small and Li (2024), Section 2,
with every row of a cluster in the analysed population. A row-level treatment keeps row-level
exchangeability given `W`. The cluster size enters only when it confounds, and then it must be a
covariate. To estimate the cluster-average mean $\mu_C$, pass `weights` equal to one over the
cluster size.

### Unequal cluster sizes

Every target builder writes the curve as $D_i=\phi_i-\hat\psi$. The cluster total is then
$S_j=A_j-N_j\hat\psi$, with $A_j=\sum_{i\in j}\phi_i$ and $N_j$ the row count of cluster $j$. The
point estimate is $\sum_j A_j/\sum_j N_j$, a ratio of two cluster means. The variance above is
the delta-method variance of that ratio at $\mu_I$, so it holds at unequal sizes. A weighted fit
replaces $N_j$ by the weight mass of the cluster. At equal sizes the term $-N_j\hat\psi$ shifts
every total by one constant, and the centered variance removes it. A study at equal sizes cannot
see that term, so `tests/unit/test_cluster_ratio_variance.py` checks it at sizes 1 to 6.

| path | variance at unequal sizes |
| --- | --- |
| in sample, and the stacked cross-fitted report | the cluster-sum variance above |
| `cv_evaluation=True` | the centered cluster variance inside each validation fold ([CV-TMLE](cv-tmle.md#the-algorithm-as-implemented)). Each validation fold needs 2 clusters |
| `targeting_scheme="fold"`, `DRTMLE` cross-fitted, and `repeats` above 1 | the variance of the shipped construction. Each sums the curve within clusters |
| baseline strata | the stratum curve, embedded at $n/n_s$ and summed over the full cluster vector |

The pinned comparators aggregate a clustered curve in two ways. Only the cluster sum agrees with
this package at unequal sizes.

| implementation | cluster aggregation | agrees at unequal sizes | reference distribution |
| --- | --- | --- | --- |
| R `ltmle` 1.3-0 | the cluster sum times $J/n$ (`HouseholdIC`, `R/ltmle.R` lines 1025 to 1032) | yes. The variance is the same | Student $t$ with $J-1$ degrees of freedom below 100 clusters |
| R `tmle` 2.1.1 | the cluster mean (`R/tmle.R` lines 1566 to 1568) | no | normal |
| R `tmle3` at `ed72f8a` | the cluster mean (`R/utils.R` lines 44 to 48) | no | normal |
| R `lmtp` 1.5.4 with `ife` 0.2.3 | the cluster mean | no | normal |
| R `drtmle` 1.1.2 | no cluster argument | not applicable | not applicable |

### Few clusters

A clustered fit that reads $J$ clusters with positive weight mass, with $4 \le J < 40$, reports
its intervals and p-values on a Student $t$ reference with $J-2$ degrees of freedom. Nugent et
al. (2024), Section 2.2, last paragraph, give the rule. At 40 clusters or more the normal
reference stays. `ParameterEstimate.reference_df` holds the degrees of freedom, or `None` for the
normal reference.

| estimate | `reference_df` |
| --- | --- |
| a marginal estimate of the fit | $J-2$, with $J$ the positive-mass cluster count of the fit |
| a baseline-stratum estimate | $J_s-2$, with $J_s$ the positive-mass cluster count of the stratum |
| a derived estimate: `contrast()`, `ratio()`, and the median over `repeats` | the smallest `reference_df` of its inputs. `None` counts as infinite |
| an in-fit `rr` or `or` | the value of the arm means it reads |
| every estimate of a `"few_cluster_plugin"` fit | `None`. The diagnostic keeps the normal reference |

The stamp in `TMLE._retarget_detailed` computes the value from the rows each estimate reads, and
only when the fit supplies inference. `ci`, `pvalue`, `wald_test()`, `plugin_interval`, the
missingness tilt and the omitted-variable limits read it through `wald_ci` and
`reference_quantile` in `cleverly.inference.delta`. The summary prints a `df` column and a note.

| request on a fit with a $t$ reference | result |
| --- | --- |
| the default simultaneous band | skipped. The summary states the reason. No source gives a $t$-calibrated band |
| `simultaneous_bands()` | `CapabilityError` |
| the cluster bootstrap | printed as a percentile range with a diagnostic note. No result validates the cluster bootstrap below 40 clusters |

$J-2$ is the rule that Nugent et al. (2024) and Benitez et al. (2023), Sections 3.1.2 and 3.2.1,
state for cluster-randomized trials. An arm mean of this package is a one-sample mean of $J$
cluster totals, whose classical reference has $J-1$ degrees of freedom. R `ltmle` uses $J-1$. So
$J-2$ is conservative by one degree of freedom here. Wang et al. (2024), Remark 3, caution
against complex nuisance learners at about 20 clusters. The registered few-cluster evidence uses
parametric nuisance learners only.

Below 4 clusters with positive weight mass, in the fit or in one reported baseline stratum, the fit
takes `"few_cluster_plugin"`. That floor gives 2 degrees of freedom, and
[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) records it. The status is
determined from prepared cluster labels, strata, and weights, without reading a fitted quantity.
A fit has one status, so one stratum below the floor withholds the interval of every estimate.
The rule applies to the in-sample `LTMLE` fit too, whose data hold no baseline strata.

The floor counts contributing clusters, and it reads no row count. So a fit of 3 rows with `id=`
and one row in each cluster takes `"few_cluster_plugin"`, and the same rows without `id=` keep
their interval. A fit of 30 rows in 30 clusters reports $t_{28}$ intervals. This reference is a
known conservative reference.

The threshold is a reporting policy, not a coverage guarantee at 40 clusters. It counts clusters
with positive weight mass but does not measure weight concentration. A fit with 40 such clusters
can still put almost all weight on one. Inspect the weight report and overlap before using an
interval.

| function in `cleverly.inference.cluster` | what it reads |
| --- | --- |
| `fewest_clusters` | the distinct cluster count with positive weight mass. On a fit with baseline strata, it also counts those clusters within each stratum and returns the smallest count |
| `cluster_reference_df` | the positive-mass cluster count of the rows one estimate reads, as $J-2$, or `None` at 40 or more |
| `cluster_sizes`, `cluster_weight_mass`, `unequal_cluster_sizes` | the row count and the weight mass of each cluster, for the summary facts only |

The facts block of `TMLEResult.summary()` prints the cluster count. It adds unequal row or
weight-mass ranges, including within-stratum ranges. It names clusters with positive weight mass
when some have zero mass, and the fewest contributing clusters in one stratum.
`LongitudinalResult.summary()` prints the cluster count too. It adds the count of clusters with
positive weight mass when some clusters have zero mass.

`FEW_CLUSTER_THRESHOLD` and `MINIMUM_INTERVAL_CLUSTERS` in `cleverly._inference_status` hold
the counts 40 and 4. `tests/unit/test_cluster_status.py`,
`tests/unit/test_longitudinal_cluster_status.py` and `tests/unit/test_few_cluster_reference.py`
hold a witness, a control, and a mutation for each rule.
[References](../references.md#grouped-folds-and-clustered-cross-fitting) gives the sources.

"""
    + s[end:]
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
