import sys, json, time
import numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-claude/d3c9fa31-f280-52ea-91c3-af644d46c0fb/scratchpad/x16-replan")
from lawlib import *
from cleverly.learners._l1_logistic import default_penalty_grid


def grid_for(P, n=2000, draws=50):
    tops = []
    for d in range(draws):
        w, a, *_ = law_b1(n, np.random.default_rng(1000 + d), P)
        tops.append(default_penalty_grid(w, a.astype(int))[0])
    top = 0.8 * np.percentile(tops, 1.0)
    return top * np.exp(np.linspace(0, np.log(0.01), 20))


def run(P, N=200_000, n=2000):
    t = time.time()
    psi0, g = truth(law_b1, P)
    out = {"truth": psi0, "share_g_out": float(np.mean((g < 0.025) | (g > 0.975))),
           "g_min_q01": float(np.quantile(g, 0.01)), "g_q99": float(np.quantile(g, 0.99))}
    grid = list(grid_for(P, n)) + [0.0]
    rng = np.random.default_rng(7)
    w, a, y, m1, m0, g0 = law_b1(N, rng, P)
    q0, q1 = glm_q(w, a, y)
    out["plugin_bias"] = float(np.mean(q1 - q0) - psi0)
    gs = lasso_g(w, a, grid)
    lims = []
    ds = []
    for gk in gs:
        _, _, psi, loss, d = fluct(y, a, q0, q1, gk)
        lims.append(psi - psi0)
        ds.append(d.std())
    # oracle g TMLE
    _, _, psio, _, do = fluct(y, a, q0, q1, g0)
    sd_n = ds[-1] / np.sqrt(n)
    out.update(sd_end=float(sd_n), sd_first=float(ds[0] / np.sqrt(n)),
               lims_sd=[round(x / sd_n, 3) for x in lims],
               oracle_g_bias_sd=float((psio - psi0) / sd_n),
               plugin_bias_sd=float(out["plugin_bias"] / sd_n),
               grid=[float(x) for x in grid], secs=time.time() - t)
    return out


if __name__ == "__main__":
    P = json.loads(sys.argv[1])
    r = run(P)
    print(json.dumps({k: v for k, v in r.items() if k != "grid"}))
    print("grid", np.round(r["grid"], 5).tolist())


def subset_limits(P, subsets, N=200_000, n=2000):
    psi0, g = truth(law_b1, P)
    rng = np.random.default_rng(7)
    w, a, y, m1, m0, g0 = law_b1(N, rng, P)
    q0, q1 = glm_q(w, a, y)
    from sklearn.linear_model import LogisticRegression as LR
    out = []
    dend = None
    for s in subsets:
        if len(s) == 0:
            gk = np.full(N, a.mean())
        else:
            gk = LR(C=1e10, max_iter=5000, tol=1e-10).fit(w[:, s], a).predict_proba(w[:, s])[:, 1]
        _, _, psi, loss, d = fluct(y, a, q0, q1, gk)
        out.append(psi - psi0)
        dend = d
    sd = dend.std() / np.sqrt(n)
    return [round(x / sd, 3) for x in out], sd, (np.mean(q1 - q0) - psi0) / sd
