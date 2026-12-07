"""Assessment surface of DoseResponseResult: diagnostics, validate, assess, sensitivity, replayability, plot, open figures, globals."""
import warnings, time, numpy as np
warnings.simplefilter("ignore")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from common import law, est
f = law(1500, 3)
np.random.seed(123); st0 = np.random.get_state()[1][:3].copy(); rc0 = dict(matplotlib.rcParams); filt0 = list(warnings.filters)
r = est().fit(f, outcome="Y", treatment="A", covariates=["W1","W2"])
print("global RNG untouched", (np.random.get_state()[1][:3] == st0).all(), "rcParams same", dict(matplotlib.rcParams) == rc0, "filters same", warnings.filters == filt0)
d = r.diagnostics
for name in [x for x in dir(d) if not x.startswith("_")]:
    try:
        obj = getattr(d, name); out = obj() if callable(obj) else obj
        print("diag", name, "->", type(out).__name__, str(out)[:160].replace("\n", " | "))
    except Exception as x: print("diag", name, "->", type(x).__name__, str(x)[:200])
for m in ("validate", "assess"):
    t = time.time()
    try: out = getattr(r, m)(); print(m, type(out).__name__, f"{time.time()-t:.1f}s", str(out)[:600].replace("\n", " | "))
    except Exception as x: print(m, type(x).__name__, str(x)[:300])
for m in ("sensitivity", "replayability"):
    try:
        s = getattr(r, m); print(m, type(s).__name__, [x for x in dir(s) if not x.startswith("_")][:20])
    except Exception as x: print(m, type(x).__name__, str(x)[:300])
s = r.sensitivity
for name in [x for x in dir(s) if not x.startswith("_")]:
    try:
        obj = getattr(s, name)
        out = obj("dose_response[h=0.8,a=2.5]") if callable(obj) else obj
        print("sens", name, "->", type(out).__name__, str(out)[:150].replace("\n", " | "))
    except Exception as x: print("sens", name, "->", type(x).__name__, getattr(x, "reason", None), str(x)[:180])
try:
    rep = r.replayability; print("replay", rep if not callable(rep) else rep())
except Exception as x: print("replay", type(x).__name__, str(x)[:200])
from cleverly import plotting
n0 = len(plt.get_fignums()); t = time.time()
for fn in ("curve", "forest"):
    try:
        fig = getattr(plotting, fn)(r); print("plot", fn, type(fig).__name__, f"{time.time()-t:.2f}s", "open figs added", len(plt.get_fignums()) - n0)
    except Exception as x: print("plot", fn, type(x).__name__, str(x)[:200])
try:
    print("refute", r.refute())
except Exception as x: print("refute", type(x).__name__, str(x)[:200])
print("band to_frame", r.band.to_frame().head(2).to_string()[:400])
print("band summary", str(r.band.summary())[:400])
