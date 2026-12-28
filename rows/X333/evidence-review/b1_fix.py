"""B1: the shift of the alternation read on the linear predictor phi'beta instead of on beta. Prints both rules at each coding."""
import inspect, textwrap
import b1
from checklib import *
import sys, cleverly.estimators.targeting as tg
src = inspect.getsource(tg.solve_with_projection)
tm = sys.modules[TMLE._project_targeting.__module__] if hasattr(TMLE, "_project_targeting") else sys.modules[TMLE._solve_by_fold.__globals__["__name__"]]
old = "shift = float(np.max(np.abs(solved - beta))) / (1.0 + float(np.max(np.abs(beta))))"
assert src.count(old) == 1
ns = tg.__dict__.copy()
exec("from __future__ import annotations\n" + src.replace(old, "phi = contrast.design[w > 0]; shift = float(np.max(np.abs(phi @ (solved - beta)))) / (1.0 + float(np.max(np.abs(phi @ beta))))"), ns)
shipped = tg.solve_with_projection
for empty, scheme in ((True, "fold"), (True, "pooled"), (False, "pooled")):
    for name, fn in (("shipped", shipped), ("predictor", ns["solve_with_projection"])):
        tm.solve_with_projection = fn
        calls = []; out = []
        if name != "shipped":
            tm.solve_with_projection = lambda *a, **k: (calls.append(1), fn(*a, **k))[1]
        for hi in (1., 5e4, 2.5e5):
            x = b1.run(1, empty, scheme, hi); out.append(x)
        assert calls or name == "shipped"
        print("empty" if empty else "full", scheme, name, *("%.12f" % x[0] for x in out), "diff/se %.0e %.0e" % tuple((x[0] - out[0][0]) / x[1] for x in out[1:]), "outer rounds", [x[3] for x in out], flush=True)
