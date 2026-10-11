from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for o, n in pairs:
        assert s.count(o) == 1, (path, o[:80])
        s = s.replace(o, n)
    p.write_text(s, encoding="utf-8", newline="\n")


edit("src/cleverly/_inference_status.py", [
    ('''    "MINIMUM_INTERVAL_CLUSTERS",
''', '''    "MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS",
    "MINIMUM_INTERVAL_CLUSTERS",
'''),
    ('''MINIMUM_INTERVAL_CLUSTERS: Final[int] = 10
''', '''MINIMUM_INTERVAL_CLUSTERS: Final[int] = 10

#: The fewest clusters with positive weight mass for which a cross-fitted clustered ``LTMLE``
#: fit reports an interval. It is the smallest count ``few-cluster-cross-fitted-ltmle``
#: measures: a failure-only probe found draws at 10 clusters that admit no cross-fitted fit, so
#: the declared grid starts at 20. Below it a cross-fitted clustered ``LTMLE`` fit takes
#: ``"few_cluster_plugin"``, and F28 in ``docs/roadmap.md`` owns 4 to 19 clusters for that
#: fit. The in-sample ``LTMLE`` fit keeps :data:`MINIMUM_INTERVAL_CLUSTERS`.
MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS: Final[int] = 20
'''),
    ('''                "registered study measures an interval below that count. The point estimate "''',
     '''                "registered study measures an interval below that count. A cross-fitted "
                "clustered LTMLE fit needs "
                f"{MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS} such clusters, the smallest "
                "count its registered study measures; no cross-fitted study measures 4 to "
                f"{MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS - 1} clusters. The point estimate "'''),
    ('''                f"p-value is available for a fit with fewer than {MINIMUM_INTERVAL_CLUSTERS} "
                "clusters, and F28 in the roadmap is the condition that reopens it"''',
     '''                f"p-value is available for a fit with fewer than {MINIMUM_INTERVAL_CLUSTERS} "
                "clusters, or a cross-fitted LTMLE fit with fewer than "
                f"{MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS}, and F28 in the roadmap is the "
                "condition that reopens it"'''),
])

edit("src/cleverly/inference/cluster.py", [
    ('''    weights: FloatArray | None = None,
) -> InferenceStatus:
    r"""The inference status the fit's cluster labels, strata, and weights determine.''',
     '''    weights: FloatArray | None = None,
    minimum: int = MINIMUM_INTERVAL_CLUSTERS,
) -> InferenceStatus:
    r"""The inference status the fit's cluster labels, strata, and weights determine.'''),
    ('''    weights : ndarray of float or None, default None
        The observation weight of each row, or ``None`` for an unweighted fit.

    Returns
    -------
    str
        One of :data:`~cleverly.inference.influence.InferenceStatus`.

    Examples
    --------
    >>> import numpy as np
    >>> from cleverly.inference.cluster import cluster_inference_status''',
     '''    weights : ndarray of float or None, default None
        The observation weight of each row, or ``None`` for an unweighted fit.
    minimum : int, default MINIMUM_INTERVAL_CLUSTERS
        The fewest positive-mass clusters that keep the interval. The cross-fitted
        ``LTMLE`` passes
        :data:`~cleverly._inference_status.MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS`,
        the smallest count its registered study measures.

    Returns
    -------
    str
        One of :data:`~cleverly.inference.influence.InferenceStatus`.

    Examples
    --------
    >>> import numpy as np
    >>> from cleverly.inference.cluster import cluster_inference_status'''),
    ('''    if fewest_clusters(cluster, strata, weights) < MINIMUM_INTERVAL_CLUSTERS:
        return "few_cluster_plugin"''',
     '''    if fewest_clusters(cluster, strata, weights) < max(minimum, MINIMUM_INTERVAL_CLUSTERS):
        return "few_cluster_plugin"'''),
])

edit("src/cleverly/longitudinal/estimator.py", [
    ('''    A cross-fitted fit takes the same status as an in-sample fit: the targeting pools every
    follower, so the curve is centred at the pooled estimate and the folds do not enter the
    count.  A fit can take ``"few_cluster_plugin"`` only.''',
     '''    The targeting pools every follower, so the curve is centred at the pooled estimate and
    the folds do not enter the degrees of freedom.  A cross-fitted fit needs
    :data:`~cleverly._inference_status.MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS` clusters,
    the smallest count its registered study measures; an in-sample fit needs
    :data:`~cleverly._inference_status.MINIMUM_INTERVAL_CLUSTERS`.  A fit can take
    ``"few_cluster_plugin"`` only.'''),
    ('''    del folds  # The status reads no fold: the cluster sizes do not enter.
    return cluster_inference_status(
        data.cluster,
        weights=data.weights if data.is_weighted else None,
    )''',
     '''    return cluster_inference_status(
        data.cluster,
        weights=data.weights if data.is_weighted else None,
        minimum=(
            MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS
            if folds.n_folds > 1
            else MINIMUM_INTERVAL_CLUSTERS
        ),
    )'''),
    ('''        with positive weight mass reports no interval, p-value or standard error: every
        estimate takes the ``"few_cluster_plugin"`` status, as a point-treatment fit does.''',
     '''        with positive weight mass reports no interval, p-value or standard error: every
        estimate takes the ``"few_cluster_plugin"`` status, as a point-treatment fit does.  A
        cross-fitted fit needs
        :data:`~cleverly._inference_status.MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS`
        clusters, the smallest count its registered study measures.'''),
])
print("ok")
