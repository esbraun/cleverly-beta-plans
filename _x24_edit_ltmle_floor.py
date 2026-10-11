from pathlib import Path


def edit(path: str, pairs: list[tuple[str, str]]) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, s.count(old), old[:90])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "src/cleverly/inference/cluster.py",
    [
        (
            """    strata: IntArray | None = None,
    weights: FloatArray | None = None,
) -> InferenceStatus:""",
            """    strata: IntArray | None = None,
    weights: FloatArray | None = None,
    minimum: int | None = None,
) -> InferenceStatus:""",
        ),
        (
            """    weights : ndarray of float or None, default None
        The observation weight of each row, or ``None`` for an unweighted fit.

    Returns
    -------
    str
        One of :data:`~cleverly.inference.influence.InferenceStatus`.

    Examples""",
            """    weights : ndarray of float or None, default None
        The observation weight of each row, or ``None`` for an unweighted fit.
    minimum : int or None, default None
        The floor. ``None`` reads
        :data:`~cleverly._inference_status.MINIMUM_INTERVAL_CLUSTERS`. ``LTMLE`` passes
        :data:`~cleverly._inference_status.MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS`.

    Returns
    -------
    str
        One of :data:`~cleverly.inference.influence.InferenceStatus`.

    Examples""",
        ),
        (
            """    if fewest_clusters(cluster, strata, weights) < MINIMUM_INTERVAL_CLUSTERS:""",
            """    floor = MINIMUM_INTERVAL_CLUSTERS if minimum is None else minimum
    if fewest_clusters(cluster, strata, weights) < floor:""",
        ),
    ],
)
edit(
    "src/cleverly/longitudinal/estimator.py",
    [
        (
            """    :data:`~cleverly._inference_status.MINIMUM_INTERVAL_CLUSTERS` is the threshold.""",
            """    :data:`~cleverly._inference_status.MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS` is the
    threshold: the registered few-cluster study measures in-sample ``LTMLE`` from 20 clusters.""",
        ),
        (
            """    return cluster_inference_status(
        data.cluster,
        weights=data.weights if data.is_weighted else None,
    )""",
            """    return cluster_inference_status(
        data.cluster,
        weights=data.weights if data.is_weighted else None,
        minimum=MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS,
    )""",
        ),
        (
            """        with fewer than :data:`~cleverly._inference_status.MINIMUM_INTERVAL_CLUSTERS`""",
            """        with fewer than
        :data:`~cleverly._inference_status.MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS`""",
        ),
        (
            """from .._inference_status import (
    NO_SIMULTANEOUS_BANDS,""",
            """from .._inference_status import (
    MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS,
    NO_SIMULTANEOUS_BANDS,""",
        ),
    ],
)
print("ok")
