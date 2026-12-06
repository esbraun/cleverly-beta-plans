"""C3: cluster ids and treatment levels on the study API."""
import numpy as np, pandas as pd
from _common import law, fit, run
from cleverly import PointTreatment, ATE
df = law(n=600); rng = np.random.default_rng(3)
def cl(**k): return PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"), **k)
run("cluster of size one each (== unclustered?)", lambda: fit(df.assign(c=np.arange(600)), design=cl(cluster="c")).to_frame()[["psi","std_err"]].values.tolist(), None)
run("unclustered", lambda: fit(df).to_frame()[["psi","std_err"]].values.tolist())
run("single giant cluster", lambda: fit(df.assign(c=1), design=cl(cluster="c")))
run("two clusters", lambda: fit(df.assign(c=np.arange(600) % 2), design=cl(cluster="c")).to_frame()[["psi","ci_lower","support"]].values.tolist())
run("string cluster ids", lambda: fit(df.assign(c=(np.arange(600) % 60).astype(str)), design=cl(cluster="c")).to_frame()[["psi","support"]].values.tolist())
d = df.assign(c=(np.arange(600) % 60).astype(float)); d.loc[3, "c"] = np.nan
run("NaN cluster id", lambda: fit(d, design=cl(cluster="c")).to_frame()[["psi","support"]].values.tolist())
d = df.assign(c=pd.array(np.arange(600) % 60, dtype="Int64")); d.loc[3, "c"] = pd.NA
run("pd.NA cluster id", lambda: fit(d, design=cl(cluster="c")).to_frame()[["psi","support"]].values.tolist())
d = df.assign(c=np.where(np.arange(600) % 60 == 0, None, (np.arange(600) % 60).astype(str)))
run("None string cluster id", lambda: fit(d, design=cl(cluster="c")).to_frame()[["psi","support"]].values.tolist())
run("cluster also in adjustment", lambda: fit(df.assign(c=(np.arange(600)%60).astype(float)), design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","c"), cluster="c")))
d = df.copy(); d["A"] = rng.integers(0, 25, 600).astype(float)
run("25-level treatment", lambda: fit(d))
d = df.copy(); d["A"] = np.where(df.A == 1, 0.1 + 0.2, 0.3)
run("levels 0.1+0.2 vs 0.3 (float near-duplicates)", lambda: fit(d))
d = df.copy(); d["W1"] = d["W1"].astype(object)
run("numeric covariate stored as object dtype", lambda: fit(d).to_frame()["psi"].tolist())
d = df.copy(); d["W1"] = d["W1"].round(2).astype(str)
run("numeric covariate stored as strings", lambda: fit(d).to_frame()["psi"].tolist())
d = df.copy(); d["Y"] = d["Y"].astype(str)
run("outcome as strings '0.0'/'1.0'", lambda: fit(d))
