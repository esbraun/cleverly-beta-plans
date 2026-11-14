"""TMLE-level IC gap with an oracle hazard on laws B and U (declared support [0, u(W)], plan p2).
argv: law n lo:hi mode   mode: shipped | r2 (rev 2 reading) | r3 (rev 3, floor only) | r3s (rev 3 with
the declared support) | r3s_eq (rev 3 with support on the equal-mass grid)."""
import json, sys, time, warnings
import numpy as np
from sklearn.base import BaseEstimator
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import lawsb, grids3, grids4, recon, rread
import cleverly.learners.density as D
from cleverly.estimators import TMLE
from cleverly.interventions import ModifiedPolicy, Piece, Support
import law as L1

law, n, mode = sys.argv[1], int(sys.argv[2]), sys.argv[4]
lo_, hi_ = map(int, sys.argv[3].split(":"))
TR = json.load(open("/tmp/claude-0/fix9-plan/truthb.json"))
psi0, bound = TR[law]
_orig = D.bin_edges
_OCC, SUP, _MEMO = {}, {}, {}


def grid(values, n_bins, *, name=None):
    e = _orig(values, n_bins) if mode.endswith("_eq") else grids4.gap_edges(values, n_bins, 20, 1.0)
    _OCC[np.asarray(e, float).tobytes()] = np.histogram(np.asarray(values, float), e)[0] > 0
    return e


def density_at(self, values):
    a = np.asarray(values, float).reshape(-1)
    e = np.asarray(self.edges, float); p = np.asarray(self.bin_probabilities, float)
    occ = _OCC[e.tobytes()]
    if mode == "r2":
        return recon.cpoly(p, e, a, occ)
    if mode == "r3":
        lo = hi = None
    else:
        lo, hi = SUP[p.shape[0]]
    key = (id(self), p.__array_interface__["data"][0], p.shape)
    if key not in _MEMO:
        _MEMO.clear(); _MEMO[key] = rread.knots(p, e, occ, lo, hi)
    return rread.evaluate(_MEMO[key], e, a)


if mode != "shipped":
    D.bin_edges = grid
    D.ConditionalDensity.density_at = density_at


def u_of(h):
    return np.asarray(lawsb.upper(law, np.asarray(h["W1"], float), np.asarray(h["W2"], float)), float)


knee = lambda h: u_of(h) - 1.0
P2 = ModifiedPolicy("p2", pieces=(Piece(-np.inf, knee, lambda a, h: np.asarray(a, float) + 1.0,
                                        lambda b, h: np.asarray(b, float) - 1.0,
                                        lambda b, h: np.ones_like(np.asarray(b, float))),
                                  Piece(knee, np.inf)), policy_kind="known")


class Oracle(BaseEstimator):
    bin_design = "index"

    def __init__(self, edges=()):
        self.edges = edges

    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0]); return self

    def predict_proba(self, X):
        d = np.asarray(X, float); e = np.asarray(self.edges, float)
        idx = np.rint(d[:, 2]).astype(int); last = len(e) - 2
        lower = np.where(idx == 0, -np.inf, e[idx])
        upper = np.where(idx == last, np.inf, e[np.minimum(idx + 1, last + 1)])
        F = lambda x: lawsb.cdf(law, x, d[:, 0], d[:, 1])
        below, reached = F(lower), F(upper)
        surv = 1.0 - below
        h = np.divide(reached - below, surv, out=np.ones_like(below), where=surv > 1e-15)
        return np.column_stack([1 - np.clip(h, 0, 1), np.clip(h, 0, 1)])


for dd in range(lo_, hi_):
    t0 = time.time()
    frame = lawsb.draw(law, n, 3500 * n + dd + (0 if law == "B" else 50000))
    w1, w2, a = (frame[k].to_numpy(float) for k in ("W1", "W2", "A"))
    SUP[n] = (np.zeros(n), lawsb.upper(law, w1, w2))
    k = D.default_density_bins(n)
    tl = Oracle(tuple(D.bin_edges(a, k)))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = TMLE(policies=(P2,), outcome_learner=L1.LinearOutcome(0), treatment_learner=tl,
                   ratio="density", density_bins=k, cross_fit=False, simultaneous=False, max_iter=100,
                   tol=1e-10, random_state=0,
                   ).fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"],
                         treatment_support=Support(0.0, u_of)).single()
    names = [s for s in res.names if s.startswith("ey_policy")] if hasattr(res, "names") else None
    est = res[names[0] if names else list(res.estimates.keys())[0]]
    ic = np.asarray(est.influence_curve)
    gap = float(np.std(ic - lawsb.eif(law, frame, psi0)) / bound)
    se = float(np.sqrt(est.variance))
    rn = np.asarray(res.nuisance.policies.policy_ratio[:, 0], float)
    rt = lawsb.r0(law, a, w1, w2)
    print(json.dumps(dict(law=law, n=n, draw=dd, mode=mode, gap=round(gap, 5),
                          ratio_err=round(float(np.sqrt(np.mean((rn - rt) ** 2)) / bound), 5),
                          max_abs=round(float(np.max(np.abs(rn - rt))), 3),
                          err_se=round((float(est.psi) - psi0) / se, 3), sec=round(time.time() - t0, 2))), flush=True)
