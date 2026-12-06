"""X168 probe 20 (findings-review follow-ups): drift-correction witness, 1% treated warnings,
reference swap, survival plots and matplotlib state."""
import warnings
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeContrast, RegimeMean, TimeToEvent
from cleverly.methods import DRTMLEMethod
from cleverly.datasets import make_point_survival
LR = LogisticRegression(max_iter=1000)
D = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4))
EST = RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(4,)); K = "ate_regimen[arm1 vs arm0 @ t=4]"
f, truth = make_point_survival(n=2000, seed=21, n_times=4)
# drift witness: a wrong (constant) event hazard beside correct mechanisms; the drift terms must be nonzero
warnings.simplefilter("ignore")
for label, ol in (("logistic outcome", LR), ("constant outcome", DummyClassifier(strategy="prior"))):
    hz = CausalStudy(f, design=D).estimate(EST, outcome_learner=ol, treatment_learner=LR, censoring_learner=LR, survival_model="hazard", targeting="one_step")
    dr = CausalStudy(f, design=D).estimate(EST, outcome_learner=ol, treatment_learner=LR, censoring_learner=LR, method=DRTMLEMethod())
    print(f"{label}: hazard {hz[K].psi:.4f} se {hz[K].std_error:.4f} | DR {dr[K].psi:.4f} se {dr[K].std_error:.4f} | truth {truth[K]:.4f}")
    rec = dr.drift
    print("   drift record keys", list(rec)[:4] if isinstance(rec, dict) else type(rec))
    first = next(iter(rec.values())) if isinstance(rec, dict) else rec
    print("   ", {a: getattr(first, a) for a in dir(first) if not a.startswith("_") and isinstance(getattr(first, a), (int, float, bool, tuple))})
# 1% treated: warnings
g = f.copy(); g["A"] = (np.random.default_rng(0).random(len(g)) < 0.01).astype(float)
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    r = CausalStudy(g, design=D).estimate(EST, outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LR, censoring_learner=LR, cross_fit=False)
print("1% treated:", int(g.A.sum()), "treated;", r[K].support.label, "warnings", sorted({x.category.__name__ for x in w}))
warnings.simplefilter("ignore")
# reference swap
a = CausalStudy(f, design=D).estimate(EST, outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LR, censoring_learner=LR, cross_fit=False)
b = CausalStudy(f, design=D).estimate(RegimeContrast({"arm0": 0, "arm1": 1}, reference="arm1", horizons=(4,)), outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LR, censoring_learner=LR, cross_fit=False)
e0, e1 = a[K], b["ate_regimen[arm0 vs arm1 @ t=4]"]
print("swap: psi sum", e0.psi + e1.psi, "ci mirrored", abs(e0.ci[0] + e1.ci[1]) + abs(e0.ci[1] + e1.ci[0]))
# plots
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import cleverly.plotting as cp
rc = dict(matplotlib.rcParams); n0 = len(plt.get_fignums())
m = CausalStudy(f, design=D).estimate(RegimeMean({"arm1": 1, "arm0": 0}), outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LR, censoring_learner=LR, cross_fit=False)
for name, fn in (("curve", lambda: cp.curve(m)), ("overlap censoring", lambda: cp.overlap(m, censoring=True))):
    fig = fn(); print(name, type(fig).__name__, "open figures", len(plt.get_fignums()) - n0); plt.close(fig)
print("rcParams unchanged:", dict(matplotlib.rcParams) == rc, "stray figures:", len(plt.get_fignums()) - n0)
