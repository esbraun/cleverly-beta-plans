"""Which arrays of a data container are views of the caller's frame, per container and frame layout."""
import sys, warnings; warnings.simplefilter("ignore")
import dataclasses, numpy as np, pandas as pd
from cleverly.data import CausalData
from cleverly.longitudinal.data import LongitudinalData
from cleverly.data.mediation_data import MediationData
from cleverly.datasets import make_linear_ate, make_longitudinal
rng = np.random.default_rng(0)
def leaves(x, p="", d=0):
    if isinstance(x, np.ndarray): yield p, x
    elif isinstance(x, dict):
        for k, y in x.items(): yield from leaves(y, f"{p}[{k}]", d + 1)
    elif isinstance(x, (list, tuple)) and d < 4:
        for i, y in enumerate(x): yield from leaves(y, f"{p}[{i}]", d + 1)
    elif hasattr(x, "__dict__") and d < 4 and not isinstance(x, type) and type(x).__module__.startswith("cleverly"):
        for k, y in vars(x).items(): yield from leaves(y, p + "." + k, d + 1)
def report(tag, data, frame):
    s = sorted({f"{p}<-{c}" for p, x in leaves(data) for c in frame.columns for v in [frame[c].to_numpy()] if v.dtype != object and x.dtype != object and x.size and np.shares_memory(x, v)})
    print(f"{tag:46s}", s)
f, _ = make_linear_ate(n=300, seed=3); W = ["W1", "W2", "W3", "W4"]
f = f.assign(wt=rng.uniform(.5, 2, 300), g=.5, D=(rng.random(300) < .8).astype(float), cl=np.repeat(np.arange(60), 5), C=1.0, V=1)
fl = f.astype(float).copy()
report("point, dtypes as given", CausalData.from_frame(f, outcome="Y", treatment="A", covariates=W, weights="wt", id="cl", delta="D"), f)
report("point, one float block", CausalData.from_frame(fl, outcome="Y", treatment="A", covariates=W, weights="wt", id="cl", delta="D"), fl)
report("point, one covariate", CausalData.from_frame(fl, outcome="Y", treatment="A", covariates=["W1"], weights="wt"), fl)
report("point, continuous dose", CausalData.from_frame(fl, outcome="Y", treatment="W2", covariates=["W1"], treatment_kind="continuous"), fl)
report("point, known probabilities", CausalData.from_frame(fl, outcome="Y", treatment="A", covariates=["W1"], treatment_probabilities={1: "g", 0: "g"}), fl)
l, _ = make_longitudinal(n=300, seed=12); l = l.astype(float).copy(); l["wt"] = 1.0 + rng.random(300)
report("longitudinal", LongitudinalData.from_frame(l, outcome="Y", treatment=["A1", "A2"], baseline=["W1"], time_varying=[[], ["L2"]], censoring=["C1", "C2"], weights="wt"), l)
m = pd.DataFrame({"W": rng.normal(size=300), "A": rng.integers(0, 2, 300) * 1., "Z": rng.integers(0, 2, 300) * 1., "M": rng.integers(0, 2, 300) * 1., "Y": rng.normal(size=300)}).copy()
import inspect
try: report("mediation", MediationData.from_frame(m, outcome="Y", treatment="A", covariates=["W"], mediator="M"), m)
except Exception as x: print("mediation", inspect.signature(MediationData.from_frame))

from cleverly.survival.data import ContinuousSurvivalData
c = pd.DataFrame({"t": rng.exponential(size=300) + .01, "e": rng.integers(0, 2, 300) * 1., "A": rng.integers(0, 2, 300) * 1., "W": rng.normal(size=300)}).copy()
print(inspect.signature(ContinuousSurvivalData.from_frame))
report("exact times", ContinuousSurvivalData.from_frame(c, time="t", event="e", treatment="A", baseline=["W"]), c)
# from_arrays with the caller's own arrays
y, a, w = rng.normal(size=300), rng.integers(0, 2, 300) * 1., rng.normal(size=(300, 2))
report("point from_arrays", CausalData.from_arrays(outcome=y, treatment=a, covariates=w), pd.DataFrame({"y": y, "a": a}, copy=False)) if False else None
d = CausalData.from_arrays(outcome=y, treatment=a, covariates=w); print("from_arrays shares:", [k for k in ("outcome", "treatment", "covariates") if any(np.shares_memory(getattr(d, k), s) for s in (y, a, w))])
