"""How often a saturated GLM has an MLE on a law-S-like panel (X41 plan 5.1).

T = 3, binary W, L1, L2, L3, binary A1, A3, three-arm A2 (each arm at least 0.15), retention
about 0.9 per node, binary Y. A saturated binary or multinomial GLM on a node has a finite MLE
only when every design cell that occurs among the fit rows holds every outcome level, and a
prediction at an at-risk row needs that row's cell among the fit rows. The script counts
replicates at which some node fails either condition.
"""

from __future__ import annotations

import sys

import numpy as np


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def draw(n, rng):
    W = rng.binomial(1, 0.5, n)
    L1 = rng.binomial(1, expit(-0.2 + 0.5 * W))
    A1 = rng.binomial(1, expit(-0.3 + 0.6 * L1 + 0.3 * W))
    C1 = rng.binomial(1, expit(2.2 - 0.3 * A1 + 0.2 * L1))
    L2 = rng.binomial(1, expit(-0.3 + 0.6 * L1 + 0.5 * A1))
    base = np.column_stack([np.zeros(n), 0.4 * L2 - 0.2 * A1, -0.3 * L2 + 0.3 * W])
    p = np.exp(base) / np.exp(base).sum(1, keepdims=True)
    p = 0.15 + 0.55 * p  # every arm at least 0.15
    A2 = np.array([rng.choice(3, p=row) for row in p])
    C2 = rng.binomial(1, expit(2.2 + 0.2 * L2 - 0.2 * (A2 == 2)))
    L3 = rng.binomial(1, expit(-0.4 + 0.7 * L2 + 0.3 * (A2 == 1)))
    A3 = rng.binomial(1, expit(-0.2 + 0.6 * L3 + 0.3 * A1))
    C3 = rng.binomial(1, expit(2.2 + 0.2 * L3 - 0.2 * A3))
    Y = rng.binomial(1, expit(-0.6 + 0.4 * W + 0.5 * L3 + 0.4 * A3 + 0.3 * (A2 == 1)))
    u1 = C1 == 1
    u2 = u1 & (C2 == 1)
    u3 = u2 & (C3 == 1)
    return dict(W=W, L1=L1, A1=A1, L2=L2, A2=A2, L3=L3, A3=A3, Y=Y, u1=u1, u2=u2, u3=u3)


def cell_key(columns):
    key = np.zeros(columns[0].size, dtype=np.int64)
    for col in columns:
        key = key * 4 + col.astype(np.int64)
    return key


def node_ok(design_cols, target, fit_rows, predict_rows, levels):
    """Saturated MLE exists on fit rows and covers every prediction row's cell."""
    key = cell_key(design_cols)
    fit_keys = key[fit_rows]
    for cell in np.unique(fit_keys):
        values = np.unique(target[fit_rows][fit_keys == cell])
        if values.size < levels:
            return False
    return bool(np.all(np.isin(key[predict_rows], fit_keys)))


def replicate(n, rng):
    d = draw(n, rng)
    ok = {}
    one = np.ones(n, dtype=bool)
    # mechanisms, fitted on the rows at risk before each node
    ok["g1"] = node_ok([d["W"], d["L1"]], d["A1"], one, one, 2)
    ok["c1"] = node_ok([d["W"], d["L1"], d["A1"]], d["u1"], one, one, 2)
    ok["g2"] = node_ok([d["W"], d["L1"], d["A1"], d["L2"]], d["A2"], d["u1"], d["u1"], 3)
    ok["c2"] = node_ok([d["W"], d["L1"], d["A1"], d["L2"], d["A2"]], d["u2"], d["u1"], d["u1"], 2)
    ok["g3"] = node_ok(
        [d["W"], d["L1"], d["A1"], d["L2"], d["A2"], d["L3"]], d["A3"], d["u2"], d["u2"], 2
    )
    ok["c3"] = node_ok(
        [d["W"], d["L1"], d["A1"], d["L2"], d["A2"], d["L3"], d["A3"]], d["u3"], d["u2"], d["u2"], 2
    )
    # ICE outcome regression at node 3 for the static plan (1, 0, 1): followers, binary Y,
    # design (W, L1, L2, L3); predict at rows at risk at node 3 (followed through 2).
    f2 = d["u2"] & (d["A1"] == 1) & (d["A2"] == 0)
    f3 = f2 & (d["A3"] == 1) & d["u3"]
    ok["Q3_static"] = node_ok([d["W"], d["L1"], d["L2"], d["L3"]], d["Y"], f3, f2, 2)
    ok["n_followers_static"] = int(f3.sum())
    return ok


if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    for n in (500, 1000, 2000):
        rng = np.random.default_rng(n)
        fails = {}
        followers = []
        for _ in range(reps):
            ok = replicate(n, rng)
            followers.append(ok.pop("n_followers_static"))
            for k, v in ok.items():
                fails[k] = fails.get(k, 0) + (not v)
        print(f"n={n} reps={reps} median static followers at node 3 = {int(np.median(followers))}")
        print("  share of replicates where the saturated node has no MLE or misses a cell:")
        print("  " + ", ".join(f"{k} {v / reps:.2f}" for k, v in fails.items()))
