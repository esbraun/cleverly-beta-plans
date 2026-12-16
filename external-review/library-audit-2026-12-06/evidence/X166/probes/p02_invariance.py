"""X166 p02: exact invariances and path agreement for gcomp, ipw and the parametric g-formula
(row order, non-default index, column names, dtypes, polars/arrow, weights of one, save/load,
n_jobs, keep_learners, random_state repeat, global state)."""
import sys, os, tempfile, warnings
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
import cleverly
from _common import COLS, frame, fit, vals, attempt

data, _ = frame(2000, 0)
for kind in ("gcomp", "ipw", "gformula"):
    print("==", kind)
    base = fit(kind, data)
    b = vals(base)
    def same(label, other, tol=1e-10):
        if isinstance(other, Exception):
            return
        v = vals(other)
        d = np.nanmax(np.abs(v - b)) if v.shape == b.shape else float("inf")
        print(f"  {label}: max diff {d:.2e} {'OK' if d <= tol else 'DIFF'}")
    perm = np.random.default_rng(1).permutation(len(data))
    same("row order", attempt("row order", lambda: fit(kind, data.iloc[perm]))[0], 1e-8)
    idx = data.copy(); idx.index = np.arange(len(data)) * 7 + 1000
    same("index", attempt("index", lambda: fit(kind, idx))[0])
    same("column order", attempt("colorder", lambda: fit(kind, data[data.columns[::-1]]))[0])
    ren = data.rename(columns={"W1": "w.1 x", "L2": "l 2"})
    c2 = dict(COLS, baseline=["w.1 x", "W2"], time_varying=[[], ["l 2"]])
    ek = {"covariate_types": {"l 2": "normal"}} if kind == "gformula" else None
    same("dotted names", attempt("names", lambda: fit(kind, ren, cols=c2, est_kw=ek))[0])
    f32 = data.copy(); f32[["W1", "W2", "L2"]] = f32[["W1", "W2", "L2"]].astype("float32")
    same("float32 covs", attempt("f32", lambda: fit(kind, f32))[0], 1e-5)
    i64 = data.copy()
    for c in ("A1", "A2", "C1", "C2", "Y"):
        if c in i64:
            i64[c] = i64[c].astype("Int64")
    same("nullable Int64", attempt("Int64", lambda: fit(kind, i64))[0])
    try:
        import polars as pl
        same("polars", attempt("polars", lambda: fit(kind, pl.from_pandas(data)))[0])
    except ImportError:
        print("  polars not installed")
    import pyarrow as pa
    same("pyarrow.Table", attempt("arrow", lambda: fit(kind, pa.Table.from_pandas(data)))[0])
    w1 = data.assign(wt=1.0)
    same("weights of one", attempt("w1", lambda: fit(kind, w1, weights="wt"))[0])
    same("n_jobs=2", attempt("njobs", lambda: fit(kind, data, est_kw={"n_jobs": 2}))[0])
    same("keep_learners=False", attempt("kl", lambda: fit(kind, data, est_kw={"keep_learners": False}))[0])
    same("repeat", attempt("repeat", lambda: fit(kind, data))[0], 0)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "r.cleverly")
        def rt():
            base.save(p)
            return cleverly.load(p)
        same("save/load", attempt("save", rt)[0], 0)
    # global state
    st = np.random.get_state()[1][:3].copy(); filt = list(warnings.filters)
    fit(kind, data)
    print("  global RNG untouched:", np.array_equal(st, np.random.get_state()[1][:3]), "warning filters untouched:", filt == list(warnings.filters))
    print("  frame unmutated:", data.equals(frame(2000, 0)[0]))
