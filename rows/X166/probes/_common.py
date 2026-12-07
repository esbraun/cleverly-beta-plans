"""Shared helpers for the X166 probes."""
import warnings
import numpy as np
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import SequentialGComputation, SequentialIPW, ParametricGFormula

COLS = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
REG = {"always": 1, "never": 0}


def frame(n=2000, seed=0):
    return make_longitudinal(n=n, seed=seed)


def make(kind, **kw):
    if kind == "gcomp":
        return SequentialGComputation(REG, reference="never", **kw)
    if kind == "ipw":
        return SequentialIPW(REG, reference="never", **kw)
    kw.setdefault("covariate_types", {"L2": "normal"})
    kw.setdefault("random_state", 0)
    return ParametricGFormula(REG, reference="never", **kw)


def fit(kind, data, cols=None, est_kw=None, **fit_kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return make(kind, **(est_kw or {})).fit(data, **(cols or COLS), **fit_kw)


def vals(result):
    f = result.to_frame()
    if not hasattr(f, "iloc"):
        f = f.to_pandas()
    return f[["psi", "std_err"]].to_numpy(dtype=float)


def attempt(label, thunk):
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            out = thunk()
        return out, [type(x.message).__name__ for x in w]
    except Exception as e:  # noqa: BLE001
        print(f"  {label}: {type(e).__module__}.{type(e).__name__}: {str(e)[:260]}")
        return e, []
