"""X158-F6 MSM residual probe: which residual should the continuous-dose MSM's SE use?

X158-F2 (cleverly-tmle #1122) ships the weighted fluctuation for the dose MSM with the IC's
residual at the targeted fit, Y - Q*. The dose curve (F6 Q1) chose the initial-Q residual.
This probe reads both on the MSM, where targeting does real work: the A1 alarm law, true g,
Q from a logistic regression of Y on (A, W1) (misspecified: no sin(a), no W2; eps = O(1)),
and the oracle Q as a control (eps = O(n^-1/2), the two residuals should agree).
msm_core_main.py is ../msm-probe/msm_core.py pointed at cleverly-tmle main 639297e9 (only the
quadrature helpers are imported from the library).
Usage: python run.py QMODE N START COUNT OUT.jsonl   (QMODE in {mis, oracle})
Seeds 500,000 + r (n = 2,000), 600,000 + r (n = 8,000): the same seeds as ../msm-probe.
"""
import json
import sys

import msm_core_main as C
import numpy as np
from sklearn.linear_model import LogisticRegression

SEED0 = {2000: 500000, 8000: 600000}


def q_fit(frame, a, nodes, mode):
    if mode == "oracle":
        return C.oracle_q(frame, a), C.oracle_q(frame, nodes[None, :])
    w1 = frame["W1"].to_numpy(); y = frame["Y"].to_numpy()
    m = LogisticRegression(C=1e6, max_iter=1000).fit(np.column_stack([a, w1]), y)
    qo = m.predict_proba(np.column_stack([a, w1]))[:, 1]
    qn = np.column_stack([m.predict_proba(np.column_stack([np.full(a.size, x), w1]))[:, 1] for x in nodes])
    return qo, qn


def residual_ses(y, a, q_obs, q_nodes, g_obs, g_nodes, nodes, mass, iv):
    """wtd's beta with SE from the Q* residual (as F2 ships) and from the initial-Q residual."""
    n = y.size; lo, hi = iv
    inside = ((a >= lo) & (a <= hi)).astype(float)
    P_obs = C.phi(a) * inside[:, None]; P_nod = C.phi(nodes)
    Minv = np.linalg.inv(P_nod.T @ (mass[:, None] * P_nod))
    inv_g = np.divide(1.0, g_obs, out=np.zeros(n), where=g_obs > 0)
    H_obs = P_obs * inv_g[:, None]
    q0o, q0n = C.shrink(q_obs), C.shrink(q_nodes)
    cur_o, cur_n = q0o, q0n
    for _ in range(100):
        e = C._newton(C.logit(cur_o), P_obs, y, inv_g)
        cur_o = C.shrink(C.expit(C.logit(cur_o) + P_obs @ e))
        cur_n = C.shrink(C.expit(C.logit(cur_n) + (P_nod @ e)[None, :]))
        if np.max(np.abs((inv_g[:, None] * P_obs * (y - cur_o)[:, None]).mean(0))) < 1e-12:
            break
    beta = Minv @ (P_nod.T @ (mass * cur_n.mean(0)))
    node_term = (cur_n - (P_nod @ beta)[None, :]) @ (mass[:, None] * P_nod)
    out = {}
    for name, res in (("star", y - cur_o), ("init", y - q0o)):
        ic = (H_obs * res[:, None] + node_term) @ Minv.T
        out[name] = (ic.std(0, ddof=1) / np.sqrt(n)).tolist()
    # one-step from the initial Q
    b0 = Minv @ (P_nod.T @ (mass * q0n.mean(0)))
    ic = (H_obs * (y - q0o)[:, None] + (q0n - (P_nod @ b0)[None, :]) @ (mass[:, None] * P_nod)) @ Minv.T
    out["os_beta"] = (b0 + ic.mean(0)).tolist(); out["os_se"] = (ic.std(0, ddof=1) / np.sqrt(n)).tolist()
    out["beta"] = beta.tolist()
    shift = np.abs(cur_o - q0o)
    out["max_row_shift"] = float(shift.max())
    return out


def one(mode, n, seed):
    frame = C.LW.alarm_sample(n, seed)
    a = frame["A"].to_numpy(); y = frame["Y"].to_numpy()
    row = dict(seed=seed, n=n, mode=mode)
    g = C.true_g(frame)
    for name, iv in C.INTERVALS.items():
        nodes, mass = C.rule(a, iv)
        qo, qn = q_fit(frame, a, nodes, mode)
        row[name] = residual_ses(y, a, qo, qn, g(a), g(nodes[None, :]), nodes, mass, iv)
    return row


if __name__ == "__main__":
    mode, n, start, count, path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    with open(path, "a") as fh:
        for r in range(start, start + count):
            fh.write(json.dumps(one(mode, n, SEED0[n] + r)) + "\n"); fh.flush()
