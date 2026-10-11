from pathlib import Path


def edit(path: str, pairs: list[tuple[str, str]]) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:100])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "docs/architecture-invariants.md",
    [
        (
            """One fit has one status. When more than one non-inferential status applies, the fit takes the
first one in `NON_INFERENTIAL` (`src/cleverly/_inference_status.py`).""",
            """The same stamp sets the Student $t$ reference of a clustered fit. A builder records the rows an
estimate reads, and not its degrees of freedom: `_stratum_estimates` returns the stratum code of
each stratum estimate. `stamp_inference` turns that record into `reference_df`, and it does so
only when the fit's status supplies inference. A fit at `"few_cluster_plugin"` therefore keeps
`reference_df=None` on every estimate, and no stratum count below the floor reaches
`cluster_reference_df`. A derived estimate takes the smallest `reference_df` of its inputs at its
own `make_estimate` call. Every interval, p-value and sensitivity limit reads the reference
through `wald_ci`, `wald_statistic`, `reference_quantile` or `one_sided_quantile` in
`cleverly.inference.delta`, and `tests/unit/test_few_cluster_reference.py` scans the package for
a second normal quantile. A future fold-evaluated report with baseline strata must carry each
stratum's row set into `_average_over_folds`, or its stratum estimates read the fit's cluster count.
*Reconsider when* a source gives a reference that is not a function of the cluster count.

One fit has one status. When more than one non-inferential status applies, the fit takes the
first one in `NON_INFERENTIAL` (`src/cleverly/_inference_status.py`).""",
        ),
    ],
)
edit(
    "docs/development/method-benchmarking.md",
    [
        (
            """The missing-outcome survey is separate because the response mechanism changes the observed-data
likelihood and the comparator boundary.""",
            """The cluster survey records how each pinned comparator aggregates a clustered curve. At unequal
cluster sizes the cluster sum is the delta-method variance of the row mean, and the cluster mean
is a different variance ([references](../references.md#grouped-folds-and-clustered-cross-fitting)
gives the source locators).

| candidate | aggregation | verdict |
| --- | --- | --- |
| R `ltmle` 1.3-0 | the cluster sum, $t$ with $J-1$ degrees of freedom below 100 clusters | Used by `clustered-few-cluster-tmle` in sample. Its point and standard error pair with this package. Its interval uses $J-1$ degrees of freedom and this package uses $J-2$, a declared difference |
| R `tmle` 2.1.1 | the cluster mean, normal reference | Not used at unequal sizes. Its variance is a different quantity there |
| R `tmle3` at `ed72f8a` | the cluster mean, normal reference | Not used at unequal sizes, for the same reason |
| R `lmtp` 1.5.4 with R `ife` 0.2.3 | the cluster mean, normal reference | Used by `clustered-tmle` at equal sizes only, where the two aggregations agree |
| R `drtmle` 1.1.2 at `538a3a2` | no cluster argument | Not applicable |

The missing-outcome survey is separate because the response mechanism changes the observed-data
likelihood and the comparator boundary.""",
        ),
    ],
)
print("ok")
