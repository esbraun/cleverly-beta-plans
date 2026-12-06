"""C3: bad values, names, index, invariances and frame mutation on the study API."""
import numpy as np, pandas as pd, polars as pl
from _common import law, fit, run
from cleverly import ATE, PointTreatment, CausalStudy

df = law()
base = fit(df).to_frame()["psi"].tolist()
run("ATE(reference=1) = -base", lambda: fit(df, estimand=ATE(reference=1)).to_frame()["psi"].tolist(), [-x for x in base])

def mutate(col, rows, val, dtype=None):
    d = df.copy()
    if dtype: d[col] = d[col].astype(dtype)
    d.loc[rows, col] = val
    return d
for col in ["W1", "A", "Y"]:
    run(f"NaN in {col}", lambda: fit(mutate(col, [5], np.nan)))
    run(f"inf in {col}", lambda: fit(mutate(col, [5], np.inf)))
    run(f"pd.NA in {col} (Float64)", lambda: fit(mutate(col, [5], pd.NA, "Float64")))
    run(f"None in {col} (object)", lambda: fit(mutate(col, [5], None, "object")))
    run(f"polars null in {col}", lambda: fit(pl.from_pandas(df).with_columns(pl.when(pl.int_range(pl.len()) == 5).then(None).otherwise(pl.col(col)).alias(col))))
d = df.copy(); d["Y"] = d["Y"] * 2
run("Y in {0,2} auto", lambda: fit(d))
d = df.copy(); d["A"] = d["A"].where(d.index != 3, 0.5)
run("A with one 0.5 value", lambda: fit(d))
d = df.copy(); d["wt"] = 1.0
for name, v in [("NaN", np.nan), ("negative", -1.0), ("zero", 0.0), ("inf", np.inf), ("huge", 1e12)]:
    dd = d.copy(); dd.loc[5, "wt"] = v
    run(f"weight {name}", lambda: fit(dd, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"), weights="wt")))
dd = d.copy(); dd["wt"] = 0.0
run("all-zero weights", lambda: fit(dd, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"), weights="wt")))
run("constant weights 1 vs no weights", lambda: fit(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"), weights="wt")).to_frame()["psi"].tolist(), base)
dd = d.copy(); dd["wt"] = 3.0
run("constant weights 3 vs no weights", lambda: fit(dd, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"), weights="wt")).to_frame()["psi"].tolist(), base)

# names
d = df.rename(columns={"W1": "w.one", "W2": "w two", "W3": "W3:x", "A": "trt.arm", "Y": "y out"})
run("dotted/space names", lambda: fit(d, design=PointTreatment(outcome="y out", treatment="trt.arm", adjustment=("w.one","w two","W3:x","W4"))).to_frame()["psi"].tolist(), base)
d = df.copy(); d.columns = [0, 1, 2, 3, "A", "Y"]
run("integer covariate names", lambda: fit(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=(0,1,2,3))).to_frame()["psi"].tolist(), base)
d = df.copy(); d.columns = ["W1", "W2", "W3", "W4", 10, 20]
run("integer A/Y names", lambda: fit(d, design=PointTreatment(outcome=20, treatment=10, adjustment=("W1","W2","W3","W4"))).to_frame()["psi"].tolist(), base)
run("adjustment as list", lambda: fit(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W1","W2","W3","W4"])).to_frame()["psi"].tolist(), base)
run("adjustment as a single string", lambda: fit(df, design=PointTreatment(outcome="Y", treatment="A", adjustment="W1")))
run("adjustment repeats a column", lambda: fit(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W1","W2","W3","W4"))))
run("adjustment includes A", lambda: fit(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","A"))))
run("adjustment includes Y", lambda: fit(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","Y"))))
run("missing column", lambda: fit(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W9"))))
run("outcome == treatment", lambda: fit(df, design=PointTreatment(outcome="A", treatment="A", adjustment=("W1",))))
run("no adjustment, not randomized", lambda: fit(df, design=PointTreatment(outcome="Y", treatment="A")))
run("empty adjustment tuple", lambda: fit(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=())))
dup = pd.concat([df, df[["W1"]]], axis=1)
run("duplicated column label in frame", lambda: fit(dup))

# index
d = df.copy(); d.index = d.index[::-1] * 7 + 3
run("non-default int index", lambda: fit(d).to_frame()["psi"].tolist(), base)
d = df.copy(); d.index = [f"r{i}" for i in range(len(d))]
run("string index", lambda: fit(d).to_frame()["psi"].tolist(), base)
d = df.copy(); d.index = [0] * len(d)
run("all-duplicate index", lambda: fit(d).to_frame()["psi"].tolist(), base)
d = df.copy(); d.index = pd.MultiIndex.from_arrays([d.index % 3, d.index])
run("MultiIndex", lambda: fit(d).to_frame()["psi"].tolist(), base)
run("pandas slice view (rows 0..599 of 1200)", lambda: fit(pd.concat([df, df]).iloc[:600]).to_frame()["psi"].tolist(), base)

# invariance in-sample with deterministic learners
b0 = fit(df, cross_fit=False).to_frame()["psi"].tolist()
perm = np.random.default_rng(1).permutation(len(df))
run("row permutation, cross_fit=False", lambda: fit(df.iloc[perm]).to_frame()["psi"].tolist() and fit(df.iloc[perm], cross_fit=False).to_frame()["psi"].tolist(), b0)
run("column order, cross_fit=False", lambda: fit(df[["Y", "W4", "A", "W2", "W1", "W3"]], cross_fit=False).to_frame()["psi"].tolist(), b0)
run("adjustment order, cross_fit=False", lambda: fit(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W4","W3","W2","W1")), cross_fit=False).to_frame()["psi"].tolist(), b0)
run("row permutation, cross-fit (folds move; differs expected)", lambda: fit(df.iloc[perm]).to_frame()["psi"].tolist(), base)
run("same random_state twice", lambda: fit(df).to_frame()["psi"].tolist(), base)

# mutation
for name, frame in [("pandas", df.copy()), ("pandas categorical", df.assign(C=pd.Categorical(np.where(df.W1>0, "a", "b")))), ("polars", pl.from_pandas(df))]:
    snap = frame.clone() if hasattr(frame, "clone") else frame.copy(deep=True)
    adj = ("W1","W2","W3","W4") + (("C",) if "C" in frame.columns else ())
    fit(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj))
    same = frame.equals(snap) if hasattr(frame, "equals") and not hasattr(frame, "clone") else frame.equals(snap)
    print(f"mutation check {name}: unchanged={same}, columns={list(frame.columns)}")
