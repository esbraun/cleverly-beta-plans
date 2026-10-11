"""X17 rev 2: law-level design numbers for the per-arm OAT study (finding 2 and 3).

Computes, from the law only (no estimator fit):
- the per-arm projection G_a(s) = P(A = a | Qbar0(a, W) = s) by Gauss-Hermite;
- the shared-design limit P(A = a | all Qbar0(., W)) = E_W3[g0_a(W1, W3)];
- the efficiency ratio Var D(Q0, G_proj) / Var EIF for each arm mean and each contrast;
- the L2 gap between the per-arm and shared limits, per arm;
- the projection range against G_BOUNDS;
- the L2 distance between the cubic-in-logit-q logistic learner's population limit and the projection.
MC size 10^6 for the outer expectations.
"""

from __future__ import annotations

import sys

import numpy as np
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression

RNG = np.random.default_rng(20261006)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1_000_000
GH_X, GH_W = np.polynomial.hermite_e.hermegauss(40)
GH_W = GH_W / GH_W.sum()
G_BOUNDS = (0.025, 0.975)


def softmax(scores):
    m = scores.max(axis=-1, keepdims=True)
    e = np.exp(scores - m)
    return e / e.sum(axis=-1, keepdims=True)


# ---------------------------------------------------------------- the laws
# W = (W1, W2, W3) iid N(0, 1). W3 enters only the treatment law (an instrument).
# Each arm's outcome index is a different linear combination of (W1, W2) (A x W interaction).
BINARY = {
    "name": "binary",
    "arms": (0, 1),
    # logit Qbar0(a, W) = c_a + u_a . (W1, W2)
    "c": np.array([-0.3, 0.3]),
    "u": np.array([[0.8, -0.8], [0.8, 0.8]]),
    # treatment scores (arm 0 is the baseline): score_a = d_a + v_a . (W1, W3)
    "d": np.array([0.0, 0.0]),
    "v": np.array([[0.0, 0.0], [0.5, 1.6]]),
}
THREE = {
    "name": "three_arm",
    "arms": (0, 1, 2),
    "c": np.array([-0.4, 0.0, 0.4]),
    "u": np.array([[0.7, 0.7], [0.7, -0.7], [-0.8, 0.5]]),
    "d": np.array([0.0, 0.0, 0.0]),
    "v": np.array([[0.0, 0.0], [0.9, 1.0], [-0.3, -1.0]]),
}


def g0(law, w1, w3):
    scores = law["d"] + w1[..., None] * law["v"][:, 0] + w3[..., None] * law["v"][:, 1]
    return softmax(scores)


def qbar(law, a, w1, w2):
    return expit(law["c"][a] + law["u"][a, 0] * w1 + law["u"][a, 1] * w2)


def shared_limit(law, w1):
    """E_W3[g0(W1, W3)]: the shared design separates (W1, W2) whenever two arm indices are
    linearly independent, and W2 does not enter g0."""
    probs = g0(law, w1[:, None] * np.ones_like(GH_X), np.broadcast_to(GH_X, (w1.size, GH_X.size)))
    return np.einsum("nkj,k->nj", probs, GH_W)


def per_arm_projection(law, a, w1, w2):
    """P(A = a | s_a), s_a = u_a . (W1, W2). W1 | s_a is normal; W3 is independent."""
    ua = law["u"][a]
    s = ua[0] * w1 + ua[1] * w2
    var_s = ua @ ua
    beta = ua[0] / var_s
    mean_w1 = beta * s
    sd_w1 = np.sqrt(max(1.0 - ua[0] ** 2 / var_s, 0.0))
    w1_nodes = mean_w1[:, None] + sd_w1 * GH_X[None, :]
    total = np.zeros(s.size)
    for k, (x3, wk) in enumerate(zip(GH_X, GH_W, strict=True)):
        probs = g0(law, w1_nodes, np.full_like(w1_nodes, x3))[..., a]
        total += wk * (probs @ GH_W)
    return total


def learner_limit(q, target, weights=None):
    """Population limit of unpenalized logistic regression of 1{A=a} on (lq, lq^2, lq^3)."""
    lq = logit(np.clip(q, 1e-6, 1 - 1e-6))
    basis = np.column_stack([lq, lq**2, lq**3])
    m = 200_000
    idx = RNG.choice(q.size, m, replace=False)
    x = np.vstack([basis[idx], basis[idx]])
    y = np.r_[np.ones(m), np.zeros(m)]
    w = np.r_[target[idx], 1 - target[idx]]
    model = LogisticRegression(penalty=None, max_iter=5000).fit(x, y, sample_weight=w)
    return model.predict_proba(basis)[:, 1]


def report(law):
    w1, w2, w3 = RNG.standard_normal((3, N))
    k = len(law["arms"])
    g_true = g0(law, w1, w3)
    q = np.column_stack([qbar(law, a, w1, w2) for a in range(k)])
    chunks = [slice(i, i + 50_000) for i in range(0, N, 50_000)]
    shared = np.vstack([shared_limit(law, w1[c]) for c in chunks])
    proj = np.vstack([np.column_stack([per_arm_projection(law, a, w1[c], w2[c]) for a in range(k)]) for c in chunks])
    var_y = q * (1 - q)
    print(f"== {law['name']} ==")
    print("arm means psi_a:", np.round(q.mean(axis=0), 4))
    print("g0 range per arm:", [(round(g_true[:, a].min(), 4), round(g_true[:, a].max(), 4)) for a in range(k)])
    print("g0 share of rows outside G_BOUNDS:", np.round(((g_true < G_BOUNDS[0]) | (g_true > G_BOUNDS[1])).mean(axis=0), 4))
    print("projection range per arm:", [(round(proj[:, a].min(), 4), round(proj[:, a].max(), 4)) for a in range(k)])
    print("projection share outside G_BOUNDS:", np.round(((proj < G_BOUNDS[0]) | (proj > G_BOUNDS[1])).mean(axis=0), 5))
    gap = np.sqrt(((proj - shared) ** 2).mean(axis=0))
    print("L2 gap per-arm vs shared limit:", np.round(gap, 4))
    # residual variance parts: E[g0_a Var(Y|a,W) / G_a^2]; the plug-in parts Q_a - psi_a
    def var_parts(gden):
        return (g_true * var_y / gden**2).mean(axis=0)
    resid_proj = var_parts(proj)
    resid_eif = var_parts(g_true)
    plug = q - q.mean(axis=0)
    for a in range(k):
        r = (resid_proj[a] + plug[:, a].var()) / (resid_eif[a] + plug[:, a].var())
        print(f"efficiency ratio ey{a}: {r:.4f}")
    for a in range(1, k):
        diff = plug[:, a] - plug[:, 0]
        num = resid_proj[a] + resid_proj[0] + diff.var()
        den = resid_eif[a] + resid_eif[0] + diff.var()
        print(f"efficiency ratio ate {a} vs 0: {num / den:.4f}; sd_proj/sqrt(n=1000) = {np.sqrt(num / 1000):.4f}")
    for a in range(k):
        lim = learner_limit(q[:, a], proj[:, a])
        print(f"learner limit L2 distance to projection, arm {a}: {np.sqrt(((lim - proj[:, a]) ** 2).mean()):.5f}")
    print()


if __name__ == "__main__":
    chosen = sys.argv[2].split(",") if len(sys.argv) > 2 else ["binary", "three_arm"]
    for law in (law for law in (BINARY, THREE) if law["name"] in chosen):
        report(law)
    sys.stdout.flush()
