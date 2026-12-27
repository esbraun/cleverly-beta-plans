"""A second estimate after an ordinary in-place pandas edit, by column type; and other backends' score columns."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, polars as pl, pyarrow as pa
from sklearn.linear_model import LogisticRegression, Ridge
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate, make_longitudinal
from cleverly.longitudinal import LTMLE
W = ["W1", "W2", "W3", "W4"]
K = dict(outcome_learner=Ridge(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0)
def ate(study): return round(float(study.identify(ATE()).estimate(**K).estimates["ate"].psi), 6)
base, _ = make_linear_ate(n=600, seed=3)
def cast(kind):
    f = base.copy()
    if kind == "Float64/Int64": f = f.astype({c: "Int64" if c == "A" else "Float64" for c in f.columns})
    if kind == "arrow-backed": f = f.astype({c: "int64[pyarrow]" if c == "A" else "double[pyarrow]" for c in f.columns})
    if kind == "object outcome": f = f.astype({"Y": object})
    if kind == "categorical A": f["A"] = pd.Categorical(f["A"])
    if kind == "bool A": f["A"] = f["A"].astype(bool)
    if kind == "string A": f["A"] = np.where(f["A"] == 1, "t", "c")
    return f
for kind in ("numpy", "Float64/Int64", "arrow-backed", "object outcome", "categorical A", "bool A", "string A"):
    try:
        f = cast(kind); s = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(W)))
        a = ate(s); f.loc[base["A"] == 1, "Y"] = 0.0; b = ate(s)
        one, two = f["A"].iloc[0], f["A"].iloc[int(np.argmax((base["A"] != base["A"].iloc[0]).to_numpy()))]
        f.loc[f.index[:200], "A"] = one; f.loc[f.index[200:400], "A"] = two; c = ate(s)
        print(f"{kind:16s} first {a}  after .loc on Y {b}  after .loc on A {c}  {'MOVES' if len({a, b, c}) > 1 else 'same'}")
    except Exception as e: print(kind, type(e).__name__, str(e)[:150])
for name, make, get in (("polars", pl.DataFrame, lambda s: s._source["sc"].to_numpy()), ("arrow", pa.table, lambda s: s._source["sc"].to_numpy())):
    d = {c: base[c].to_numpy().copy() for c in base.columns}; d["sc"] = 0.5 * d["W1"]
    s = CausalStudy(make(d), design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(W)))
    a = float(get(s).sum()); e1 = ate(s); d["sc"][:] = 9.0; d["Y"][:300] = 0.0; d["A"][:] = 1 - d["A"]
    print(f"{name:16s} score column sum {a:.4f} -> {float(get(s).sum()):.4f}; estimate {e1} -> {ate(s)}")
