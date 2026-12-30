"""Coverage of the paired row beside the line of the rule: right and wrong outcome regressions, an even and an uneven
treatment probability.  Sizes 1e-11 to 1e-9, and 1e-6 on the same draws as the control.  argv: draws rows"""
import sys, warnings, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor as P
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from cleverly import effect_curves as ec
from pair_sweep import HOLDS, LEARN, SHAPES, cell, frame, hold, loss, pattern
ec._pair_holds = HOLDS
warnings.simplefilter("ignore")
SIZES = (1e-10, 3e-10, 1e-9, 3e-9, 1e-6)
def one(job):
    i, scale, n, right, even = job
    d = frame(pattern(n, 0., 1.), seed=i); w = d.W.to_numpy(); b = cell(w); s = .15 + .25 * w; rng = np.random.default_rng(700 + i)
    if not even: d.A = rng.binomial(1, expit(1.5 * w))
    d.Y = rng.binomial(1, expit(-.4 + .6*w + d.A*(.3 + .8*b)))
    grid = np.arange(-20000, 20000) / 20000 + 1 / 40000
    t, r = expit(-.1 + .6*grid + .8*cell(grid)), expit(-.4 + .6*grid)
    run = hold(d.assign(S=b), scale, outcome_learner=LEARN if right else LogisticRegression(C=1e3), cross_fit=True, n_folds=3)
    out = []
    for name, u in SHAPES.items():
        for eps in SIZES:
            truth, _ = loss(.15 + .25*grid, eps * u(grid), scale, t, r)
            try: e = list(run(s, s + eps * u(w)).rows())[-1][-1]; got = (e.psi - truth) / eps, e.plugin_std_error / eps, False
            except ec.DataError as x: assert "too close" in str(x), x; got = np.nan, np.nan, True
            out.append((i, scale, right, even, name, eps, *got))
    return out
if __name__ == "__main__":
    m, n = int(sys.argv[1]), int(sys.argv[2])
    jobs = [(i, s, n, q, e) for i in range(m) for s in ("difference", "log_ratio") for q in (True, False) for e in (True, False)]
    with P(4) as p: R = pd.DataFrame([x for y in p.map(one, jobs, chunksize=4) for x in y], columns="draw scale right even shape eps gap se refused".split())
    R["hit"] = np.where(R.refused, np.nan, (R.gap / R.se).abs() <= 1.96)
    same = R[R.eps == SIZES[-1]].set_index(["draw", "scale", "right", "even", "shape"]).hit
    R["control"] = np.where(R.refused, np.nan, same.reindex(pd.MultiIndex.from_frame(R[["draw", "scale", "right", "even", "shape"]])).to_numpy(float))
    g = R.groupby(["scale", "right", "even", "shape", "eps"]).agg(refused=("refused", "sum"), kept=("gap", "count"), coverage=("hit", "mean"), control=("control", "mean"), se=("se", "mean"), sd=("gap", "std"), bias=("gap", "mean"))
    g["se/sd"] = g.se / g.sd; g["bias/sd"] = g.bias / g.sd
    print(g[["refused", "kept", "coverage", "control", "se/sd", "bias/sd"]].to_string(float_format=lambda v: "%.3f" % v))
    k = g[g.kept > 10]; print("largest gap of the coverage to that of the same draws at 1e-6:", (k.coverage - k.control).abs().max(), "| coverage", k.coverage.min(), k.coverage.max())
    print(g.groupby(["scale", "eps"]).refused.sum().to_string())
