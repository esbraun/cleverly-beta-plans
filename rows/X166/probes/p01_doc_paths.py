"""X166 p01: the documented paths of the three baselines, the study API against the direct class,
labels, and the summary/to_frame/plot surfaces. Run: python p01_doc_paths.py"""
import time, warnings
import numpy as np
import cleverly
from cleverly.datasets import make_longitudinal
from cleverly.learners import GLM
from cleverly.longitudinal import SequentialGComputation, SequentialIPW, ParametricGFormula, gcomp, ipw, gformula

frame, truth = make_longitudinal(n=2000, seed=0)
print("truth:", truth if not hasattr(truth, "__dict__") else {k: v for k, v in vars(truth).items() if not k.startswith("_")})
cols = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
reg = {"always": 1, "never": 0}
out = {}
for name, make in [
    ("gcomp", lambda: SequentialGComputation(reg, reference="never").fit(frame, **cols)),
    ("ipw", lambda: SequentialIPW(reg, reference="never").fit(frame, **cols)),
    ("ipw_ht", lambda: SequentialIPW(reg, reference="never", normalization="horvitz_thompson").fit(frame, **cols)),
    ("gformula", lambda: ParametricGFormula(reg, reference="never", covariate_types={"L2": "normal"}, random_state=0).fit(frame, **cols)),
]:
    t = time.time()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = make()
    f = r.to_frame()
    out[name] = r
    print(f"== {name} {time.time()-t:.2f}s warnings={[type(x.message).__name__ for x in w]}")
    keep = [c for c in ("parameter", "estimate", "std_error", "ci_lower", "ci_upper", "support", "inference_status") if c in f.columns]
    print(f[keep].to_string())
    s = r.summary(); _ = str(s)
    try:
        fig = r.plot(); import matplotlib.pyplot as plt; print("open figs after plot:", len(plt.get_fignums())); plt.close("all")
    except Exception as e:
        print("plot:", type(e).__name__, str(e)[:200])

# one-call forms
for fn, kw in [(gcomp, {}), (ipw, {}), (gformula, {"covariate_types": {"L2": "normal"}, "random_state": 0})]:
    try:
        r = fn(frame, regimens=reg, reference="never", **cols, **kw)
        print(fn.__name__, "one-call ok", np.round(r.to_frame()["estimate"].to_numpy(), 6))
    except Exception as e:
        print(fn.__name__, "one-call:", type(e).__name__, str(e)[:300])

# study API
design = cleverly.Longitudinal(**cols) if hasattr(cleverly, "Longitudinal") else None
print("design:", type(design).__name__ if design else None)
