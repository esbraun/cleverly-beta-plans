"""X159 p12: compositions of the projection fit on X159's surface (C2, C3, C5).

polars and pyarrow input; strata with heterogeneity_test(stratum=) and effect_curve(stratum=);
clusters below 40 (Hotelling F reference, the q > J - 2 refusal); repeats=3; weights; labels.
"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Cosine, Linear, Modifiers, Sieve
from _law import make

frame, _ = make(2000, seed=9, binary=True)
frame["S"] = (frame.x3 > 0).astype(int)
mods = Modifiers(["x1"], domains={"x1": (-1, 1)})
kw = dict(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(), outcome_by_arm=True, random_state=0)
def run(label, fr, design_extra=None, model=None, after=None, **extra):
    try:
        st = CausalStudy(fr, design=PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3", *(["S"] if "S" in (fr.columns if hasattr(fr, "columns") else fr.column_names) else [])), **(design_extra or {})))
        r = st.identify(ConditionalContrast(mods, model=model or Linear(["x1"]))).estimate(**kw, **extra)
        f = r.to_frame()
        sup = sorted(set(f["support"])) if "support" in f else None
        msg = f"psi {np.round(f['psi'].to_numpy()[:2], 4).tolist()} support {sup}"
        if after:
            msg += " | " + str(after(r))
        print(f"| {label} | {msg} |")
    except Exception as e:
        print(f"| {label} | RAISE {type(e).__name__}: {str(e)[:220]} |")
base = frame.drop(columns=["S"])
run("pandas", base)
import polars as pl, pyarrow as pa
run("polars", pl.from_pandas(base))
run("pyarrow Table", pa.Table.from_pandas(base))
run("strata S", frame, {"strata": ["S"]}, after=lambda r: (r.heterogeneity_test(stratum="S=1").p_value.__round__(4), r.effect_curve(stratum="S=1").predict({"x1": [0.0]}).round(4).tolist()))
c = frame.copy(); c["cl"] = np.arange(len(c)) % 20
run("20 clusters, q=1", c.drop(columns=["S"]), {"cluster": "cl"}, after=lambda r: r.heterogeneity_test())
run("20 clusters, q=19 cosines", c.drop(columns=["S"]), {"cluster": "cl"}, model=Cosine(["x1"], 19), after=lambda r: r.heterogeneity_test())
run("20 clusters, q=18 cosines", c.drop(columns=["S"]), {"cluster": "cl"}, model=Cosine(["x1"], 18), after=lambda r: r.heterogeneity_test())
run("repeats=3", base, repeats=3, after=lambda r: (r.heterogeneity_test().p_value.__round__(4), r.effect_curve(grid={"x1": [-0.5, 0.5]}, random_state=0).band.critical_value.__round__(3)))
w = base.copy(); w["wt"] = np.random.default_rng(0).uniform(0.5, 2, len(w))
run("weights", w, {"weights": "wt"})
run("pooled outcome regression", base, outcome_by_arm=False) if False else None
try:
    st = CausalStudy(base, design=PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3")))
    r = st.identify(ConditionalContrast(mods, model=Linear(["x1"]))).estimate(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(), random_state=0)
    print(f"| pooled outcome regression | support {sorted(set(r.to_frame()['support']))} |")
except Exception as e:
    print("pooled", e)
