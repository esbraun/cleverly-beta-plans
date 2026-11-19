"""K2c G2: the whole L1 path call, glmstar arm against the built-in solver (plan rev 3.1).

Binary default grid (penalty 0 included, so the null fits, the KKT check, the polish and ``_mle``
are all inside the timed call), the stage-1 survey law, n = 66,667, unit weights, threads 1.
``penalty_path(..., solver="glmstar")`` against ``penalty_path(...)`` in one process (the glmstar
import is paid before the first pair), PAIRS alternating pairs with the order of each pair from a
seeded generator. The ratio is built-in over glmstar; 95% t bounds on the paired log ratio.

Usage: PYTHONPATH=<K2c worktree>/src python g2.py P PAIRS [SEED]
"""

import os

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402
from scipy.special import expit  # noqa: E402

from cleverly.learners import _glmstar  # noqa: E402
from cleverly.learners import _l1_logistic as L  # noqa: E402

p, pairs = int(sys.argv[1]), int(sys.argv[2])
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 20261119
n = 66_667
rng = np.random.default_rng(20261114)
w = rng.normal(size=(n, 4))
t = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
if p > 4:
    w = np.column_stack([w, rng.normal(size=(n, p - 4))])
grid = L.default_penalty_grid(w, t, None)
_glmstar.load()
order_rng = np.random.default_rng(seed)
log_ratios, rows = [], []
for k in range(pairs):
    order = ("builtin", "glmstar") if order_rng.random() < 0.5 else ("glmstar", "builtin")
    seconds, work = {}, L.L1Work()
    for arm in order:
        start = time.perf_counter()
        if arm == "builtin":
            L.penalty_path(w, t, None, grid)
        else:
            L.penalty_path(w, t, None, grid, solver="glmstar", work=work)
        seconds[arm] = time.perf_counter() - start
    log_ratios.append(np.log(seconds["builtin"] / seconds["glmstar"]))
    rows.append({"pair": k, "order": order, **seconds, "polished": work.polished, "fallbacks": work.fallbacks})
    print(json.dumps(rows[-1]), flush=True)
logs = np.array(log_ratios)
m, s = logs.mean(), logs.std(ddof=1)
half = stats.t.ppf(0.975, logs.size - 1) * s / np.sqrt(logs.size)
print(
    json.dumps(
        {
            "p": p,
            "n": n,
            "pairs": pairs,
            "seed": seed,
            "penalties": int(grid.size),
            "ratio_geomean": float(np.exp(m)),
            "lower95": float(np.exp(m - half)),
            "upper95": float(np.exp(m + half)),
            "sd_log": float(s),
            "median_builtin_s": float(np.median([r["builtin"] for r in rows])),
            "median_glmstar_s": float(np.median([r["glmstar"] for r in rows])),
        }
    )
)
