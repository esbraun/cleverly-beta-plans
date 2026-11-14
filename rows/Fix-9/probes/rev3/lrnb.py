"""Learned hazards on the covariate-dependent support laws B and U.  argv: law n lo:hi learner grids
The density is fitted through the package (density route, no declared support), the fitted bin
probabilities are cached and read post hoc by each reading; ratio for plan p2 (lawsb.py)."""
import json, sys, time, warnings
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import lawsb, grids3, grids4, recon, rread
import cleverly.learners.density as D
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from sklearn.linear_model import LogisticRegression

_orig = D.bin_edges
TR = json.load(open("/tmp/claude-0/fix9-plan/truthb.json"))
law, n, learner = sys.argv[1], int(sys.argv[2]), sys.argv[4]
lo_, hi_ = map(int, sys.argv[3].split(":"))
gridnames = sys.argv[5].split(",")
psi0, bound = TR[law]
GRID = {"equal": None, "v3": lambda v, k, name=None: grids3.gap_edges(v, k, 20, 1.0),
        "v4": lambda v, k, name=None: grids4.gap_edges(v, k, 20, 1.0)}


def make_learner():
    if learner == "hgb":
        from sklearn.ensemble import HistGradientBoostingClassifier
        return HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15,
                                              min_samples_leaf=20, early_stopping=False, random_state=0)
    if learner == "pooled":
        return LogisticRegression(C=1e6, max_iter=2000)
    if learner == "perbin":
        import law as L1
        return L1.InteractedHazard(C=10.0)
    return None


import law as L1
for d in range(lo_, hi_):
    frame = lawsb.draw(law, n, 9300 * n + d + (0 if law == "B" else 50000))
    w1, w2, a = (frame[k].to_numpy(float) for k in ("W1", "W2", "A"))
    u = lawsb.upper(law, w1, w2); lo = np.zeros(n)
    rt = lawsb.r0(law, a, w1, w2)
    row = dict(law=law, n=n, draw=d, learner=learner)
    for g in gridnames:
        D.bin_edges = _orig if GRID[g] is None else GRID[g]
        t0 = time.time()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res = TMLE(policies=(Shift(1.0, cap=None),), outcome_learner=L1.LinearOutcome(0),
                       treatment_learner=make_learner(), ratio="density", cross_fit=learner == "hgb",
                       simultaneous=False, max_iter=5, random_state=0, q_bounds=(-60.0, 60.0),
                       ).fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()
        dens = res.nuisance.density
        p = np.asarray(dens.bin_probabilities, float); e = np.asarray(dens.edges, float)
        occ = np.histogram(a, e)[0] > 0
        row["sec_" + g] = round(time.time() - t0, 1); row["B_" + g] = int(e.size - 1)
        np.savez_compressed(f"/tmp/claude-0/fix9-plan/cache/b_{learner}_{law}_{n}_{d}_{g}.npz", p=p, e=e, a=a, w1=w1, w2=w2)
        R = {"step": lambda v: recon.step(p, e, v),
             "cpoly": lambda v: recon.cpoly(p, e, v, occ),
             "r3": lambda v: rread.rpoly(p, e, v, occ),
             "r3sup": lambda v: rread.rpoly(p, e, v, occ, lo, u)}
        for name, fn in R.items():
            rn = lawsb.ratio_from(law, fn, a, w1, w2)
            row[g + "|" + name] = round(float(np.sqrt(np.mean((rn - rt) ** 2)) / bound), 5)
    D.bin_edges = _orig
    print(json.dumps(row), flush=True)
