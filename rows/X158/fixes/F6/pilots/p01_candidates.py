"""X158-F6 pilot: candidate targeting steps on the A1 laws, oracle Q and true g.

Per fit and pair: the current pooled logistic TMLE (covariate H = w/g), the weighted logistic
TMLE (covariate w(a), observation weights 1/g(A|W)), and the one-step.  No library fit: Q and g
are closed form, the rule is the one the library builds from the default density bins.
Usage: python p01_candidates.py CELL START COUNT OUT.jsonl
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, sys
HERE = os.path.dirname(os.path.abspath(__file__))
A1 = os.path.join(HERE, "..", "..", "..", "studies", "a1")
sys.path.insert(0, os.path.abspath(A1))
import numpy as np
from scipy.special import expit, logit
from law import CELLS
import truths as T
import driver as D
from cleverly.dose_response import density_breaks, target_pair
from cleverly.learners.density import bin_edges, default_density_bins

BOUND = 1e-5


def weighted_tmle(y, q_obs, q_nodes, w_obs, w_nodes, g_obs, wt, max_iter=100):
    """logit Q_eps = logit Q + eps w(a); weights 1/g(A|W); Newton on the weighted score."""
    lq = logit(np.clip(q_obs, BOUND, 1 - BOUND))
    om = D._clever(np.ones_like(g_obs), g_obs)
    eps = 0.0
    for _ in range(max_iter):
        f = expit(lq + eps * w_obs)
        s = np.mean(om * w_obs * (y - f))
        if abs(s) < 1e-12:
            break
        eps += s / np.mean(om * w_obs ** 2 * f * (1 - f))
    lqn = logit(np.clip(q_nodes, BOUND, 1 - BOUND))
    qn = expit(lqn + eps * w_nodes[None, :])
    integral = qn @ wt
    psi = float(integral.mean())
    f = expit(lq + eps * w_obs)
    ic = integral - psi + om * w_obs * (y - f)
    return psi, float(ic.std(ddof=1) / np.sqrt(len(y))), eps


def one(cell, seed):
    frame = cell.sample(seed)
    n = cell.n
    a = frame["A"].to_numpy(); y = frame["Y"].to_numpy()
    curve = cell.curve()
    edges = bin_edges(a, default_density_bins(n))
    rule = curve.quadrature(density_breaks(edges))
    keep = np.flatnonzero(rule.used())
    nodes = rule.nodes[keep]; weights = rule.weights[:, keep]
    g0 = T.true_density(cell.name, frame)
    g_obs = g0(a); g_nodes = g0(nodes[None, :])
    q_obs = D._q(cell, frame, a); q_nodes = D._q(cell, frame, nodes[None, :])
    ones = np.ones(n); out = []
    for p, (h, a0) in enumerate(curve.pairs):
        wt = weights[p]; u = wt != 0
        w_obs = curve.weight(h, a0, a); w_nodes = curve.weight(h, a0, nodes[u])
        h_obs = D._clever(w_obs, g_obs); h_nodes = D._clever(w_nodes[None, :], g_nodes[:, u])
        rt = target_pair(y, q_obs, q_nodes[:, u], h_obs, h_nodes, wt[u], ones)
        plug = q_nodes[:, u] @ wt[u]
        os_ = plug + h_obs * (y - q_obs)
        wp, wse, weps = weighted_tmle(y, q_obs, q_nodes[:, u], w_obs, w_nodes, g_obs, wt[u])
        out.append(dict(h=h, a0=a0, T=T.truth(cell.name, h, a0),
                        tmle=rt.psi, tmle_se=float(rt.influence_curve.std(ddof=1) / np.sqrt(n)),
                        os=float(os_.mean()), os_se=float(os_.std(ddof=1) / np.sqrt(n)),
                        wtmle=wp, wtmle_se=wse, eps=rt.epsilon, weps=weps))
    return dict(cell=cell.name, seed=seed, rows=out)


if __name__ == "__main__":
    name, start, count, path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    cell = CELLS[name]
    first = cell.seeds[0]
    with open(path, "a") as fh:
        for r in range(start, start + count):
            fh.write(json.dumps(one(cell, first + r)) + "\n"); fh.flush()
