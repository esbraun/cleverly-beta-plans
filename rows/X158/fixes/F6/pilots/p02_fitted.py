"""X158-F6 pilot 2: candidates with the library's fitted density, on A1's cells and seeds.

One library fit per seed (captures the fitted density and the support labels); then, per pair,
from the same Q and g-hat: the current TMLE (library), the weighted TMLE (logistic, or linear in
a linear cell) with the Q* residual and the initial-Q residual, the one-step, and V3 (node-integrated
variance) for the one-step and the weighted TMLE.  Node Kish as the A1 driver computes it.
Cell "alarm-mis-2000": alarm-a-2000's seeds with Q from a logistic regression of Y on (A, W1)
(misspecified: no sin(a), no W2), fitted on the whole sample.
Usage: python p02_fitted.py CELL START COUNT OUT.jsonl
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, sys, warnings
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "studies", "a1")))
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegression
from law import CELLS
import truths as T
import driver as D
from cleverly.dose_response import composite_rule, density_breaks, target_pair
from cleverly.estimators import DoseResponseTMLE
from cleverly.learners.density import bin_edges, default_density_bins

BOUND = 1e-5
Z = 1.959964


def expit(x):
    return 1 / (1 + np.exp(-x))


def logit(p):
    p = np.clip(p, BOUND, 1 - BOUND)
    return np.log(p / (1 - p))


class MisQ(ClassifierMixin, BaseEstimator):
    """Logistic regression on (A, W1) only."""
    def fit(self, X, y, sample_weight=None):
        X = np.asarray(X)
        self.m_ = LogisticRegression(C=1e6, max_iter=1000).fit(X[:, :2], y)
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        return self.m_.predict_proba(np.asarray(X)[:, :2])


def weighted(y, q_obs, q_nodes, w_obs, w_nodes, H, wt, linear):
    """Covariate w, row weights H/w (= 1/g where w != 0); score Pn[H (Y - Q_eps)] = 0."""
    if linear:
        eps = np.mean(H * (y - q_obs)) / np.mean(H * w_obs)
        f_obs = q_obs + eps * w_obs
        qn = q_nodes + eps * w_nodes[None, :]
    else:
        lq = logit(q_obs); eps = 0.0
        for _ in range(100):
            f = expit(lq + eps * w_obs)
            s = np.mean(H * (y - f))
            if abs(s) < 1e-13:
                break
            eps += s / np.mean(H * w_obs * f * (1 - f))
        f_obs = expit(lq + eps * w_obs)
        qn = expit(logit(q_nodes) + eps * w_nodes[None, :])
    integral = qn @ wt
    return integral, f_obs, eps


def one(cell, seed, mis):
    frame = cell.sample(seed); n = cell.n
    a = frame["A"].to_numpy(); y = frame["Y"].to_numpy()
    curve = cell.curve()
    edges = bin_edges(a, default_density_bins(n))
    q_learner, g_learner = D._learners(cell, edges, None)
    if mis:
        q_learner = MisQ()
    est = DoseResponseTMLE(curve, outcome_learner=q_learner, treatment_learner=g_learner,
                           fluctuation=cell.fluctuation, random_state=seed)
    D._CAP.clear()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = est.fit(frame, outcome="Y", treatment="A", covariates=cell.covariates())
    dens = D._CAP["density"]
    rule = curve.quadrature(density_breaks(edges))
    lo, hi = curve.support
    node_all, mass_all = composite_rule(lo, hi, np.concatenate([curve.breaks(), density_breaks(edges)]),
                                        int(curve.nodes_per_piece))
    keep = np.flatnonzero(rule.used())
    nodes = rule.nodes[keep]; mass = mass_all[keep]; weights = rule.weights[:, keep]
    g_obs = dens.density_at(a)
    g_nodes = np.column_stack([dens.density_at(np.full(n, x)) for x in nodes])
    if mis:
        X = np.column_stack([a, frame["W1"].to_numpy()])
        m = LogisticRegression(C=1e6, max_iter=1000).fit(X, y)
        q_obs = m.predict_proba(X)[:, 1]
        q_nodes = np.column_stack([m.predict_proba(np.column_stack([np.full(n, x), X[:, 1]]))[:, 1]
                                   for x in nodes])
    else:
        q_obs = D._q(cell, frame, a); q_nodes = D._q(cell, frame, nodes[None, :])
    linear = cell.fluctuation == "linear"
    support = {(s.bandwidth, s.dose): s for s in res.pair_support}
    ones = np.ones(n); out = []
    for p, (h, a0) in enumerate(curve.pairs):
        wt = weights[p]; u = wt != 0
        w_obs = curve.weight(h, a0, a); w_nodes = curve.weight(h, a0, nodes[u])
        H = D._clever(w_obs, g_obs); Hn = D._clever(w_nodes[None, :], g_nodes[:, u])
        e = res.estimate(h, a0)
        qn = q_nodes[:, u]; W = wt[u]
        plug = qn @ W
        os_ = plug + H * (y - q_obs)
        integ, f_obs, eps = weighted(y, q_obs, qn, w_obs, w_nodes, H, W, linear)
        psi = float(integ.mean())
        ic_star = integ - psi + H * (y - f_obs)
        ic_init = integ - psi + H * (y - q_obs)
        # V3: Pn[int w^2 s2 / g] + Var_n(int w Q), s2 at the initial Q (binary Y)
        s2n = qn * (1 - qn)
        cond = (D._clever((W ** 2 / mass[u])[None, :], g_nodes[:, u]) * s2n).sum(axis=1)
        v3_os = np.mean(cond) + plug.var(ddof=1)
        v3_w = np.mean(cond) + integ.var(ddof=1)
        node_kish = n * float(np.abs(W).sum()) ** 2 / float(np.mean(D._clever((W ** 2 / mass[u])[None, :], g_nodes[:, u]).sum(axis=1)))
        out.append(dict(h=h, a0=a0, T=T.truth(cell.name, h, a0), label=e.support.label,
                        kish=float(support[(h, a0)].kish), node_kish=node_kish,
                        pop_kish=T.cell_population_kish(cell.name, h, a0),
                        tmle=e.psi, tmle_se=e.std_error,
                        os=float(os_.mean()), os_se=float(os_.std(ddof=1) / np.sqrt(n)),
                        w=psi, w_se_star=float(ic_star.std(ddof=1) / np.sqrt(n)),
                        w_se_init=float(ic_init.std(ddof=1) / np.sqrt(n)),
                        os_se_v3=float(np.sqrt(v3_os / n)), w_se_v3=float(np.sqrt(v3_w / n)),
                        eps=eps))
    return dict(cell=cell.name + ("-mis" if mis else ""), seed=seed, rows=out)


if __name__ == "__main__":
    name, start, count, path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    mis = name == "alarm-mis-2000"
    cell = CELLS["alarm-a-2000" if mis else name]
    first = cell.seeds[0]
    with open(path, "a") as fh:
        for r in range(start, start + count):
            fh.write(json.dumps(one(cell, first + r, mis)) + "\n"); fh.flush()
