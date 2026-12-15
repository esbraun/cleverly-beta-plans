"""P03: adaptive TMLE input edge cases (C3) and declared data refusals (A9, A10, A18).

Small pooled frames (n=400, two covariates), fast learners, form="cv" with 3 folds. Each case
prints ok / the exception class and message head, and the warnings it raised.

    OPENBLAS_NUM_THREADS=1 python p03_atmle_edges.py
"""
import traceback, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly import (AdaptiveTMLEMethod, CausalStudy, CrossFitting, ModelSpec, TrialATE,
                      TrialWithExternalData)


def frame(n=400, seed=0, ext_treated=0.3, binary=False):
    rng = np.random.default_rng(seed)
    s = rng.binomial(1, 0.5, n)
    w1, w2 = rng.normal(size=n), rng.normal(size=n)
    a = np.where(s == 1, rng.binomial(1, 0.5, n), rng.binomial(1, ext_treated, n))
    mu = 1.0 + a + w1 + 0.5 * (1 - s) * (1 + a)
    y = rng.binomial(1, 1 / (1 + np.exp(-(mu - 2)))) if binary else mu + rng.normal(size=n)
    return pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2, "S": s})


def method(**kw):
    out = kw.pop("out", LinearRegression())
    return AdaptiveTMLEMethod(models=ModelSpec(outcome_learner=out,
                                               treatment_learner=LogisticRegression()),
                              cross_fitting=CrossFitting(n_folds=3, learner_folds=3),
                              **kw).with_overrides(random_state=1)


def run(name, f, design_kw=None, pop="trial", meth=None, adjustment=("W1", "W2")):
    design_kw = design_kw or {}
    before = f.copy(deep=True) if hasattr(f, "copy") else f.clone()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            d = TrialWithExternalData(outcome="Y", treatment="A", adjustment=adjustment,
                                      source="S", **design_kw)
            r = CausalStudy(f, design=d).identify(TrialATE(population=pop)).estimate(
                method=meth or method())
            msg = f"ok psi={r.estimate.psi:.4f} se={r.estimate.std_error:.4f}"
        except Exception as e:  # noqa: BLE001
            tb = traceback.extract_tb(e.__traceback__)[-1]
            msg = f"{type(e).__name__}: {str(e)[:160]} @ {tb.filename.split('site-packages/')[-1].split('src/')[-1]}:{tb.lineno}"
    mutated = (not f.equals(before)) if hasattr(f, "copy") else False
    ws = sorted({f"{w.category.__name__}: {str(w.message)[:80]}" for w in caught})
    print(f"[{name}] {msg}{' MUTATED' if mutated else ''}")
    for w in ws:
        print("    warn", w)


base = frame()
run("baseline", base.copy())
run("pooled", base.copy(), pop="pooled")
f = base.copy(); f.loc[(f.S == 1) & (f.A == 1), "Y"] = np.nan; f["R"] = f.Y.notna().astype(int)
run("arm all missing", f, {"missingness": "R"})
f = base.copy(); f["S"] = f["S"].astype(float); f.loc[3, "S"] = np.nan
run("null in source", f)
f = base.copy(); f["S"] = 1
run("no external row", f)
f = base.copy(); f["S"] = 0
run("no trial row", f)
f = base.copy(); f.loc[f.S == 1, "A"] = 1
run("one-arm trial", f)
run("few external treated", frame(ext_treated=0.02))
run("controls only external", frame(ext_treated=0.0))
run("binary outcome", frame(binary=True), meth=method(out=LogisticRegression()))
f = base.copy(); f["S"] = np.where(f.S == 1, "trial", "registry")
run("string source labels", f, {"trial": "trial"})
f = base.copy(); f["S"] = f.S.astype(bool)
run("boolean source", f)
f = base.copy(); f["A"] = np.where(f.A == 1, "treated", "control")
run("string treatment", f)
f = base.copy(); f["C"] = 1.0
run("constant covariate", f, adjustment=("W1", "W2", "C"))
f = base.copy(); f["W3"] = f["W1"]
run("duplicated covariate", f, adjustment=("W1", "W2", "W3"))
f = base.copy(); f["G"] = pd.Categorical(np.random.default_rng(3).choice(list("abcde"), len(f)))
run("categorical covariate", f, adjustment=("W1", "W2", "G"))
f = base.copy(); f.loc[5, "W1"] = np.nan
run("NaN covariate", f)
f = base.copy(); f.loc[5, "W1"] = np.inf
run("inf covariate", f)
f = base.copy(); f.loc[5, "Y"] = np.nan
run("NaN outcome without missingness", f)
f = base.copy(); f.index = f.index * 7 + 3
run("non-default index", f)
f = base.copy(); f["Y"] = 0.0
run("constant outcome", f)
f = base.copy().rename(columns={"W1": "w.1", "W2": 2})
run("dotted and int names", f, adjustment=("w.1", 2))
run("n=12", frame(n=12))
f = base.copy(); f["W1"] = f["W1"].astype("float32"); f["A"] = f["A"].astype("Int64")
run("float32 + Int64", f)
try:
    import polars as pl
    run("polars", pl.from_pandas(base.copy()))
except ImportError:
    print("[polars] not installed")
