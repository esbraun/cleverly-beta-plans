"""Rev 3.2 freeze: per-estimator LP on every base, check and pass2 cell (never h*), largest sample per cell.

Run from a cleverly-tmle checkout whose learner constants are the zero placeholders.
Writes analysis/frozen.json.
"""
import glob, json, math, os
from dataclasses import replace
import numpy as np
from scipy.optimize import linprog
from cleverly.longitudinal import _memory_guard as g

HERE = os.path.dirname(os.path.abspath(__file__))
E = os.path.join(HERE, "..", "..")
G = os.path.join(E, "2026-11-26-guard-main"); A = os.path.join(HERE, "..", "out")
GAP = os.environ.get("GAP", "/home/user/cleverly-tmle/tests/diagnostics/x106_j2d_memory/part_d/gap.jsonl")
MARGIN, FLOOR = g.MARGIN, g.LEARNER_RESIDENT_FLOOR


def fc(raw):
    return replace(g.FitCounts(**dict(raw, horizons=tuple(raw["horizons"]))), adaptive_density=True)


def X(c):
    return g.training_rows(c) * c.bins * (c.bins + c.width + 1)


def processes(c):
    j, f = max(1, c.jobs), 0
    if j > 1 and c.folds > 1:
        f = min(j, c.folds)
    if j > 1 and c.bootstrap:
        f = max(f, min(j, c.bootstrap))
    return 1 + f


def key(c):
    return (c.estimator, c.n, c.n_times, c.folds, c.bins, c.width, c.plans, c.repeats, c.bootstrap, c.jobs)


def records(include_final=False):
    traced, rss = {}, {}
    def add(d, c, v, src):
        k = key(c)
        if k not in d or v > d[k][1]:
            d[k] = (c, v, src)
    for line in open(GAP):
        r = json.loads(line); add(traced, fc(r["counts"]), r["peak"], "gap")
    for f in glob.glob(os.path.join(G, "heldout-case-*.jsonl")):
        for line in open(f):
            r = json.loads(line); add(traced, fc(r["counts"]), r["peak"], "heldout-1127")
    for f in glob.glob(os.path.join(G, "rss-?.jsonl")):
        for line in open(f):
            r = json.loads(line); add(rss, fc(r["counts"]), r["rise"], "rss-1126")
    for f in glob.glob(os.path.join(A, "*.json")):
        name = os.path.basename(f)
        if name.startswith("h") != include_final:
            continue
        r = json.load(open(f)); c = fc(r["counts"])
        if r["mode"] == "traced":
            add(traced, c, r["peak"], r["id"])
        else:
            add(rss, c, r["rise"], r["id"])
    return [("traced", c, v, s) for c, v, s in traced.values()] + [("rss", c, v, s) for c, v, s in rss.values()]


def prediction(c, K, a):
    return g.predicted_bytes(c) + MARGIN * processes(c) * (K + a * X(c))


if __name__ == "__main__":
    assert all(v == 0 for v in g.LEARNER_FIXED.values()) and all(v == 0 for v in g.LEARNER_ALLOWANCE.values())
    rows = records()
    frozen = {}
    for est in ("LTMLE", "SDR"):
        Aub, bub, obj = [], [], np.zeros(2)
        for kind, c, v, s in rows:
            if c.estimator != est:
                continue
            fl = MARGIN if kind == "traced" else FLOOR
            m = MARGIN * processes(c); x = np.array([m, m * X(c)])
            Aub.append(-x); bub.append(g.predicted_bytes(c) - fl * v); obj += x / v
        K, a = linprog(obj, A_ub=Aub, b_ub=bub, bounds=[(0, None)] * 2).x
        Kr, ar = math.ceil(K / 1e4) * 1e4, math.ceil(a * 100) / 100
        frozen[est] = dict(lp_fixed=K, lp_slope=a, fixed=Kr, slope=ar)
        print(est, "LP K=%.6g a=%.5f -> shipped K=%.0f a=%.2f" % (K, a, Kr, ar))
    over = []
    for kind, c, v, s in rows:
        f = frozen[c.estimator]; p = prediction(c, f["fixed"], f["slope"]) / v
        fl = MARGIN if kind == "traced" else FLOOR
        assert p >= fl * (1 - 1e-9), (s, p)
        if kind == "traced" and c.jobs == 1:
            over.append((p, s))
        print("  %-6s %-5s %-40s %.3f" % (kind, c.estimator, s, p))
    top = max(over)
    frozen["learner_factor"] = math.ceil(top[0] * 4) / 4
    frozen["largest_traced"] = top
    print("largest traced", top, "-> LEARNER_FACTOR", frozen["learner_factor"])
    json.dump(frozen, open(os.path.join(HERE, "frozen.json"), "w"), indent=1)
