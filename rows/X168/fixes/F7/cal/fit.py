"""X168-F7: fit the drift constants from grid.py's records. Usage: fit.py RECORDS.jsonl

Model (plan rev 3), in bytes:

    retained = c0 + 8 n (ret_w width + ret_T T + ret_wT width T)       live at run_drift entry
    drift    = 8 n (tau (tau + 1) + tau_c tau + view T)                 run_drift's peak above it

Two linear programs as J2d's ``fit.py``: each minimises the summed prediction over its measure
subject to prediction >= measure on every fitted cell, constants >= 0 (the ``tau (tau + 1)``
part is fixed: the packed products). Then every cell's whole-call prediction from the installed
guard with these constants, MARGIN x prediction / traced peak, which J2d bounds by 3.5.
Writes ``constants.json``.
"""
import dataclasses, json, sys

import numpy as np
from scipy.optimize import linprog

from cleverly.longitudinal import _memory_guard as G


def checked(case):
    return case["n"] == 50000 or case["F"] == 1 or case["pooled"] or not case["censoring"]


def lp(X, y, fixed):
    scale = X.max(axis=0)
    scale[scale == 0] = 1.0
    res = linprog(c=((X / scale) / y[:, None]).sum(axis=0), A_ub=-(X / scale), b_ub=-(y - fixed),
                  bounds=[(0, None)] * X.shape[1], method="highs")
    assert res.success, res.message
    return res.x / scale


rows = [json.loads(line) for line in open(sys.argv[1]) if line.strip()]
good = [r for r in rows if r["counts"] and not r["error"] and r["retained"] is not None]
fit_rows = [r for r in good if not checked(r["case"])]
for r in rows:
    if r not in good:
        print("skipped", r["case"], r["error"])

Xr, yr, Xd, yd, fd = [], [], [], [], []
for r in fit_rows:
    c = r["counts"]
    n, T, w, tau = c["n"], c["n_times"], c["width"], c["drift"]
    Xr.append([1.0, 8.0 * n * w, 8.0 * n * T, 8.0 * n * w * T])
    yr.append(r["retained"])
    Xd.append([8.0 * n * tau, 8.0 * n * T])
    yd.append(r["drift_peak"])
    fd.append(8.0 * n * tau * (tau + 1))
Xr, yr, Xd, yd, fd = map(np.array, (Xr, yr, Xd, yd, fd))
ret = lp(Xr, yr, np.zeros_like(yr))
dri = lp(Xd, yd, fd)
const = dict(c0=ret[0], ret_w=ret[1], ret_T=ret[2], ret_wT=ret[3], tau=dri[0], view=dri[1])
print("constants:", {k: float(f"{v:.6g}") for k, v in const.items()})
print("retained prediction / measure: min %.3f median %.3f max %.3f" % tuple(np.percentile(Xr @ ret / yr, [0, 50, 100])))
print("drift prediction / measure:    min %.3f median %.3f max %.3f" % tuple(np.percentile((fd + Xd @ dri) / yd, [0, 50, 100])))
G.DRIFT.update(const)


def report(label, subset):
    print(f"\n{label}: n T width F horizons | traced peak MB | retained+drift MB | draw MB | MARGIN*pred/peak (without drift term)")
    for r in subset:
        c = dict(r["counts"])
        c["horizons"] = tuple(c["horizons"])
        c["pooled"] = tuple(tuple(p) for p in c.get("pooled", ()))
        counts = G.FitCounts(**c)
        pred = G.predict(counts)
        old = G.predict(dataclasses.replace(counts, drift=0))
        ratio, before = pred.predicted / r["peak"], old.predicted / r["peak"]
        flag = "" if 1.0 <= ratio <= 3.5 else "  <-- outside [1, 3.5]"
        case = r["case"]
        print(f"  {case['n']} {case['T']} {c['width']} {case['F']} {case['horizons'] or 'checkpoints'}"
              f"{' pooled' if case['pooled'] else ''}{'' if case['censoring'] else ' uncensored'}"
              f" | {r['peak'] / 1e6:8.1f} | {pred.drift / 1e6:8.1f} | {pred.draw / 1e6:8.1f} | {ratio:5.2f} ({before:5.2f}){flag}")


report("fitted cells", fit_rows)
report("check cells", [r for r in good if checked(r["case"])])
json.dump(const, open("constants.json", "w"), indent=1)
