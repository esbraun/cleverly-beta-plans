import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, sys
A1 = "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/studies/a1"
sys.path.insert(0, A1)
import numpy as np
from scipy.special import expit, logit
from law import CELLS
import truths as T
import driver as D
from cleverly.dose_response import density_breaks, target_pair
from cleverly.learners.density import bin_edges, default_density_bins
BOUND = 1e-5
def wt_fit(y, q_obs, w_obs, g_obs):
    lq = logit(np.clip(q_obs, BOUND, 1 - BOUND)); om = 1/g_obs; eps = 0.0
    for _ in range(100):
        f = expit(lq + eps * w_obs); s = np.mean(om * w_obs * (y - f))
        if abs(s) < 1e-12: break
        eps += s / np.mean(om * w_obs ** 2 * f * (1 - f))
    return eps
def one(cell, seed):
    frame = cell.sample(seed); n = cell.n
    a = frame["A"].to_numpy(); y = frame["Y"].to_numpy(); curve = cell.curve()
    edges = bin_edges(a, default_density_bins(n)); rule = curve.quadrature(density_breaks(edges))
    keep = np.flatnonzero(rule.used()); nodes = rule.nodes[keep]; weights = rule.weights[:, keep]
    g0 = T.true_density(cell.name, frame); g_obs = g0(a); g_nodes = g0(nodes[None, :])
    q_obs = D._q(cell, frame, a); q_nodes = D._q(cell, frame, nodes[None, :])
    out = []; ones=np.ones(n)
    for p, (h, a0) in enumerate(curve.pairs):
        wt = weights[p]; u = wt != 0
        w_obs = curve.weight(h, a0, a); w_nodes = curve.weight(h, a0, nodes[u])
        H = D._clever(w_obs, g_obs); Hn = D._clever(w_nodes[None, :], g_nodes[:, u])
        qn = q_nodes[:, u]; W = wt[u]
        plug = qn @ W
        rt = target_pair(y, q_obs, qn, H, Hn, W, ones)
        eps = wt_fit(y, q_obs, w_obs, g_obs)
        lqn = logit(np.clip(qn, BOUND, 1 - BOUND)); qsn = expit(lqn + eps * w_nodes[None, :])
        integ = qsn @ W; psi = integ.mean()
        qs_obs = expit(logit(np.clip(q_obs, BOUND, 1-BOUND)) + eps * w_obs)
        os_ = plug + H * (y - q_obs); psio = os_.mean()
        r = {}
        r["T"] = T.truth(cell.name, h, a0); r["h"]=h; r["a0"]=a0
        r["tmle"] = rt.psi; r["os"]=psio; r["w"]=psi
        # variances (per-row second moments / n)
        r["se_tmle"] = rt.influence_curve.std(ddof=1)/np.sqrt(n)
        r["se_os"] = os_.std(ddof=1)/np.sqrt(n)
        icw = integ - psi + H*(y-qs_obs); r["se_wQs"] = icw.std(ddof=1)/np.sqrt(n)
        # leverage-corrected: lev_i = (w^2/g s2)_i / sum
        s2o = qs_obs*(1-qs_obs); lev = w_obs*H*s2o / np.sum(w_obs*H*s2o)
        icl = integ - psi + H*(y-qs_obs)/(1-np.minimum(lev,0.99)); r["se_wlev"] = icl.std(ddof=1)/np.sqrt(n)
        # node-integrated variance: E[H^2 (Y-Q)^2 | W] = sum_k W_k * H_k * s2_k  (W_k = w*quad wt)
        s2n_s = qsn*(1-qsn); nodeterm_s = (Hn * s2n_s) @ W
        r["se_wnode"] = np.sqrt((nodeterm_s.mean() + integ.var(ddof=1))/n)
        s2n = qn*(1-qn); nodeterm = (Hn*s2n) @ W
        r["se_osnode"] = np.sqrt((nodeterm.mean() + plug.var(ddof=1))/n)
        # fourth-moment Kish of H^2 s2 rows (sample) and of node
        r["kish"] = H.sum()**2/(H**2).sum()
        out.append(r)
    return dict(cell=cell.name, seed=seed, rows=out)
if __name__ == "__main__":
    name, start, count, path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    cell = CELLS[name]; first = cell.seeds[0]
    with open(path, "a") as fh:
        for r in range(start, start + count):
            fh.write(json.dumps(one(cell, first + r), default=float) + "\n"); fh.flush()
