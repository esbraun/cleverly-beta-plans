"""X164 p08: the coverage gaps of findings review 1 (invariances, memory guard, witnesses, C3
edges, global state, Markov order, LongPanel with Repeated).  Each line prints the case and
PASS/FAIL/INFO with what the library did.
"""
from __future__ import annotations

import random
import sys
import warnings

import numpy as np
import pandas as pd
import sklearn
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import Repeated
from cleverly.datasets import make_longitudinal_repeated
from cleverly.longitudinal import LTMLE, SDR

Y = ["Y1", "Y2", "Y3"]
ROLES = dict(treatment=["A1", "A2", "A3"], baseline=["W"], time_varying=[[], ["L2"], ["L3"]],
             censoring=["C1", "C2", "C3"])
REG = {"always": 1, "never": 0}
frame, _ = make_longitudinal_repeated(n=1500, seed=7)


def learners(outcome=None):
    return dict(outcome_learner=outcome or LogisticRegression(max_iter=1000),
                pseudo_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=1000),
                censoring_learner=LogisticRegression(max_iter=1000))


def fit(df=None, est=SDR, regimens=REG, y=Y, roles=None, reference="never", outcome=None, **kw):
    kw.setdefault("n_folds", 1)
    return est(regimens, reference=reference, **learners(outcome), **kw).fit(
        frame if df is None else df, outcome=Repeated(list(y)), **(roles or ROLES))


def psis(r):
    return np.array([e.psi for _, e in sorted(r.estimates.items())])


def run(name, fn):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            msg = fn()
        except Exception as exc:  # noqa: BLE001
            msg = f"RAISED {type(exc).__name__}: {str(exc)[:240]}"
    kinds = sorted({type(w.message).__name__ for w in caught})
    print(f"[{name}] {msg}" + (f"  warnings={kinds}" if kinds else ""), flush=True)


def same(a, b, tol=1e-10):
    d = float(np.max(np.abs(np.asarray(a) - np.asarray(b))))
    return ("PASS" if d <= tol else "FAIL") + f" max|diff|={d:.2e}"


base = fit()
P0 = psis(base)

# ---- 7. global state: one fit leaves every global untouched
def _globals():
    return (np.random.get_state()[1].tobytes(), random.getstate(), list(warnings.filters),
            np.geterr(), sklearn.get_config(), pd.get_option("mode.copy_on_write"),
            pd.get_option("display.max_columns"), np.get_printoptions())
np.random.seed(11); random.seed(11)
g0 = _globals()
fit(n_folds=5); fit(est=LTMLE, n_folds=5)
run("global state after SDR+LTMLE cross-fit", lambda: "PASS" if _globals() == g0 else
    "FAIL " + str([i for i, (a, b) in enumerate(zip(_globals(), g0)) if a != b]))

# ---- 1. invariances
def _dotted():
    m = {c: f"x.{c} v" for c in frame.columns}
    roles = {k: ([[m[c] for c in v2] for v2 in v] if k == "time_varying" else [m[c] for c in v])
             for k, v in ROLES.items()}
    return same(psis(fit(df=frame.rename(columns=m), roles=roles, y=[m[c] for c in Y])), P0)
run("dotted names with spaces", _dotted)

def _intnames():
    m = {c: i for i, c in enumerate(frame.columns)}
    roles = {k: ([[m[c] for c in v2] for v2 in v] if k == "time_varying" else [m[c] for c in v])
             for k, v in ROLES.items()}
    return same(psis(fit(df=frame.rename(columns=m), roles=roles, y=[m[c] for c in Y])), P0)
run("integer column names", _intnames)

def _intdtype():
    d = frame.copy()
    for c in ["A1", "A2", "A3", "C1", "C2", "C3", "L2", "L3", *Y]:
        if set(pd.unique(d[c].dropna())) <= {0.0, 1.0}:
            d[c] = d[c].astype("Int64")
    return same(psis(fit(df=d)), P0)
run("nullable Int64 dtypes", _intdtype)

def _relabel():
    r = fit(regimens={"treat": 1, "control": 0}, reference="control")
    a = {k.replace("treat", "always").replace("control", "never"): e.psi for k, e in r.estimates.items()}
    return same([a[k] for k in sorted(base.estimates)], P0)
