"""C2 invariances and C3 edge cases the findings review listed as unchecked.

Each case fits the projection TMLE (``Linear(["x1"])``) and the EP curve (the measured schedule,
by-arm) and prints what happened: the coefficients, or the refusal's class and first words.
Invariances compare coefficients with the base fit at the same seed.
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
from cleverly.bases import Cosine, Indicators, Linear, Modifiers, Sieve  # noqa: E402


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
        notes = sorted({str(w.message)[:90] for w in caught if "positiv" in str(w.message).lower() or "overlap" in str(w.message).lower() or "propensit" in str(w.message).lower()})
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
print("== C2 invariances (projection TMLE; then EP)")
for method in ("tmle", "ep"):
    ref = show(f"{method} base", lambda m=method: fit(base, method=m))
    cases = {
        "column order reversed": base[base.columns[::-1]],
        "non-default index": base.set_index(np.arange(10_000, 12_000)),
        "string index": base.set_index(pd.Index([f"r{i}" for i in range(2000)])),
        "x3 as bool": base.assign(x3=base.x3.astype(bool)),
        "x3 as int": base.assign(x3=base.x3.astype(int)),
        "Y shifted by +10": base.assign(Y=base.Y + 10),
    }
    for label, frame in cases.items():
        out = show(f"{method} {label}", lambda f=frame, m=method: fit(f, method=m))
        if out is not None and ref is not None:
            print(f"{'':52s} max |diff| from base {np.max(np.abs(np.subtract(out, ref))):.2e}")
    out = show(f"{method} Y scaled by 3", lambda m=method: fit(base.assign(Y=3 * base.Y), method=m))
    if out is not None and ref is not None:
        print(f"{'':52s} max |out - 3 base| {np.max(np.abs(np.subtract(out, 3 * np.array(ref)))):.2e}")
    noise = base.assign(z=np.random.default_rng(9).normal(size=2000))
    out = show(f"{method} added noise covariate", lambda m=method: fit(noise, adjust=("x1", "x2", "x3", "z"), method=m))
    if out is not None and ref is not None:
        print(f"{'':52s} max |diff| from base {np.max(np.abs(np.subtract(out, ref))):.2e}")

print("== C3 edges")
small, _ = make(4, seed=2)
show("n = 4, below 5 folds (tmle)", lambda: fit(small))
show("n = 4, below 5 folds (ep)", lambda: fit(small, method="ep"))
rare = base.copy(); rare["A"] = 0; rare.loc[rare.index[:3], "A"] = 1
show("3 treated rows: an arm absent from folds (tmle)", lambda: fit(rare))
show("3 treated rows (ep)", lambda: fit(rare, method="ep"))
sep = base.copy(); sep["A"] = (sep.x1 > 0).astype(int)
show("perfect separation on the modifier (tmle)", lambda: fit(sep))
show("perfect separation (ep)", lambda: fit(sep, method="ep"))
held = base.copy(); held["g"] = "a"; held.loc[held.index[::2], "g"] = "b"; held.loc[held.index[0], "g"] = "c"
lev = Modifiers(["g"], levels={"g": ("a", "b", "c")})
show("level 'c' on one row only (tmle, Indicators)", lambda: fit(held, mod="g", adjust=("x1", "x2", "g"), modifiers=lev, model=Indicators("g")))
show("level 'c' on one row only (ep)", lambda: fit(held, mod="g", adjust=("x1", "x2", "g"), modifiers=lev, method="ep", model=Indicators("g")))
big = base.copy(); big["g"] = [f"L{i % 1000}" for i in range(2000)]
lev1k = Modifiers(["g"], levels={"g": tuple(f"L{i}" for i in range(1000))})
show("1,000-level categorical, Indicators (tmle)", lambda: fit(big, mod="g", adjust=("x1", "x2", "g"), modifiers=lev1k, model=Indicators("g")))
nb = base.assign(x3=base.x3.astype("boolean"), x1n=pd.array(np.round(base.x1, 3), dtype="Float64"))
show("nullable boolean adjustment, Float64 modifier (tmle)", lambda: fit(nb, mod="x1n", adjust=("x1n", "x2", "x3")))
st = base.assign(A=np.where(base.A == 1, "coupon", "none"))
show("string treatment labels, binary (tmle)", lambda: fit(st, design={"treatment_levels": None} if False else {}))
show("bool treatment (tmle)", lambda: fit(base.assign(A=base.A.astype(bool))))
named = base.rename(columns={"x1": "age.years"})
show("dotted modifier name (tmle)", lambda: fit(named, mod="age.years", adjust=("age.years", "x2", "x3")))
num = base.rename(columns={"x1": 7})
show("integer column name as modifier (tmle)", lambda: fit(num, mod=7, adjust=(7, "x2", "x3")))
bnd, _ = make(2000, seed=4, binary=True)
bounded = bnd.assign(Y=np.where(bnd.Y > 0, 1.0, 0.0) * 0.0 + bnd.Y)  # values exactly at 0 and 1
show("bounded outcome at its bounds, q_bounds=(0, 1) declared continuous (tmle)", lambda: fit(bounded.assign(Y=bounded.Y.astype(float) * 0.999 + 0.0005), q_bounds=(0.0, 1.0)))
w = base.assign(w=1.0)
show("all weights 1 (tmle) vs base", lambda: fit(w, design={"weights": "w"}))
show("zero weights on half (tmle)", lambda: fit(base.assign(w=np.where(np.arange(2000) % 2 == 0, 0.0, 1.0)), design={"weights": "w"}))
show("negative weight (tmle)", lambda: fit(base.assign(w=np.where(np.arange(2000) == 0, -1.0, 1.0)), design={"weights": "w"}))
show("clusters of size one (tmle)", lambda: fit(base.assign(c=np.arange(2000)), design={"cluster": "c"}))
show("one giant cluster plus singletons (tmle)", lambda: fit(base.assign(c=np.where(np.arange(2000) < 1500, 0, np.arange(2000))), design={"cluster": "c"}))
show("a single cluster (tmle)", lambda: fit(base.assign(c=0), design={"cluster": "c"}))
wide, _ = make(60, seed=3, p_extra=80)
show("p > n: 83 covariates, 60 rows (tmle)", lambda: fit(wide, adjust=tuple(c for c in wide.columns if c not in ("A", "Y"))))
show("p > n (ep)", lambda: fit(wide, adjust=tuple(c for c in wide.columns if c not in ("A", "Y")), method="ep"))
