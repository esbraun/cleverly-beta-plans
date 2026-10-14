"""B2: outcome-correct law with an interaction. Population biases at n=700 under constant Q."""
import sys, json
import numpy as np
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression as LR
sys.path.insert(0, "/tmp/claude-0/-home-claude/d3c9fa31-f280-52ea-91c3-af644d46c0fb/scratchpad/x16-replan")
from lawlib import fluct

P = json.loads(sys.argv[1])


def law(n, rng):
    w = rng.standard_normal((n, 4))
    f = np.tanh(w[:, 0]) * np.tanh(w[:, 1])
    u = 0.3 * w[:, 0] - 0.2 * w[:, 1] + 0.1 * w[:, 2] + P["g12"] * f
    g = 0.05 + 0.90 * expit(u)
    a = (rng.uniform(size=n) < g).astype(float)
    def m(aa):
        return expit(-0.15 + 0.45 * aa + 0.30 * (w[:, :4] @ np.array([1.0, 0.5, -0.8, 0.4])) + P["m12"] * f)
    m1, m0 = m(1.0), m(0.0)
    mu = np.where(a == 1, m1, m0)
    phi = 20.0
    y = rng.beta(phi * mu, phi * (1 - mu))
    return w, a, y, m1, m0, g


rng = np.random.default_rng(3)
wT, aT, yT, m1T, m0T, gT = law(4_000_000, rng)
truth = float(np.mean(m1T - m0T))
N = 400_000
w, a, y, m1, m0, g0 = law(N, np.random.default_rng(5))
cq = np.full(N, y.mean())
gm = LR(C=1e10, max_iter=5000).fit(w, a).predict_proba(w)[:, 1]
gi = np.full(N, a.mean())
gw1 = LR(C=1e10, max_iter=5000).fit(w[:, :1], a).predict_proba(w[:, :1])[:, 1]
res = {}
for name, q0, q1, g in [("constQ_mainG", cq, cq, gm), ("constQ_interceptG", cq, cq, gi),
                        ("constQ_W1G", cq, cq, gw1), ("trueQ_mainG", m0, m1, gm),
                        ("constQ_trueG", cq, cq, g0)]:
    q0c = np.clip(q0, 1e-6, 1 - 1e-6); q1c = np.clip(q1, 1e-6, 1 - 1e-6)
    _, _, psi, _, d = fluct(y, a, q0c, q1c, g)
    sd700 = d.std() / np.sqrt(700)
    res[name] = (round((psi - truth) / sd700, 3), round(sd700, 4))
print("truth", round(truth, 5), "g range", round(gT.min(), 3), round(gT.max(), 3), "mean A", round(aT.mean(), 3))
mu = np.concatenate([m1T[:200000], m0T[:200000]])
print("mean range", round(mu.min(), 4), round(mu.max(), 4), "min shape", round(12 * min(mu.min(), 1 - mu.max()), 3))
for k, v in res.items():
    print(k, "std bias at 700:", v[0], "sd", v[1])