run("arm relabel (names)", _relabel)

def _order():
    d = frame.sample(frac=1.0, random_state=3)
    return same(psis(fit(df=d)), P0, tol=1e-8)
run("row permutation, in sample", _order)

def _dupcov():
    d = frame.copy(); d["W2"] = d["W"]
    return "INFO max|diff|=%.2e" % np.max(np.abs(psis(fit(df=d, roles={**ROLES, "baseline": ["W", "W2"]})) - P0))
run("duplicated baseline covariate", _dupcov)

def _noise():
    d = frame.copy(); d["N1"] = np.random.default_rng(5).standard_normal(len(d))
    return "INFO max|diff|=%.2e" % np.max(np.abs(psis(fit(df=d, roles={**ROLES, "baseline": ["W", "N1"]})) - P0))
run("added noise covariate", _noise)

def _affine():
    d = frame.copy()
    for c in Y:
        d[c] = d[c] * 1.0
    r1 = fit(df=d, outcome=LinearRegression())
    d2 = d.copy()
    for c in Y:
        d2[c] = 3.0 + 2.5 * d2[c]
    r2 = fit(df=d2, outcome=LinearRegression())
    out = []
    for k, e in sorted(r1.estimates.items()):
        f = r2.estimates[k]
        if k.startswith("ey"):
            out.append(abs(f.psi - (3.0 + 2.5 * e.psi)))
        else:
            out.append(abs(f.psi - 2.5 * e.psi))
        out.append(abs(f.std_error - 2.5 * e.std_error))
    return ("PASS" if max(out) < 1e-8 else "FAIL") + f" max|diff|={max(out):.2e} (psi and SE)"
run("outcome affine map, linear outcome learner", _affine)

# ---- 2. memory guard
run("max_memory_bytes=1e12 equals default", lambda: same(psis(fit(max_memory_bytes=10**12)), P0))
run("max_memory_bytes=1000", lambda: str(psis(fit(max_memory_bytes=1000))[:2]))
run("max_memory_bytes=0", lambda: str(psis(fit(max_memory_bytes=0))[:2]))

# ---- 3. witness: earlier Y enters the later horizons' history
def _ywitness():
    d = frame.copy(); obs = d.Y1.notna().to_numpy()
    d.loc[obs, "Y1"] = np.random.default_rng(9).permutation(d.loc[obs, "Y1"].to_numpy())
    r = fit(df=d)
    k = "ey_regimen[always @ t=3]"
    return f"INFO psi t=3 base {base.estimates[k].psi:.5f} vs Y1 permuted {r.estimates[k].psi:.5f}"
run("Y1 permuted (history witness)", _ywitness)

# ---- 8. Markov order on the SDR point estimate
def _markov():
    r1 = fit(markov_order=1); r9 = fit(markov_order=2)
    k = "ey_regimen[always @ t=3]"
    return (f"INFO t=3 psi full {base.estimates[k].psi:.5f}, markov 1 {r1.estimates[k].psi:.5f}, "
            f"markov 2 {r9.estimates[k].psi:.5f}; markov 2 == full: "
            f"{same(psis(r9), P0)}; markov 1 differs: {np.max(np.abs(psis(r1) - P0)) > 1e-6}")
run("markov_order on SDR", _markov)

# ---- 4. C3 edges
def _rare():
    d = frame.copy(); rng = np.random.default_rng(1)
    obs = d.A1.notna().to_numpy()
    d.loc[obs, "A1"] = (rng.uniform(size=obs.sum()) < 0.01).astype(float)
    r = fit(df=d)
    return {k: (round(e.psi, 3), e.support.label) for k, e in r.estimates.items() if "t=3" in k}
run("1% treated at node 1", _rare)

def _constL():
    d = frame.copy(); d.loc[d.L2.notna(), "L2"] = 0.0
    return str(psis(fit(df=d))[:2])
run("constant time-varying L2", _constL)

def _dupL():
    d = frame.copy(); d["L2b"] = d["L2"]
    return str(psis(fit(df=d, roles={**ROLES, "time_varying": [[], ["L2", "L2b"], ["L3"]]}))[:2])
