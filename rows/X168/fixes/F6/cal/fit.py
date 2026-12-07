"""X168-F6: fit the pooled constants from grid.py's records. Usage: fit.py RECORDS.jsonl (check cells: n 50,000, separable, eliminate)

Model (plan rev 3): one pooled phase with ``k`` stacks over ``T_pool`` nodes and a design of
``width`` columns peaks at

    c0 + 8 n (c_stack * T_pool * (width + 1) * (k + 1) + c_rows * T_pool * (k + 6))

bytes (traced). The node-wise constants stay as shipped. As J2d's ``fit.py``: a linear program
that minimises the summed prediction over peak, subject to prediction >= traced peak for every
pooled phase of every fitted cell, constants >= 0. Then, per cell, the whole call with the max
form ``max(draw, pooled)`` (one repeat, one worker, band off as the cells ran) against the cell's
traced peak: MARGIN x prediction / peak, which J2d bounds by 3.5.
"""
import json, sys

import numpy as np
from scipy.optimize import linprog

from cleverly.longitudinal import _memory_guard as G

LEVELS = 2


def phases(row):
    """(k, T_pool, phase peak) for each pooled phase of a cell."""
    case, counts = row["case"], row["counts"]
    out = []
    for p in row["phases"]:
        if p["phase"] == "hazards":
            k = LEVELS + 1
        elif case["est"] == "hz":
            k = case["R"] + LEVELS + 1
        else:
            k = case["R"] + 1
        out.append((k, counts["n_times"], p["peak"]))
    return out


def features(n, width, k, t_pool):
    return np.array([1.0, 8.0 * n * t_pool * (width + 1) * (k + 1), 8.0 * n * t_pool * (k + 6)])


def load(path):
    return [json.loads(line) for line in open(path) if line.strip()]


def is_check(r):
    c = r["case"]
    return c["n"] == 50000 or c["separable"] or c["eliminate"]


all_rows = load(sys.argv[1])
fit_rows = [r for r in all_rows if r["counts"] and not r["error"] and not is_check(r)]
check_rows = [r for r in all_rows if is_check(r)]
X, y = [], []
for r in fit_rows:
    c = r["counts"]
    for k, t_pool, peak in phases(r):
        X.append(features(c["n"], c["width"], k, t_pool))
        y.append(peak)
X, y = np.array(X), np.array(y)
scale = X.max(axis=0)
res = linprog(c=((X / scale) / y[:, None]).sum(axis=0), A_ub=-(X / scale), b_ub=-y,
              bounds=[(0, None)] * X.shape[1], method="highs")
assert res.success, res.message
const = res.x / scale
print("constants: c0 %.6g bytes, c_stack %.6g, c_rows %.6g (units of 8n per count)" % tuple(const))
print("phase prediction / peak on fitted phases: min %.3f median %.3f max %.3f"
      % tuple(np.percentile(X @ const / y, [0, 50, 100])))


def pooled_bytes(c, row):
    return max(features(c["n"], c["width"], k, t) @ const for k, t, _ in phases(row))


def report(rows, label):
    print(f"\n{label}: est n T P F R J | traced peak MB | node-wise MARGIN*draw/peak | max form MARGIN*pred/peak")
    worst = 0.0
    for r in rows:
        if not r["counts"] or r["error"]:
            print("  skipped", r["case"], r["error"])
            continue
        c, case = r["counts"], r["case"]
        counts = G.FitCounts(**{k: (tuple(v) if isinstance(v, list) else v) for k, v in c.items()})
        draw = G.draw_bytes(counts)
        new = max(draw, pooled_bytes(c, r))
        ratio_old, ratio_new = G.MARGIN * draw / r["peak"], G.MARGIN * new / r["peak"]
        worst = max(worst, ratio_new)
        flag = "" if 1.0 <= ratio_new <= 3.5 else "  <-- outside [1, 3.5]"
        print(f"  {case['est']} {case['n']} {case['T']} {case['P']} {case['F']} {case['R']} {case['J']}"
              f" | {r['peak'] / 1e6:9.1f} | {ratio_old:5.2f} | {ratio_new:5.2f}{flag}")
    return worst


report(fit_rows, "fitted cells")
report(check_rows, "check cells")
json.dump(dict(c0=const[0], c_stack=const[1], c_rows=const[2]), open("pooled-constants.json", "w"), indent=1)
