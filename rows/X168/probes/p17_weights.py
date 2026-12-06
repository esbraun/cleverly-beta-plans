"""X168 probe 17: integer probability weights against duplicated rows with saturated learners (point
estimates exact); JK1 replicates with full-sample weights; hazard route weights."""
import warnings
import numpy as np
from cleverly import CausalStudy, RegimeMean, TimeToEvent
from cleverly.data.replicates import ReplicateDesign
from cleverly.datasets import make_point_survival
from _cells import CellMean, CellClf
warnings.simplefilter("ignore")
f, _ = make_point_survival(n=2000, seed=5, n_times=4, causes=2)
f["wt"] = np.random.default_rng(0).integers(1, 4, len(f)).astype(float)
dup = f.loc[f.index.repeat(f["wt"].astype(int))].reset_index(drop=True)
lab = {1: "relapse", 2: "death"}
Dw = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), causes=lab, weights="wt")
Dd = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), causes=lab)
EST = RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4))
for model in ("iterated_mean", "hazard"):
    kw = dict(treatment_learner=CellClf(), censoring_learner=CellClf(), cross_fit=False)
    kw.update(dict(outcome_learner=CellMean(), pseudo_learner=CellMean()) if model == "iterated_mean" else dict(outcome_learner=CellClf(), survival_model="hazard", targeting="one_step"))
    a = CausalStudy(f, design=Dw).estimate(EST, **kw); b = CausalStudy(dup, design=Dd).estimate(EST, **kw)
    print(model, "weights vs duplicates, max psi diff", max(abs(a[k].psi - b[k].psi) for k in a.estimates))
    g = f.copy(); grp = np.arange(len(g)) % 20
    for j in range(20):
        g[f"r{j}"] = np.where(grp == j, 0.0, g["wt"] * 20 / 19)
    Dr = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), causes=lab, weights="wt", replicates=ReplicateDesign(columns=[f"r{j}" for j in range(20)], type="JK1"))
    try:
        r = CausalStudy(g, design=Dr).estimate(EST, **kw)
        k = "cif_regimen[arm1, relapse @ t=4]"
        print(model, "JK1", r[k].psi, "se", r[k].std_error, "vs IC se", a[k].std_error, r[k].support.label)
        print("   rmst", r.rmst("arm1", 4).std_error, "incidence_total", r.incidence_total().iloc[3].to_dict())
    except Exception as exc:
        print(model, "JK1", type(exc).__name__, str(exc)[:300])
