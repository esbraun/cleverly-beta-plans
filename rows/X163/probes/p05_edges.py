"""X163 probe 05: input edge cases (C3) on the wide LTMLE fit."""
import warnings, traceback
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE

frame, truth = make_longitudinal(n=2000, seed=3)
kw = dict(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
spec = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
K = "ate_regimen[always vs never]"

def run(name, df, regs=None, ref="never", key=K, spec_over=None, est_over=None):
    warnings.simplefilter("ignore")
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            r = LTMLE(regs or {"always": 1, "never": 0}, reference=ref, n_folds=2, random_state=0, **{**kw, **(est_over or {})}).fit(df, **{**spec, **(spec_over or {})})
        p = r[key] if key in r.keys() else r[list(r.keys())[-1]]
        cats = sorted({type(x.message).__name__ for x in w})
        print(f"{name:45s} OK psi={p.psi:.4f} se={p.std_error:.4f} {p.support.label} warnings={len(w)} {cats}")
        return r
    except Exception as e:
        print(f"{name:45s} {type(e).__name__}: {str(e)[:220]}")

base = run("baseline", frame)
df = frame.copy(); df["W3"] = 1.0; run("constant covariate", df, spec_over={"baseline": ["W1", "W2", "W3"]})
df = frame.copy(); df["W3"] = df["W1"]; run("duplicated covariate", df, spec_over={"baseline": ["W1", "W2", "W3"]})
df = frame.copy(); df.loc[df.index[3], "W1"] = np.nan; run("NaN in baseline", df)
df = frame.copy(); df.loc[df.index[3], "W1"] = np.inf; run("inf in baseline", df)
df = frame.copy(); i = df.index[df.C1 == 1][0]; df.loc[i, "A2"] = np.nan; run("NaN treatment at observed node", df)
df = frame.copy(); i = df.index[df.C2 == 1][0]; df.loc[i, "Y"] = np.nan; run("NaN outcome observed unit", df)
df = frame.copy(); df["A1"] = df["A1"].map({0.0: "no", 1.0: "yes"}); df["A2"] = df["A2"].map({0.0: "no", 1.0: "yes"})
run("string treatment labels", df, regs={"always": "yes", "never": "no"})
df = frame.copy(); df["A1"] = df["A1"].astype(bool); df["A2"] = df["A2"].map({0.0: False, 1.0: True})
run("bool treatment", df, regs={"always": True, "never": False})
df = frame.copy(); df["A1"] = df["A1"].astype("Int64"); df["A2"] = df["A2"].astype("Int64"); df["Y"] = df["Y"].astype("Int64")
run("nullable Int64 treatment/outcome", df)
df = frame.copy(); df["W2c"] = pd.Categorical(np.where(df.W2 > 0, "hi", "lo")); run("pandas categorical covariate", df, spec_over={"baseline": ["W1", "W2c"]})
df = frame.copy(); df["W2s"] = np.where(df.W2 > 0, "hi", "lo"); run("object string covariate", df, spec_over={"baseline": ["W1", "W2s"]})
df = frame.copy(); df["W2b"] = df.W2 > 0; run("bool covariate", df, spec_over={"baseline": ["W1", "W2b"]})
try:
    import polars as pl
    run("polars frame", pl.from_pandas(frame))
except ImportError:
    print("polars not installed")
import pyarrow as pa
run("pyarrow.Table", pa.Table.from_pandas(frame, preserve_index=False))
run("arrow-backed pandas", frame.convert_dtypes(dtype_backend="pyarrow"))
df = frame.copy(); df["Y"] = np.where(df["Y"].notna(), 0.0, np.nan); run("all-zero outcome", df)
rng = np.random.default_rng(0)
df = frame.copy(); df["A1"] = (rng.random(len(df)) < 0.01).astype(float); run("1% treated at node 1", df)
df = frame.copy(); df["A1"] = (df.W1 > 0).astype(float); run("perfect separation node 1", df)
df = frame.copy(); df["A1"] = 1.0; run("treatment level absent (all treated node 1)", df)
df = frame.copy(); df["C1"] = 1.0; df["C2"] = np.where(df.C2.isna() & df.C1.eq(1), 1.0, df.C2)
f2, _ = make_longitudinal(n=2000, seed=3, censoring=False)
run("no censoring declared", f2, spec_over={"censoring": None})
f2c = f2.assign(C1=1.0, C2=1.0); run("censoring columns all 1", f2c)
df = frame.copy(); df["Yc"] = df["Y"] * 3.0 + rng.normal(size=len(df)); df.loc[df.Y.isna(), "Yc"] = np.nan
run("continuous outcome", df, spec_over={"outcome": "Yc"}, est_over={"outcome_learner": LinearRegression()})
df = frame.copy(); df["wt"] = rng.uniform(0.5, 2, len(df)); run("weights", df, spec_over={"weights": "wt"})
df = frame.copy(); df["wt"] = rng.uniform(0.5, 2, len(df)); df.loc[df.index[0], "wt"] = 0.0; run("weight zero", df, spec_over={"weights": "wt"})
df = frame.copy(); df["wt"] = rng.uniform(0.5, 2, len(df)); df.loc[df.index[0], "wt"] = -1.0; run("weight negative", df, spec_over={"weights": "wt"})
df = frame.copy(); df["wt"] = 1.0; df.loc[df.index[0], "wt"] = 1e6; run("weight extreme", df, spec_over={"weights": "wt"})
df = frame.copy(); df["cid"] = np.arange(len(df)); run("clusters of size one", df, spec_over={"id": "cid"})
df = frame.copy(); df["cid"] = 0; run("single giant cluster", df, spec_over={"id": "cid"})
df = frame.copy(); df["cid"] = np.arange(len(df)) // 50; run("40 clusters of 50", df, spec_over={"id": "cid"})
small = frame.iloc[:15]; run("n=15 with n_folds=2", small)
run("n below folds", frame.iloc[:5], est_over={})
wide = frame.copy()
for j in range(2100): wide[f"X{j}"] = rng.normal(size=len(wide))
run("p > n (2100 noise baseline)", wide, spec_over={"baseline": ["W1", "W2"] + [f"X{j}" for j in range(2100)]})
df = frame.copy(); df[1] = df["W1"]; run("non-string column name", df, spec_over={"baseline": [1, "W2"]})
