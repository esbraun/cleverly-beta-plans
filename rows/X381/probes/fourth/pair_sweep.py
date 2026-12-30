"""Two scores that nearly agree: how much of the paired loading the fit holds, and what its interval does.

Known law, both nuisances right, 1,200 rows, 3 folds.  z = s + eps * u(W) for a size eps from 1e-13 to 1e-5.
argv: out.json draws

The rule on the pair is off, so the table shows what it has to catch.  "error" is the reported error over that of the
influence function at the truth."""
import sys, json, warnings, numpy as np
from concurrent.futures import ProcessPoolExecutor as P
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer
from cleverly import effect_curves as ec
from sweep import hold, frame, pattern
warnings.simplefilter("ignore")
SIZES = [10.0 ** (k / 2) for k in range(-26, -9)]
cell = lambda w: (np.abs(w) > .5) * 1.
SHAPES = {"split": lambda w: 2 * cell(w) - 1, "wave": lambda w: np.sin(5 * w), "level": lambda w: 1 + .3 * w**2}
def design(x):
    w = np.asarray(x)[:, 0]
    a = np.asarray(x)[:, 1:]
    return np.column_stack([w, cell(w), a, a * cell(w)[:, None]])
def loss(s, h, scale, t, r):
    """The mean difference of the losses of s and z = s + h, and the influence function's spread."""
    z = s + h; h = z - s
    if scale == "difference": x, y, v = 2 * h, -2 * h, -h * (s + z)
    else: x, y, v = np.log1p(expit(-z) * np.expm1(h)), np.log1p(expit(z) * np.expm1(-h)), 0.
    m = t * x + r * y + v; psi = m.mean()
    return psi, np.sqrt(((m - psi)**2 + 2 * (x*x*t*(1-t) + y*y*r*(1-r))).mean())
def one(job):
    i, scale, n = job
    d = frame(pattern(n, 0., 1.), seed=i); w = d.W.to_numpy(); b = cell(w); s = .15 + .25 * w
    d.Y = np.random.default_rng(700 + i).binomial(1, expit(-.4 + .6*w + d.A*(.3 + .8*b)))
    out = []
    grid = np.arange(-20000, 20000) / 20000 + 1 / 40000
    t, r = expit(-.1 + .6*grid + .8*cell(grid)), expit(-.4 + .6*grid)
    run = hold(d.assign(S=b), scale, outcome_learner=LEARN, cross_fit=True, n_folds=3)
    seen = []; make = ec._PairLoading
    for name, u in SHAPES.items():
        for eps in SIZES:
            z = s + eps * u(w); truth, sd = loss(.15 + .25*grid, eps * u(grid), scale, t, r)
            targeted = []; solve = ec._target_scores
            def spy(*a, **k): targeted.append(solve(*a, **k)); return targeted[-1]
            pairs = []
            def note(*a): pairs.append(make(*a)); return pairs[-1]
            ec._target_scores, ec._PairLoading = spy, note
            try:
                a = run(s, z); e = list(a.rows())[-1][-1]
                left = ec._pair_outside(targeted[-1].pooled, np.ones(n), *pairs[-1].risk)
                out.append([scale, n, i, name, eps, a.span["rank"], a.span["reduced"], a.span["out_of_span"], left,
                    (e.psi - truth) / (sd / np.sqrt(n)), e.plugin_std_error / (sd / np.sqrt(n)), a.status])
            except (ec.DataError, np.linalg.LinAlgError) as x: out.append([scale, n, i, name, eps, 0, 0, 0, np.nan, np.nan, np.nan, "failed " + str(x)[:60]])
            finally: ec._target_scores, ec._PairLoading = solve, make
    return out
HOLDS = ec._pair_holds
ec._pair_holds = lambda *a: True
LEARN = make_pipeline(FunctionTransformer(design), LogisticRegression(C=1e3, max_iter=500))
if __name__ == "__main__":
    m = int(sys.argv[2])
    with P(4) as p: R = [x for y in p.map(one, [(i, s, 1200) for i in range(m) for s in ("difference", "log_ratio")]) for x in y]
    json.dump(R, open(sys.argv[1], "w"))
    import pandas as pd
    d = pd.DataFrame(R, columns="scale n draw shape size rank reduced span left z se status".split()); d["miss"] = abs(d.z / d.se) > 1.96
    g = d.groupby(["scale", "shape", "size"]).agg(ranks=("rank", lambda x: "/".join(str(int(v)) for v in sorted(set(x)))), left_min=("left", "min"),
        left_max=("left", "max"), refused=("left", lambda x: (x > 1e-2).mean()), error=("se", "mean"), error_min=("se", "min"), misses=("miss", "mean"))
    print("failed", d.status.str.startswith("failed").sum()); print(g.to_string(float_format=lambda v: "%.2g" % v))
