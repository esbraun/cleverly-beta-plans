"""Learned-hazard and classifier-route comparison.  argv: law n draws learner grid1,grid2,...

learner in {hgb, pooled, perbin, sl, slclf}; sl = the default stacked hazard library (treatment_learner=None).  For a density learner, each grid is patched into
cleverly.learners.density.bin_edges, the density route is fitted once, and the fitted bin
probabilities are read post hoc by every reading.  slclf: ratio="classifier", default library.
Metric: ||r_n - r0||_n / SD(D0); for slclf also the IC gap SD(IC - EIF)/SD(D0).
"""
import json, os, sys, time, warnings
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids, grids2, grids3, grids4, recon, rread, mm
import cleverly.learners.density as D
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from sklearn.linear_model import LogisticRegression

_orig = D.bin_edges
TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
law, n, learner = sys.argv[1], int(sys.argv[2]), sys.argv[4]
_dr = sys.argv[3].split(":")
DRAWS = range(int(_dr[0]), int(_dr[1])) if len(_dr) == 2 else range(int(_dr[0]))
gridnames = sys.argv[5].split(",") if len(sys.argv) > 5 else ["none"]
psi0, bound = TR[law]
GRID = {
    "equal": None,
    "v2": lambda v, k, name=None: grids2.robust_edges(v, k, 20, 1.0),
    "v2w2": lambda v, k, name=None: grids2.robust_edges(v, k, 20, 2.0),
    "v2f40": lambda v, k, name=None: grids2.robust_edges(v, k, 40, 1.0),
    "v3": lambda v, k, name=None: grids3.gap_edges(v, k, 20, 1.0),
    "v3w2": lambda v, k, name=None: grids3.gap_edges(v, k, 20, 2.0),
    "v3f40": lambda v, k, name=None: grids3.gap_edges(v, k, 40, 1.0),
    "v4": lambda v, k, name=None: grids4.gap_edges(v, k, 20, 1.0),
    "none": None,
}
READ = {"step": lambda p, e, v, o: recon.step(p, e, v), "v4": lambda p, e, v, o: recon.v4(p, e, v, o), "v4mc": lambda p, e, v, o: recon.v4(p, e, v, o, limiter="mc"), "v4central": lambda p, e, v, o: recon.v4(p, e, v, o, limiter="central"), "lfp": lambda p, e, v, o: recon.lfp(p, e, v), "cpoly": lambda p, e, v, o: recon.cpoly(p, e, v, o), "r3": lambda p, e, v, o: rread.rpoly(p, e, v, o)}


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


def fit(frame, ratio):
    kw = dict(ratio=ratio)
    cf = learner in ("hgb", "slclf", "sl")
    if cf:
        kw["q_bounds"] = {"C": (-80.0, 80.0), "S": (-1000.0, 1000.0)}.get(law, (-40.0, 40.0))
    pol = Shift(laws.DELTA, cap=laws.HI if law == "T" else None)
    import law as L1
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return TMLE(policies=(pol,), outcome_learner=L1.LinearOutcome(0), treatment_learner=make_learner(),
                    cross_fit=cf, simultaneous=False, max_iter=100, tol=1e-10, random_state=0, **kw
                    ).fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()


for d in DRAWS:
    frame = laws.draw(law, n, 9100 * n + d + {"G": 0, "T": 1, "C": 2, "S": 3}[law] * 100000)
    w1, w2, a = (frame[k].to_numpy(float) for k in ("W1", "W2", "A"))
    rt = laws.r0(law, a, w1, w2)
    row = dict(law=law, n=n, draw=d, learner=learner)
    if learner == "slclf":
        t0 = time.time()
        res = fit(frame, "classifier")
        rn = np.asarray(res.nuisance.policies.policy_ratio[:, 0], float)
        names = [s for s in res.names if s.startswith("ey_policy")] if hasattr(res, "names") else None
        est = res[names[0] if names else list(res.estimates.keys())[0]]
        ic = np.asarray(est.influence_curve)
        row.update(sec=round(time.time() - t0, 1),
                   **{"clf|ratio": round(float(np.sqrt(np.mean((rn - rt) ** 2)) / bound), 5),
                      "clf|icgap": round(float(np.std(ic - laws.eif(law, frame, psi0)) / bound), 5)})
    else:
        for g in gridnames:
            D.bin_edges = _orig if GRID[g] is None else GRID[g]
            t0 = time.time()
            res = fit(frame, "density")
            dens = res.nuisance.density
            p = np.asarray(dens.bin_probabilities, float)
            e = np.asarray(dens.edges, float)
            row["sec_" + g] = round(time.time() - t0, 1)
            row["B_" + g] = int(e.size - 1)
            occ = np.histogram(a, e)[0] > 0
            if learner in ("hgb", "sl") or n <= 2000:
                np.savez_compressed(f"/tmp/claude-0/fix9-plan/cache/{learner}_{law}_{n}_{d}_{g}.npz", p=p, e=e, a=a, w1=w1, w2=w2)
            for r, fn in READ.items():
                rn = laws.ratio_from(law, lambda v: fn(p, e, v, occ), a)
                row[g + "|" + r] = round(float(np.sqrt(np.mean((rn - rt) ** 2)) / bound), 5)
        D.bin_edges = _orig
    print(json.dumps(row), flush=True)
