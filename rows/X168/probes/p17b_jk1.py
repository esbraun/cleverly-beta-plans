"""X168 probe 17b: the JK1 replicate standard error against a hand jackknife (refit with each replicate
weight column as weights=), and against the IC standard error, with saturated learners in sample."""
import warnings
import numpy as np
from cleverly import CausalStudy, RegimeMean, TimeToEvent
from cleverly.data.replicates import ReplicateDesign
from cleverly.datasets import make_point_survival
from _cells import CellMean, CellClf
warnings.simplefilter("ignore")
f, _ = make_point_survival(n=2000, seed=5, n_times=4)
rng = np.random.default_rng(0)
for wlabel, wt in (("unit weights", np.ones(len(f))), ("weights 1-3", rng.integers(1, 4, len(f)).astype(float))):
    g = f.copy(); g["wt"] = wt; grp = rng.permutation(np.arange(len(g)) % 20)
    for j in range(20):
        g[f"r{j}"] = np.where(grp == j, 0.0, g["wt"] * 20 / 19)
    kw = dict(treatment_learner=CellClf(), censoring_learner=CellClf(), cross_fit=False, outcome_learner=CellMean(), pseudo_learner=CellMean())
    EST = RegimeMean({"arm1": 1}, horizons=(4,)); k = "risk_regimen[arm1 @ t=4]"
    base = dict(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4))
    full = CausalStudy(g, design=TimeToEvent(**base, weights="wt")).estimate(EST, **kw)[k]
    rep = CausalStudy(g, design=TimeToEvent(**base, weights="wt", replicates=ReplicateDesign(columns=[f"r{j}" for j in range(20)], type="JK1"))).estimate(EST, **kw)[k]
    th = [CausalStudy(g, design=TimeToEvent(**base, weights=f"r{j}")).estimate(EST, **kw)[k].psi for j in range(20)]
    hand = np.sqrt(19 / 20 * np.sum((np.array(th) - full.psi) ** 2))
    print(f"{wlabel}: psi {full.psi:.5f} IC se {full.std_error:.5f} | library JK1 se {rep.std_error:.5f} | hand JK1 refit se {hand:.5f}")
