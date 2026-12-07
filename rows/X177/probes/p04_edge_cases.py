"""X177 probe 04: C3 input edge cases and C4 refusals across the three point surfaces.

Each case fits a small point TMLE (L0 learners) and calls positivity_report, the facade
truncation_curve and covariate_balance; it prints ok / the exception type and first words.
"""
from __future__ import annotations

import traceback
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE
from cleverly.sensitivity import covariate_balance, positivity_report

warnings.simplefilter("ignore")
rng = np.random.default_rng(5)
N = 1200


def base(n=N):
    w1, w2 = rng.normal(size=(2, n))
    g = 1 / (1 + np.exp(-(0.8 * w1)))
    a = (rng.random(n) < g).astype(float)
    y = a + w1 + rng.normal(size=n)
    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Y": y})


def est(**kw):
    kw.setdefault("q_bounds", (-30.0, 30.0))
    return TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=2000),
                n_folds=3, random_state=0, **kw)


def run(label, frame, fit_kw=None, est_kw=None, bal_kw=None, curve_kw=None):
    fit_kw = fit_kw or {}
    out = []
    try:
        res = est(**(est_kw or {})).fit(frame, **{"outcome": "Y", "treatment": "A", **fit_kw}).single()
    except Exception as e:  # noqa: BLE001
        print(f"{label:38s} FIT {type(e).__name__}: {str(e)[:150]}")
        return None
    for name, call in (
        ("pos", lambda: positivity_report(res)),
        ("curve", lambda: res.diagnostics.truncation_curve(**(curve_kw or {}))),
        ("bal", lambda: covariate_balance(res, random_state=0, **(bal_kw or {}))),
        ("bal.summary", lambda: covariate_balance(res, random_state=0, **(bal_kw or {})).summary()),
        ("pos.summary", lambda: positivity_report(res).summary()),
    ):
        try:
            v = call()
            extra = ""
            if name == "bal":
                fr = v.to_frame()
                extra = f"[{len(fr)} rows, covs {list(fr['covariate'].unique())[:6]}, band {'smd_null_low' in fr and bool(np.isfinite(fr['smd_null_low']).any())}]"
            out.append(f"{name}=ok{extra}")
        except Exception as e:  # noqa: BLE001
            out.append(f"{name}={type(e).__name__}:{str(e)[:120]}")
    print(f"{label:38s} " + " | ".join(out))
    return res


f = base()
run("baseline", f)
import sys
if "clusters" in sys.argv:
    g = f.copy(); g["cl"] = np.repeat(np.arange(N // 10), 10); run("clusters (120)", g, fit_kw={"id": "cl"})
    g = f.copy(); g["cl"] = np.repeat(np.arange(N // 40), 40); run("clusters (30, <40)", g, fit_kw={"id": "cl"})
    g = f.copy(); g["cl"] = np.arange(N); run("clusters of size one", g, fit_kw={"id": "cl"})
    sys.exit()
g = f.copy(); g.index = rng.permutation(np.arange(10_000, 10_000 + N)); run("non-default index", g)
g = f.rename(columns={"W1": "w.1", "W2": "my col"}); run("dotted / spaced names", g)
g = f.copy(); g["W2"] = g["W2"].astype("float32"); run("float32 covariate", g)
g = f.copy(); g["B"] = rng.random(N) < 0.3; run("bool covariate", g)
g = f.copy(); g["C"] = rng.choice(list("abcde"), N); run("string categorical", g)
g = f.copy(); g["C"] = pd.Categorical(rng.choice(list("abcde"), N)); run("pandas categorical", g)
g = f.copy(); g["C"] = pd.array(rng.integers(0, 3, N), dtype="Int64"); run("nullable Int64", g)
g = f.copy(); g["C"] = [f"lvl{i}" for i in rng.integers(0, 1000, N)]; run("1000-level categorical", g)
g = f.copy(); g["K"] = 1.0; run("constant covariate", g)
g = f.copy(); g["W1dup"] = g["W1"]; run("duplicated covariate", g)
g = f.copy(); g["A"] = np.where(g.A == 1, "treated", "control"); run("string treatment labels", g)
g = f.copy(); g["A"] = g.A.astype(bool); run("bool treatment", g)
g = f.copy(); g["A"] = g.A.astype(int); run("int treatment", g)
g = f.copy(); g.loc[g.index[:5], "W2"] = np.nan; run("NaN covariate", g)
g = f.copy(); g["wt"] = rng.exponential(size=N); run("sampling weights", g, fit_kw={"weights": "wt"})
g = f.copy(); g["cl"] = np.repeat(np.arange(N // 10), 10); run("clusters (120)", g, fit_kw={"id": "cl"})
g = f.copy(); g["cl"] = np.repeat(np.arange(N // 40), 40); run("clusters (30, <40)", g, fit_kw={"id": "cl"})
# 1% treated
g = f.copy(); g["A"] = (rng.random(N) < 0.01).astype(float); run("1% treated", g)
# near separation
g = f.copy(); g["A"] = (g.W1 + 0.05 * rng.normal(size=N) > 0).astype(float); run("near separation", g)
# multi-arm
g = f.copy(); g["A"] = rng.integers(0, 3, N).astype(float); run("three arms", g)
g = f.copy(); g["A"] = rng.choice(["x", "y", "z"], N); run("three string arms", g)
# ATT / ATC only
run("att only", f, est_kw={"estimands": ("att",)})
run("atc only", f, est_kw={"estimands": ("atc",)})
run("rr/or binary outcome", f.assign(Y=(f.Y > 0.5).astype(float)), est_kw={"estimands": ("rr", "or"), "q_bounds": None})
# explicit grids
run("curve bounds=[0.02,(0.05,0.9)]", f, curve_kw={"bounds": [0.02, (0.05, 0.9)]})
run("curve bounds=[0.6]", f, curve_kw={"bounds": [0.6]})
run("curve bounds=[0]", f, curve_kw={"bounds": [0.0]})
run("curve bounds=[]", f, curve_kw={"bounds": []})
run("curve bounds=[nan]", f, curve_kw={"bounds": [float("nan")]})
run("curve estimands=['nope']", f, curve_kw={"estimands": ["nope"]})
run("curve mechanism=True", f, curve_kw={"mechanism": True})
# balance options
run("bal draws=0", f, bal_kw={"draws": 0})
run("bal functions W1*W2", f, bal_kw={"functions": {"w12": lambda X: X["W1"] * X["W2"]}})
run("bal functions bad", f, bal_kw={"functions": {"bad": lambda X: X["nope"]}})
run("bal estimand att", f, est_kw={"estimands": ("ate", "att")}, bal_kw={"estimand": "att"})
run("bal threshold=-1", f, bal_kw={"threshold": -1})
run("in-sample (cross_fit=False)", f, est_kw={"cross_fit": False, "q_bounds": None})
# polars
try:
    import polars as pl
    run("polars input", pl.from_pandas(f))
except ImportError:
    print("polars not installed")
try:
    import pyarrow as pa
    run("pyarrow Table", pa.Table.from_pandas(f))
    run("arrow-backed pandas", f.convert_dtypes(dtype_backend="pyarrow"))
except ImportError:
    print("pyarrow not installed")
