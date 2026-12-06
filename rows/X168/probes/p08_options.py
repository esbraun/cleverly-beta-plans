"""X168 probe 08: weights, clusters, JK1 replicates, eliminate=, isotonic=, DRTMLEMethod on TimeToEvent."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeContrast, RegimeMean, TimeToEvent
from cleverly.datasets import make_point_survival
from cleverly.data.replicates import ReplicateDesign
LR = LogisticRegression(max_iter=1000)
IM = dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LR, censoring_learner=LR, cross_fit=False)
HZ = dict(outcome_learner=LR, treatment_learner=LR, censoring_learner=LR, cross_fit=False, survival_model="hazard", targeting="one_step")
EST = RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(4,))
K = "ate_regimen[arm1 vs arm0 @ t=4]"
frame, truth = make_point_survival(n=1200, seed=5, n_times=4)
D = dict(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4))
def go(label, fr, dkw=None, kw=IM, est=EST, key=K):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = CausalStudy(fr, design=TimeToEvent(**{**D, **(dkw or {})})).estimate(est, **kw)
            e = r[key]
            print(f"[{label}] psi={e.psi:.5f} se={e.std_error:.5f} {e.support.label}")
            out = r
        except Exception as exc:
            print(f"[{label}] {type(exc).__name__}: {str(exc)[:300]}"); out = None
    names = sorted({x.category.__name__ for x in w})
    if names: print("    warnings:", names, [str(x.message)[:120] for x in w][:3])
    return out
r0 = go("plain", frame)
# weights = 1 equals unweighted (exact)
g = frame.copy(); g["wt"] = 1.0; go("weights all one", g, {"weights": "wt"})
g = frame.copy(); g["wt"] = 2.0; go("weights all two", g, {"weights": "wt"})
# integer frequency weights vs duplicated rows: point estimate equal (exact for in-sample GLMs)
rng = np.random.default_rng(0); g = frame.copy(); g["wt"] = rng.integers(1, 3, len(g)).astype(float)
dup = g.loc[g.index.repeat(g["wt"].astype(int))].reset_index(drop=True)
go("weights 1-2", g, {"weights": "wt"}); go("duplicated rows", dup)
g = frame.copy(); g["wt"] = 0.0; g.loc[:5, "wt"] = 1; go("weights mostly zero", g, {"weights": "wt"})
g = frame.copy(); g["wt"] = -1.0; go("negative weights", g, {"weights": "wt"})
# clusters: singleton clusters equal unclustered SE
g = frame.copy(); g["cl"] = np.arange(len(g)); go("singleton clusters", g, {"cluster": "cl"})
g = frame.copy(); g["cl"] = 0; go("one giant cluster", g, {"cluster": "cl"})
g = frame.copy(); g["cl"] = np.arange(len(g)) // 30; go("40 clusters of 30", g, {"cluster": "cl"})
# JK1 replicates (delete-one-group of 20 groups)
g = frame.copy(); grp = np.arange(len(g)) % 20
for j in range(20):
    g[f"r{j}"] = np.where(grp == j, 0.0, 20 / 19)
go("JK1 replicates", g, {"replicates": ReplicateDesign(columns=[f"r{j}" for j in range(20)], type="JK1")})
go("JK1 replicates hazard", g, {"replicates": ReplicateDesign(columns=[f"r{j}" for j in range(20)], type="JK1")}, kw=HZ)
# isotonic on mean
rm = go("isotonic", frame, kw={**IM, "isotonic": True}, est=RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4)), key="risk_regimen[arm1 @ t=4]")
print("   isotonic_moves", rm.isotonic_moves if rm else None)
go("isotonic hazard", frame, kw={**HZ, "isotonic": True}, est=RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4)), key="risk_regimen[arm1 @ t=4]")
# eliminate
two, t2 = make_point_survival(n=3000, seed=5, n_times=4, causes=2)
for model, kw in (("im", {**IM, "competing_learner": LR}), ("hazard", {**HZ, "competing_learner": LR})):
    r = go(f"eliminate death {model}", two, {"causes": {1: "relapse", 2: "death"}, "eliminate": ["death"]}, kw=kw)
    if r is not None:
        print("    keys", list(r.estimates)[:4])
        try: print("    rmst", r.rmst("arm1", 4).psi, "ratio", r.ratio(list(r.estimates)[0], list(r.estimates)[0]).psi)
        except Exception as exc: print("    rmst/ratio", type(exc).__name__, str(exc)[:200])
go("eliminate everything", two, {"causes": {1: "relapse", 2: "death"}, "eliminate": ["death", "relapse"]})
go("eliminate unknown", two, {"causes": {1: "relapse", 2: "death"}, "eliminate": ["dead"]})
# drift-corrected
from cleverly.methods import DRTMLEMethod
r = go("DRTMLE", frame, kw=dict(method=DRTMLEMethod(), outcome_learner=LR, treatment_learner=LR, censoring_learner=LR), est=EST)
if r is not None:
    print("    drift", type(r.drift).__name__)
    for f in ("rmst", "rmtl"):
        try: getattr(r, f)("arm1", 4); print("    ", f, "no refusal!")
        except Exception as exc: print("    ", f, type(exc).__name__, str(exc)[:160])
go("DRTMLE competing", two, {"causes": {1: "relapse", 2: "death"}}, kw=dict(method=DRTMLEMethod(), outcome_learner=LR, treatment_learner=LR, censoring_learner=LR), key="ate_regimen[arm1 vs arm0, relapse @ t=4]")
three, _ = make_point_survival(n=1200, seed=5, n_times=4, arms=3)
go("DRTMLE three arms", three, kw=dict(method=DRTMLEMethod(), outcome_learner=LR, treatment_learner=LR, censoring_learner=LR), est=RegimeContrast({"a2": 2, "a0": 0}, reference="a0", horizons=(4,)), key="ate_regimen[a2 vs a0 @ t=4]")
go("DRTMLE restricted", frame, kw=dict(method=DRTMLEMethod(), outcome_learner=LR, treatment_learner=LR, censoring_learner=LR), est=RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(4,), restricted_horizons=(4,)))
