"""X155 p11: regimen riesz_tmle (direct default, analytic): labels, path agreement (n_jobs, save/load,
max_memory_bytes), plan against fit counts, summary/plot, 3 nodes. make_longitudinal laws.
  $PY rows/X155/probes/p11_regimen.py
"""
import tempfile
import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast, RegimeMean
from cleverly.datasets import make_longitudinal
from cleverly.riesz import AnalyticRepresenter

warnings.simplefilter("ignore")
frame, truth = make_longitudinal(n=1500, seed=12)
design = LongitudinalTreatment(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"],
                               time_varying=[[], ["L2"]], censoring=["C1", "C2"])
study = CausalStudy(frame, design=design)
contrast = study.identify(RegimeContrast({"always": 1, "never": 0}, reference="never"))
L = {"outcome_learner": LinearRegression(), "pseudo_learner": LinearRegression(), "random_state": 5, "n_folds": 5}


def show(name, res):
    f = res.to_frame()
    cols = [c for c in ("estimand", "psi", "std_err", "support", "inference") if c in f]
    print(name, f[cols].round(5).to_dict("records"))
    return f[["psi", "std_err"]].to_numpy(float)


print("truth", getattr(truth, "values", truth) if not isinstance(truth, dict) else truth)
ref = contrast.estimate("riesz_tmle", **L)
r0 = show("direct", ref)
print("planned", contrast.planned_fits("riesz_tmle", **L))
for name, kw in [("n_jobs=4", {"n_jobs": 4}), ("max_memory_bytes=5e8", {"max_memory_bytes": 500_000_000})]:
    try:
        print(name, np.max(np.abs(show(name, contrast.estimate("riesz_tmle", **L, **kw)) - r0)))
    except Exception as exc:  # noqa: BLE001
        print(name, type(exc).__name__, str(exc)[:200])
path = tempfile.NamedTemporaryFile(suffix=".pkl", delete=False).name
ref.save(path)
print("save/load", np.max(np.abs(show("loaded", cleverly.load(path)) - r0)))
an = contrast.estimate("riesz_tmle", representer=AnalyticRepresenter(), treatment_learner=LogisticRegression(),
                       censoring_learner=LogisticRegression(), **L)
show("analytic", an)
ltmle = contrast.estimate("tmle", treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression(), **L)
show("ltmle", ltmle)
show("direct submodel=weighted", contrast.estimate("riesz_tmle", submodel="weighted", **L))
show("direct repeats=2", contrast.estimate("riesz_tmle", repeats=2, **L))
show("direct means", study.identify(RegimeMean({"always": 1, "never": 0})).estimate("riesz_tmle", **L))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
before = len(plt.get_fignums())
ref.plot()
print("open figures after plot", len(plt.get_fignums()) - before)
print("summary chars", len(str(ref.summary())))
