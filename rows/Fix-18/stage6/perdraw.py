"""Per-draw summaries of the saved held-out predictions (the .npz files are not committed).
usage: python perdraw.py OUT.csv NPZ...   Columns: law, n, replicate, arm, ratio MSE, relative MSE
E_n[(rhat - r)^2] / E_n[r^2], plug-in Q, one-step Q with S = 1, largest fitted ratio, largest true."""
import sys
import numpy as np
from scipy.optimize import minimize

BASE = ["hist_gradient_boosting", "random_forest", "lasso", "dso_c1", "dso_c100"]


def odds(p):
    p = np.clip(p, 1e-9, 1 - 1e-12)
    return p / (1 - p)


def simplex(loss, k):
    res = minimize(loss, np.full(k, 1 / k), method="SLSQP", bounds=[(0, 1)] * k,
                   constraints=({"type": "eq", "fun": lambda v: v.sum() - 1},))
    v = np.clip(res.x, 0, None)
    return v / v.sum()


rows = ["law,n,replicate,arm,ratio_mse,relative_mse,q_plugin,q_one_step,fitted_max,true_max"]
for path in sorted(sys.argv[2:]):
    d = np.load(path)
    names, po, pp, t = list(d["names"]), d["p_obs"], d["p_pol"], d["truth"]
    law, n, rep = path.split("/")[-1][:-4].split("_")[-3:]
    y = np.r_[np.zeros(len(t)), np.ones(len(t))]

    def ll(q):
        q = np.clip(q, 1e-9, 1 - 1e-9)
        return -np.mean(y * np.log(q) + (1 - y) * np.log(1 - q))

    arms = {"b28b848 stack": BASE}
    for s in names:
        if s.startswith("sieve") or s.startswith("gb_"):
            arms[f"stack + {s}"] = BASE + [s]
            arms[f"{s} alone"] = [s]
    e = np.mean(t**2)
    for arm, members in arms.items():
        cols = [names.index(m) for m in members]
        stacked = np.vstack([po[:, cols], pp[:, cols]])
        w = simplex(lambda v: ll(stacked @ v), len(cols)) if len(cols) > 1 else np.ones(1)
        ro, rp = odds(po[:, cols] @ w), odds(pp[:, cols] @ w)
        mse = np.mean((ro - t) ** 2)
        rows.append(f"{law},{n},{rep},{arm},{mse:.5f},{mse / e:.5f},{np.mean(ro**2) / e:.4f},"
                    f"{(2 * np.mean(rp) - np.mean(ro**2)) / e:.4f},{ro.max():.2f},{t.max():.2f}")
open(sys.argv[1], "w").write("\n".join(rows) + "\n")
