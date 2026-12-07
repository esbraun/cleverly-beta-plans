"""Spot check for p14: the drawn simultaneous band of time_to_event_ltmle equals result.simultaneous.to_frame()."""
import sys, warnings; sys.path.insert(0, "."); warnings.simplefilter("ignore")
import numpy as np, matplotlib; matplotlib.use("Agg")
from tests.unit import test_plotting_result_matrix as M
import cleverly.plotting as P
r = M.FAMILIES["time_to_event_ltmle"]()
print([a for a in dir(r) if "band" in a.lower() or "simult" in a.lower()])
for a in [a for a in dir(r) if "band" in a.lower()]:
    v = getattr(r, a)
    v = v() if callable(v) else v
    print(a, type(v).__name__); print(v.to_string()[:1500] if hasattr(v, "to_string") else str(v)[:800])
fig = P.curve(r)
for ln in fig.axes[0].get_lines():
    if ln.get_gid() == "cleverly-band": print("band line", np.round(ln.get_ydata(), 6).tolist())
for c in fig.axes[0].collections:
    if c.get_gid() == "cleverly-band":
        v = c.get_paths()[0].vertices; print("band ribbon y range", np.round(np.unique(v[:, 1]), 6).tolist()[:12])
s = r.simultaneous
print(type(s).__name__, [a for a in dir(s) if not a.startswith("_")][:30])
try:
    print(s.to_frame().to_string()[:2000])
except Exception as e:
    print("no to_frame", e); print(s)
