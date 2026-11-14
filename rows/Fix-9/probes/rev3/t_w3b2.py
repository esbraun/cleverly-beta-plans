"""W3b under the nearest-secant end rule: slope -1.3 (shipped floor) and -16 (floor 0) on unequal widths."""
import json, numpy as np, rread
e2 = np.array([0, .3, .5, 1.2, 1.4, 2.5, 2.7, 4.0]); vv = np.linspace(0, 4, 4001)
out = {}
for s, floor in ((-1.3, 1e-10), (-16.0, 0.0)):
    pp = np.diff(np.exp(s * e2)) / s; pp = pp / pp.sum()
    true = np.exp(s * vv) * (s / (np.exp(s * 4) - 1))
    for end in ("nearest", "second", "uncorrected"):
        if end == "uncorrected":
            # knots at the bin levels, c = l (zero passes of the correction), nearest end rule
            got = rread.rpoly(np.repeat(pp[None], vv.size, 0), e2, vv, np.ones(7, bool), end="nearest", floor=floor, iters=0)
            out[f"s{s}_uncorrected"] = float(np.max(np.abs(got / true - 1)))
            continue
        K = rread.knots(pp[None], e2, np.ones(7, bool), end=end, floor=floor, tol=1e-14, iters=5000)
        got = rread.rpoly(np.repeat(pp[None], vv.size, 0), e2, vv, np.ones(7, bool), end=end, floor=floor, tol=1e-14, iters=5000)
        out[f"s{s}_{end}"] = dict(passes=int(K["passes"]), maxrel=float(np.max(np.abs(got / true - 1))))
        K4 = rread.knots(pp[None], e2, np.ones(7, bool), end=end, floor=floor, iters=4)
        got4 = rread.rpoly(np.repeat(pp[None], vv.size, 0), e2, vv, np.ones(7, bool), end=end, floor=floor, iters=4)
        out[f"s{s}_{end}_4pass"] = float(np.max(np.abs(got4 / true - 1)))
print(json.dumps(out))
