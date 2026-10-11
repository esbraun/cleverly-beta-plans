from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for o, n in pairs:
        assert s.count(o) == 1, (path, o[:80])
        s = s.replace(o, n)
    p.write_text(s, encoding="utf-8", newline="\n")


edit("docs/technical-reference/inference.md", [
    ("reported baseline stratum. `LTMLE` applies the rule in sample and under cross-fitting. [Clusters](#clusters) gives the reason |",
     "reported baseline stratum, or a cross-fitted `LTMLE` fit with fewer than 20. [Clusters](#clusters) gives the reason |"),
    ("""measures, and [F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns 4 to 9
clusters. The status is""",
     """measures, and [F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns 4 to 9
clusters. A cross-fitted `LTMLE` fit takes the status below 20 clusters, because its registered
study measures 20 and 30 clusters only. F28 owns 4 to 19 clusters for that fit. The status is"""),
])
edit("docs/technical-reference/scope-and-refusals.md", [
    ("10 is the smallest count that the registered few-cluster study measures. The point estimate remains",
     "10 is the smallest count that the registered few-cluster study measures. A cross-fitted `LTMLE` fit needs 20, the smallest count its registered study measures. The point estimate remains"),
])
edit("docs/user-guide/data-design.md", [
    ("""  degrees of freedom. Below 10 such clusters it reports no interval. For TMLE and DR-TMLE, both""",
     """  degrees of freedom. Below 10 such clusters it reports no interval, and a cross-fitted
  longitudinal TMLE fit reports no interval below 20. For TMLE and DR-TMLE, both"""),
])
edit("docs/technical-reference/longitudinal-tmle.md", [
    ("| status, reference and bands | the rules of [clusters](inference.md#clusters). From 10 to 39 positive-mass clusters the reference is Student $t$ with $J - 2$ degrees of freedom. Below 10 the fit takes `\"few_cluster_plugin\"`. Simultaneous bands need 40 or more |",
     "| status, reference and bands | the rules of [clusters](inference.md#clusters), with a higher floor under cross-fitting. Below 40 positive-mass clusters the reference is Student $t$ with $J - 2$ degrees of freedom. A cross-fitted fit takes `\"few_cluster_plugin\"` below 20 clusters, the smallest count its registered study measures. An in-sample fit takes it below 10. Simultaneous bands need 40 or more |"),
    ("| 4 to 19 clusters | below 10 the fit takes `\"few_cluster_plugin\"`. From 10 to 19 it reports $t$ intervals that no cross-fitted study measures: a probe of 2,000 draws at 10 clusters found 3 and 8 draws that admit no fit, and the harness refuses a cell that loses a replication. [F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns it |",
     "| 4 to 19 clusters | a cross-fitted fit takes `\"few_cluster_plugin\"` and reports no interval. No cross-fitted study measures that range: a probe of 2,000 draws at 10 clusters found 3 and 8 draws that admit no fit, and the harness refuses a cell that loses a replication. [F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns it |"),
    ("""Two side effects follow from the cross-fitted default. A fit with fewer than 10 clusters warns that
it reduces `n_folds` to the cluster count.""",
     """Two side effects follow from the cross-fitted default. A fit with fewer than 10 clusters warns that
it reduces `n_folds` to the cluster count, and a fit with fewer than 20 reports no interval."""),
    ("| every target kind | end of study (static, dynamic, categorical), survival, competing risks with `incidence_total()`, weights with a zero-mass cluster, ratios, RMST and RMTL, at 40 and 12 clusters |",
     "| every target kind | end of study (static, dynamic, categorical), survival, competing risks with `incidence_total()`, weights with a zero-mass cluster, ratios, RMST and RMTL, at 40 and 21 clusters |\n| the cross-fitted floor | 20 clusters keep $t_{18}$ and 19 take `\"few_cluster_plugin\"`, while an in-sample fit at 19 keeps $t_{17}$. A cross-fitted fit that reads the in-sample floor fails it |"),
])
edit("docs/roadmap.md", [
    ("""A clustered `TMLE`, `DRTMLE` or in-sample `LTMLE` fit reports a Student $t$ interval with $J-2$
degrees of freedom when it reads 10 to 39 clusters with positive weight mass""",
     """A clustered `TMLE`, `DRTMLE` or in-sample `LTMLE` fit reports a Student $t$ interval with $J-2$
degrees of freedom when it reads 10 to 39 clusters with positive weight mass. A cross-fitted
`LTMLE` fit reports it at 20 to 39 clusters, and below 20 it takes `"few_cluster_plugin"`"""),
    ("""| an interval at 4 to 9 clusters | a registered measurement, which would reopen these fits.""",
     """| a cross-fitted `LTMLE` interval at 4 to 19 clusters | a registered measurement. No cross-fitted study measures 4 to 19 clusters. `few-cluster-cross-fitted-ltmle` measures 20 and 30: its declared failure-only probe of 2,000 draws found 3 and 8 draws at 10 clusters that admit no fit, so the 10-cluster cells were dropped before any run |
| an interval at 4 to 9 clusters | a registered measurement, which would reopen these fits."""),
])
edit("tests/studies/few_cluster_crossfit_ltmle.py", [
    ("""Below 40 clusters with positive weight mass a clustered estimate reports its interval on a
Student t reference with ``J - 2`` degrees of freedom, and below 10 it reports no interval
(``"few_cluster_plugin"``). ``clustered-few-cluster-tmle`` measures that rule for in-sample
``LTMLE``. This study measures it for the cross-fitted ``LTMLE`` with five whole-cluster
folds, whose targeting pools every follower, so the fold count does not enter the degrees of
freedom.""",
     """Below 40 clusters with positive weight mass a clustered estimate reports its interval on a
Student t reference with ``J - 2`` degrees of freedom. ``clustered-few-cluster-tmle`` measures
that rule for in-sample ``LTMLE`` from 10 clusters. This study measures it for the cross-fitted
``LTMLE`` with five whole-cluster folds, whose targeting pools every follower, so the fold count
does not enter the degrees of freedom. The grid starts at 20, so a cross-fitted fit below 20
clusters takes ``"few_cluster_plugin"``
(``cleverly._inference_status.MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS``)."""),
    ("""#: The declared grid. 4 to 9 clusters take ``"few_cluster_plugin"``. A grid cell with any""",
     """#: The declared grid. A cross-fitted fit below 20 clusters takes ``"few_cluster_plugin"``,
#: because no cross-fitted cell measures 4 to 19 clusters. A grid cell with any"""),
])
print("ok")
