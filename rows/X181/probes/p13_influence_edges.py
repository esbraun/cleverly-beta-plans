"""X181 p13: influence() on edge curves (C3): constant, all-zero, one giant cluster, singleton
clusters, two units; and weights/overlap with extreme user weights."""
import warnings; warnings.simplefilter("ignore")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from cleverly.inference.influence import ParameterEstimate
from cleverly.inference.cluster import influence_variance
import cleverly.plotting as P
def est(curve, n_clusters=None, cluster=None):
    curve = np.asarray(curve, float)
    v = influence_variance(curve, cluster) if np.ptp(curve) > 0 and (cluster is None or len(np.unique(cluster)) > 1) else 1.0
    return ParameterEstimate(name="h", psi=0.0, influence_curve=curve, variance=v, n=curve.size,
                             n_clusters=curve.size if n_clusters is None else n_clusters)
rng = np.random.default_rng(0)
cases = {
    "constant": (est(np.full(50, 2.0)), None),
    "all zero": (est(np.zeros(50)), None),
    "two units": (est([1.0, -1.0]), None),
    "one giant cluster": (est(rng.normal(size=50), n_clusters=1), np.zeros(50, int)),
    "two clusters": (est(rng.normal(size=50), n_clusters=2, cluster=np.repeat([0, 1], 25)), np.repeat([0, 1], 25)),
    "singleton clusters": (est(rng.normal(size=50), n_clusters=50, cluster=np.arange(50)), np.arange(50)),
    "one dominant row": (est(np.r_[1e3, rng.normal(size=999)]), None),
}
for tag, (e, cl) in cases.items():
    plt.close("all")
    try:
        fig = P.influence(e, cluster=cl); print(f"{tag:20s} draws | {[t for t in P.notes(fig) if 'Kish' in t or 'not the' in t]}")
    except Exception as ex:
        print(f"{tag:20s} {type(ex).__name__}: {str(ex)[:120]}")
