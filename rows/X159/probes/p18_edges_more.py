"""X159 p18: C3 edges the second findings review listed: an outcome at its bounds, extreme
weights, and NaN, pd.NA and inf in the treatment, the outcome and the weights.

Projection TMLE (``Linear(["x1"])``) and the EP curve (the measured schedule), with p15's helpers;
each case prints the coefficients or the refusal's class and first words.
"""

from __future__ import annotations

import math
import sys
import warnings

warnings.simplefilter("ignore")
sys.path.insert(0, __file__.rsplit("/", 1)[0])

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402

from _law import make  # noqa: E402
from cleverly import CausalStudy, ConditionalContrast, PointTreatment  # noqa: E402
from cleverly.bases import Cosine, Linear, Modifiers, Sieve  # noqa: E402


def schedule(n: int) -> int:
    return max(1, 3 + math.floor(math.log2(n / 1000) + 1e-9))


def fit(frame, *, mod="x1", adjust=("x1", "x2", "x3"), method="tmle", binary=False,
        modifiers=None, model=None, treatment="A", outcome="Y", **extra):
    modifiers = modifiers or Modifiers([mod], domains={mod: (-1, 1)})
    study = CausalStudy(frame, design=PointTreatment(outcome=outcome, treatment=treatment,
                                                     adjustment=adjust, **extra.pop("design", {})))
    contrast = ConditionalContrast(modifiers, model=(model or Linear([mod])) if method == "tmle" else None)
    kw = dict(outcome_learner=LogisticRegression(max_iter=1000) if binary else LinearRegression(),
              treatment_learner=LogisticRegression(max_iter=1000), outcome_by_arm=True,
              random_state=0, **extra)
    if not binary and "q_bounds" not in kw:
        y = frame[outcome].to_numpy(dtype=float)
        kw["q_bounds"] = (float(np.nanmin(y)) - 1, float(np.nanmax(y)) + 1)
    if method == "ep":
        kw["sieve"] = Sieve(Cosine([mod], 6) if model is None else model, size=schedule)
        return study.identify(contrast).estimate("ep", **kw)
    return study.identify(contrast).estimate(**kw)


def show(label, call):
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            r = call()
        notes = sorted({f"{w.category.__name__}: {str(w.message)[:70]}" for w in caught if w.category.__name__ in ("PositivityWarning", "DataWarning", "ConvergenceWarning")})
        if notes:
            print(f"{'':52s} warned: {notes}")
        if hasattr(r, "estimates"):
            psi = [round(e.psi, 4) for e in r.estimates.values()]
            status = "/".join(sorted({str(e.support) for e in r.estimates.values()}))
            print(f"{label:52s} fit  {status:12s} {psi}")
            return psi
        print(f"{label:52s} fit  {r.status:12s} {np.round(r.predict({'x1': [-0.5, 0.5]}), 3)}")
        return list(r.predict({"x1": [-0.5, 0.5]}))
    except Exception as exc:  # noqa: BLE001
        print(f"{label:52s} {type(exc).__name__}: {str(exc)[:110]}")
        return None


base, _ = make(2000, seed=1)
bnd, _ = make(2000, seed=4, binary=True)
at = bnd.assign(Y=bnd.Y.astype(float))  # values exactly 0.0 and 1.0
for m in ("tmle", "ep"):
    show(f"outcome exactly at q_bounds=(0, 1), float ({m})", lambda m=m: fit(at, q_bounds=(0.0, 1.0), method=m))
cont = base.assign(Y=np.clip(base.Y, -2, 2))
show("continuous outcome touching q_bounds=(-2, 2) (tmle)", lambda: fit(cont, q_bounds=(-2.0, 2.0)))
rng = np.random.default_rng(5)
for label, w in (("weights spanning 1e-6 to 1e6", np.exp(rng.uniform(np.log(1e-6), np.log(1e6), 2000))),
                 ("one row with weight 1e9", np.where(np.arange(2000) == 0, 1e9, 1.0))):
    for m in ("tmle", "ep"):
        show(f"{label} ({m})", lambda w=w, m=m: fit(base.assign(w=w), design={"weights": "w"}, method=m))
for col in ("A", "Y", "w"):
    for bad_label, bad in (("NaN", np.nan), ("inf", np.inf), ("pd.NA", pd.NA)):
        f = base.assign(w=1.0)
        f[col] = f[col].astype("Float64") if bad is pd.NA else f[col].astype(float)
        f.loc[f.index[5], col] = bad
        design = {"weights": "w"} if col == "w" else {}
        show(f"{bad_label} in {col} (tmle)", lambda f=f, d=design: fit(f, design=d))