run("duplicated time-varying L2", _dupL)

def _pdna():
    d = frame.copy(); d["L2"] = d["L2"].astype("Float64")
    d.loc[d.index[d.L2.notna().to_numpy()][0], "L2"] = pd.NA
    return str(psis(fit(df=d))[:2])
run("pd.NA in observed L2", _pdna)

def _consty():
    d = frame.copy(); d.loc[d.Y2.notna(), "Y2"] = 0.0
    r = fit(df=d)
    return {k: round(e.psi, 4) for k, e in r.estimates.items() if "t=2" in k}
run("constant Y2 (all zero where observed)", _consty)

def _consty3():
    d = frame.copy(); d.loc[d.Y3.notna(), "Y3"] = 1.0
    r = fit(df=d)
    return {k: (round(e.psi, 4), round(e.std_error, 4)) for k, e in r.estimates.items() if "t=3" in k}
run("constant final horizon Y3 = 1", _consty3)

def _w(vals):
    d = frame.copy(); d["wt"] = vals
    return {k: round(e.psi, 4) for k, e in fit(df=d, roles={**ROLES, "weights": "wt"}).estimates.items() if "t=3" in k}
wv = np.ones(len(frame)); wv[:100] = 0.0
run("weights with 100 zeros", lambda: _w(wv))
wv = np.ones(len(frame)); wv[0] = -1.0
run("a negative weight", lambda: _w(wv))
wv = np.ones(len(frame)); wv[0] = 1e6
run("one weight 1e6", lambda: _w(wv))
wv = np.ones(len(frame)) * 7.0
run("constant weight 7 equals unweighted", lambda: same(
    [v for _, v in sorted(_w(wv).items())],
    [round(e.psi, 4) for k, e in sorted(base.estimates.items()) if "t=3" in k], tol=1e-4))

def _size1():
    d = frame.copy(); d["cid"] = np.arange(len(d))
    r = fit(df=d, roles={**ROLES, "id": "cid"})
    se = max(abs(r.estimates[k].std_error - e.std_error) for k, e in base.estimates.items())
    return f"psi {same(psis(r), P0)}; max |SE diff| {se:.2e}"
run("size-one clusters", _size1)

def _pn():
    d = frame.head(60).copy(); rng = np.random.default_rng(2)
    extra = [f"Z{j}" for j in range(80)]
    for c in extra:
        d[c] = rng.standard_normal(len(d))
    return str(psis(fit(df=d, roles={**ROLES, "baseline": ["W", *extra]}))[:2])
run("p > n (80 baseline columns, n = 60)", _pn)

def _bigcat():
    d = frame.copy(); d["G"] = pd.Categorical(np.random.default_rng(4).integers(0, 1000, len(d)).astype(str))
    return str(psis(fit(df=d, roles={**ROLES, "baseline": ["W", "G"]}))[:2])
run("1,000-level categorical baseline", _bigcat)

def _heldout():
    d = frame.copy(); g = np.array(["a"] * len(d), dtype=object); g[0] = "z"
    d["G"] = pd.Categorical(g)
    return str(psis(fit(df=d, roles={**ROLES, "baseline": ["W", "G"]}, n_folds=5))[:2])
run("category on one row only, cross-fit", _heldout)

# ---- 8. LongPanel with Repeated
def _longpanel():
    from cleverly import LongPanel
    rows = []
    for i, r in frame.iterrows():
        for t in (1, 2, 3):
            if t > 1 and r[f"C{t-1}"] == 0:
                break
            rows.append(dict(unit=i, time=t, W=r.W, L=r.get(f"L{t}", np.nan) if t > 1 else 0.0,
                             A=r[f"A{t}"], C=r[f"C{t}"], Y=r[f"Y{t}"]))
    long = pd.DataFrame(rows)
    return repr(LongPanel(unit="unit", time="time", treatment="A", baseline=["W"],
                          time_varying=["L"], censoring="C", outcome=Repeated("Y")))[:200]
run("LongPanel(outcome=Repeated('Y'))", _longpanel)
