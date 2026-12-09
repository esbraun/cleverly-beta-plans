"""X162 p03: invariances and input types (C2 invariances, C3 types).

Run from the cleverly-tmle root: ``python -I <plans>/rows/X162/probes/p03_invariance.py``.
Exact checks run in sample (one fold, so no split depends on row order) with deterministic GLM
learners; tolerance 1e-7 (lbfgs). Labels/dtypes/backends are compared against the baseline fit.
"""

from __future__ import annotations

import sys
import traceback
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import CausalStudy, InterventionalMediation, MediatedTreatment, NaturalMediation

warnings.simplefilter("ignore")


def frame(n: int = 1500, seed: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    w1, w2 = rng.normal(size=n), rng.normal(size=n)
    a = rng.binomial(1, expit(0.4 * w1 - 0.3 * w2))
    z = rng.binomial(1, expit(-0.4 + a + 0.5 * w1))
    m1 = 0.5 * a + 0.6 * z + 0.3 * w1 + rng.normal(size=n)
    m2 = rng.binomial(1, expit(-0.2 + 0.7 * a + 0.3 * z))
    y = rng.binomial(1, expit(-0.8 + 0.5 * a + 0.4 * z + 0.5 * m1 + 0.4 * m2 + 0.3 * w2))
    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Z": z, "M1": m1, "M2": m2, "Y": y})


def L(**kw):
    out = dict(outcome_learner=LogisticRegression(tol=1e-10, max_iter=5000),
               treatment_learner=LogisticRegression(tol=1e-10, max_iter=5000),
               intermediate_learner=LogisticRegression(tol=1e-10, max_iter=5000),
               pseudo_learner=LinearRegression(), random_state=0, cross_fit=False)
    out.update(kw)
    return out


def design(**kw):
    base = dict(outcome="Y", treatment="A", mediators=("M1", "M2"), adjustment=("W1", "W2"),
                intermediate_confounder="Z")
    base.update(kw)
    return MediatedTreatment(**base)


def fit(f, d=None, estimand=None, **kw):
    return CausalStudy(f, design=d or design()).estimate(estimand or InterventionalMediation(),
                                                         **L(**kw))


def vec(r, keys=("ide", "iie", "ite")):
    return np.array([r[k].psi for k in keys] + [r[k].std_error for k in keys])


def check(tag, fn, base, tol=1e-7, keys=("ide", "iie", "ite")):
    try:
        r = fn()
        v = vec(r, keys)
        diff = np.max(np.abs(v - base))
        print(f"{'OK ' if diff < tol else 'DIFF'} {tag}: max|diff|={diff:.2e} "
              f"labels={sorted({e.support.label for e in r.values()})}")
        return r
    except Exception as exc:
        tb = traceback.extract_tb(exc.__traceback__)
        where = next((f"{fr.filename.split('site-packages/')[-1]}:{fr.lineno}"
                      for fr in reversed(tb) if "cleverly" in fr.filename), "?")
        print(f"ERR  {tag}: {type(exc).__name__}: {str(exc)[:220]} [{where}]")
        return None


def main() -> None:
    f = frame()
    base_r = fit(f)
    base = vec(base_r)
    print("baseline", np.round(base, 5))
    perm = np.random.default_rng(5).permutation(len(f))
    check("row permutation", lambda: fit(f.iloc[perm]), base)
    check("row permutation, reset index", lambda: fit(f.iloc[perm].reset_index(drop=True)), base)
    check("column order reversed", lambda: fit(f[f.columns[::-1]]), base)
    g = f.copy()
    g.index = np.arange(len(f))[::-1] * 7 + 1000
    check("non-default integer index", lambda: fit(g), base)
    g = f.copy()
    g.index = [f"r{i}" for i in range(len(f))]
    check("string index", lambda: fit(g), base)
    check("mediator order (M2, M1)", lambda: fit(f, design(mediators=("M2", "M1"))), base)
    check("adjustment order (W2, W1)", lambda: fit(f, design(adjustment=("W2", "W1"))), base)
    g = f.assign(A=f["A"].map({0: "ctl", 1: "trt"}))
    check("string treatment labels",
          lambda: fit(g, estimand=InterventionalMediation(treated="trt", control="ctl")), base)
    g = f.assign(A=f["A"].astype(bool))
    check("boolean treatment",
          lambda: fit(g, estimand=InterventionalMediation(treated=True, control=False)), base)
    g = f.assign(A=f["A"] + 1)
    check("treatment coded 1/2",
          lambda: fit(g, estimand=InterventionalMediation(treated=2, control=1)), base)
    g = f.assign(A=f["A"].astype(float))
    check("float treatment, int levels", lambda: fit(g), base)
    g = f.assign(Z=f["Z"].map({0: "no", 1: "yes"}))
    check("string confounder", lambda: fit(g), base)
    g = f.assign(Z=f["Z"].astype(bool))
    check("boolean confounder", lambda: fit(g), base)
    g = f.assign(Z=f["Z"].map({0: "a", 1: "b"}).astype("category"))
    check("categorical confounder", lambda: fit(g), base)
    g = f.assign(M2=f["M2"].astype(bool))
    check("boolean mediator", lambda: fit(g), base)
    g = f.assign(M2=f["M2"].map({0: "lo", 1: "hi"}))
    check("string mediator (2 levels)", lambda: fit(g), base)
    g = f.assign(M2=f["M2"].map({0: "lo", 1: "hi"}).astype("category"))
    check("category mediator (2 levels)", lambda: fit(g), base)
    g = f.assign(Y=f["Y"].astype(bool))
    check("boolean outcome", lambda: fit(g), base)
    g = f.astype({c: "float32" for c in ("W1", "W2", "M1")})
    check("float32 covariates and mediator", lambda: fit(g), base, tol=1e-4)
    g = f.astype({c: "Int64" for c in ("A", "Z", "M2", "Y")})
    check("nullable Int64 columns", lambda: fit(g), base)
    g = f.astype({"A": "boolean", "Z": "boolean"})
    check("nullable boolean A and Z",
          lambda: fit(g, estimand=InterventionalMediation(treated=True, control=False)), base)
    g = f.rename(columns={"W1": "w.1", "M1": "m.1", "Z": "z.conf", "A": "a b", "Y": "y.out"})
    check("dotted and spaced names",
          lambda: fit(g, design(outcome="y.out", treatment="a b", mediators=("m.1", "M2"),
                                adjustment=("w.1", "W2"), intermediate_confounder="z.conf")),
          base)
    g = f.rename(columns={"W1": 1, "W2": 2})
    check("non-string covariate names", lambda: fit(g, design(adjustment=(1, 2))), base)
    try:
        import pyarrow as pa
        import polars as pl
        check("polars frame", lambda: fit(pl.from_pandas(f)), base)
        check("arrow-backed pandas", lambda: fit(f.convert_dtypes(dtype_backend="pyarrow")), base)
        check("pyarrow.Table", lambda: fit(pa.Table.from_pandas(f)), base)
    except ImportError as exc:
        print("skip backends:", exc)
    # treated/control swap: ite(0 vs 1) = -ite(1 vs 0) exactly (same folds, cross-fitted too)
    for cf in (False, True):
        r1 = fit(f, cross_fit=cf)
        r0 = fit(f, estimand=InterventionalMediation(treated=0, control=1), cross_fit=cf)
        print(f"swap cross_fit={cf}: ite10+ite01={r1['ite'].psi + r0['ite'].psi:.2e}, "
              f"se diff={r1['ite'].std_error - r0['ite'].std_error:.2e}")
    # continuous outcome affine map with matching q_bounds: exact equivariance
    rng = np.random.default_rng(3)
    fc = f.assign(Y=expit(rng.normal(size=len(f)) + f["A"] + 0.5 * f["M1"]))
    lc = dict(outcome_learner=LinearRegression(), q_bounds=(0.0, 1.0))
    rc = fit(fc, **lc)
    fs = fc.assign(Y=10 * fc["Y"] + 5)
    rs = fit(fs, **dict(lc, q_bounds=(5.0, 15.0)))
    print("affine outcome: blocks", np.max(np.abs(np.array([rs[k].psi for k in rc]) -
          np.array([10 * rc[k].psi + (5 if k.startswith("ey") else 0) for k in rc]))))
    # duplicated covariate and constant covariate
    check("duplicated covariate", lambda: fit(f.assign(W3=f["W1"]),
                                              design(adjustment=("W1", "W2", "W3"))), base, tol=1e9)
    check("constant covariate", lambda: fit(f.assign(W3=1.0),
                                            design(adjustment=("W1", "W2", "W3"))), base, tol=1e9)
    # Natural without Z: nte vs ATE from TMLE on the same data (asymptotic, printed)
    from cleverly import ATE, PointTreatment
    f0 = f.drop(columns="Z")
    nat = CausalStudy(f0, design=design(intermediate_confounder=None)).estimate(
        NaturalMediation(), **L(cross_fit=True))
    ate = CausalStudy(f0, design=PointTreatment(outcome="Y", treatment="A",
                                                adjustment=("W1", "W2"))).estimate(
        ATE(), outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
        random_state=0)
    a = next(iter(ate.values())) if hasattr(ate, "values") else ate
    print(f"nte={nat['nte'].psi:.4f} (se {nat['nte'].std_error:.4f}) vs ATE "
          f"{a.psi:.4f} (se {a.std_error:.4f}); ATE model omits M, so differs by design")


if __name__ == "__main__":
    sys.exit(main())
