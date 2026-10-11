"""X24 planning probe: fit cost at the planned study sizes (read-only on the worktree)."""

import time
import warnings

import numpy as np
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly.datasets import make_clustered
from cleverly.estimators import DRTMLE, TMLE

print(cleverly.__file__)
warnings.simplefilter("ignore")


def unequal(frame, seed):
    rng = np.random.default_rng(seed)
    keep = []
    for _, group in frame.groupby("cluster"):
        size = int(rng.integers(2, 19))
        keep.extend(group.index[: min(size, len(group))])
    return frame.loc[keep]


def learners():
    return dict(
        outcome_learner=LogisticRegression(C=1e6, max_iter=1000),
        treatment_learner=LogisticRegression(C=1e6, max_iter=1000),
    )


for n_clusters, size in ((200, 18), (10, 18), (30, 18)):
    frame, _ = make_clustered(n=n_clusters * size, cluster_size=size, seed=3, family="binomial")
    frame = unequal(frame, 4)
    for label, make in (
        ("tmle_xfit", lambda: TMLE(cross_fit=True, n_folds=5, random_state=0, estimands=["ey0", "ey1", "ate"], **learners())),
        ("tmle_insample", lambda: TMLE(cross_fit=False, random_state=0, estimands=["ey0", "ey1", "ate"], **learners())),
    ):
        start = time.perf_counter()
        reps = 5
        for _ in range(reps):
            est = make()
            result = est.fit(
                frame,
                outcome="Y",
                treatment="A",
                covariates=["W1", "W2"],
                id="cluster",
            )
        elapsed = (time.perf_counter() - start) / reps
        print(n_clusters, len(frame), label, f"{elapsed:.3f}s", result.single()["ate"].inference)
