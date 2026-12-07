"""X156 p03: exact invariances and path agreement (C2) for a point MTP fit, both ratio routes.

In-sample fits (cross_fit=False) with deterministic logistic learners for the invariances, so the
estimate must not move under row order, column names, a non-default index or a float32 dose.
Path agreement under cross-fitting: n_jobs 1 vs 2, keep_learners True vs False, a small
max_memory_bytes, the same random_state twice, save/load, summary vs to_frame.

Run: python -I p03_invariance_paths.py
"""

import sys, os, warnings, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import _law as L
import cleverly
from cleverly import CausalStudy, PointTreatment, ModifiedTreatmentPolicyEffect as MTPE
from cleverly.interventions import Shift, Scale

POL = MTPE([Shift(0.0, cap=None), Shift(0.5, cap=1.5, name="up"), Scale(1.2, cap=2.0, name="x1.2")])
f = L.draw(1500, 11)


def fit(frame, design, route, **kw):
    extra = {} if route == "classifier" else {"ratio": "density", "density_bins": 20}
    return CausalStudy(frame, design=design).estimate(POL, **L.learners(), random_state=4, **extra, **kw)


def vec(r):
    fr = r.to_frame().sort_values("estimand")
    return fr[["psi", "std_err"]].to_numpy()


for route in ("classifier", "density"):
    print(f"== route {route}")
    base = vec(fit(f, L.design(), route, cross_fit=False))
    perm = f.sample(frac=1.0, random_state=3)
    cases = {
        "row order": (perm, L.design()),
        "non-default index": (f.set_axis(np.arange(len(f)) * 7 + 100), L.design()),
        "dotted names": (f.rename(columns={"W1": "w.1", "W2": "w 2", "A": "a.dose", "Y": "y.out"}),
                         PointTreatment(outcome="y.out", treatment="a.dose", adjustment=["w.1", "w 2"], treatment_kind="continuous")),
        "column order": (f[["Y", "A", "W2", "W1"]], PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"], treatment_kind="continuous")),
        "float32 dose": (f.assign(A=f.A.astype("float32").astype("float64")), L.design()),
    }
    for name, (frame, design) in cases.items():
        try:
            d = np.max(np.abs(vec(fit(frame, design, route, cross_fit=False)) - base))
            print(f"   {name}: max |diff| = {d:.3g}")
        except Exception as e:
            print(f"   {name}: {type(e).__name__}: {str(e)[:200]}")
    r1 = fit(f, L.design(), route)
    cf = vec(r1)
    for name, kw in {"same seed": {}, "n_jobs=2": {"n_jobs": 2}, "keep_learners": {"keep_learners": True},
                     "max_memory_bytes=50MB": {"max_memory_bytes": 50_000_000}}.items():
        try:
            d = np.max(np.abs(vec(fit(f, L.design(), route, **kw)) - cf))
            print(f"   {name}: max |diff| = {d:.3g}")
        except Exception as e:
            print(f"   {name}: {type(e).__name__}: {str(e)[:200]}")
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "r.cleverly")
        try:
            r1.save(path)
            r2 = cleverly.load(path)
            print(f"   save/load: max |diff| = {np.max(np.abs(vec(r2) - cf)):.3g}; summary equal: {str(r2.summary()) == str(r1.summary())}")
        except Exception as e:
            print(f"   save/load: {type(e).__name__}: {str(e)[:200]}")
    s = str(r1.summary())
    fr = r1.to_frame()
    import re
    nums = [float(x) for x in re.findall(r"-?\d+\.\d+", s)]
    shown = all(any(abs(v - x) <= 0.5 * 10 ** -len(str(x).split(".")[1]) + 1e-12 for x in nums) for v in fr.psi)
    print(f"   summary shows every to_frame psi at its printed precision: {shown}; rows {list(fr.estimand)}")
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        before = len(plt.get_fignums()); out = r1.plot(); after = len(plt.get_fignums())
        print(f"   plot: {type(out).__name__}; open figures {before}->{after}")
        plt.close("all")
    except Exception as e:
        print(f"   plot: {type(e).__name__}: {str(e)[:200]}")
