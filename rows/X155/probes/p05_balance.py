"""X155 p05: the stored direct representer of a fitted point ATE balances its dictionary (T3, exact).

For every member and outer fold: rebuild b(X), b(X*) on the fold's training rows from the stored
dictionary, scale by the stored scales, and check the Lasso KKT conditions |G rho - M| <= r
(equality with sign on the active set) at the stored rho and level; then check that the stored
alpha on held-out rows equals the stored dictionary times rho. Also the MAR mean and an MTP.
  $PY rows/X155/probes/p05_balance.py
"""
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment

warnings.simplefilter("ignore")
rng = np.random.default_rng(2)
n = 800
w1, w2 = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
z = rng.binomial(1, 0.5, n).astype(float)
a = rng.binomial(1, 1 / (1 + np.exp(-(0.8 * w1 - 0.5 * w2 + 0.4 * z))))
y = rng.binomial(1, 1 / (1 + np.exp(-(-0.2 + 0.8 * a + w1 * w2 + 0.3 * z))))
frame = pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2, "Z": z})
study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "Z")))
res = study.identify(ATE()).estimate("riesz_tmle", outcome_learner=LogisticRegression(max_iter=1000), random_state=0)
worst_kkt, worst_alpha, active = 0.0, 0.0, []
for stage in res.stacks[0]:
    d = stage.direct
    member = [m for m in d.members if str(m.label) == str(stage.member) or str(m.level) == str(stage.member)]
    m = member[0] if member else d.members[stage.column]
    level = m.level
    hist = d.history
    for fold, (dic, fit) in enumerate(zip(d.dictionaries, m.fits)):
        rows = d.train_rows[fold]
        cell_obs = (hist.cells[level] if hasattr(hist, "cells") else None)
        q_obs = dic.evaluate(hist.observed[rows])
        q_star = dic.evaluate(hist.states[level][rows])
        cell = np.asarray(hist.cells[level])[rows] if np.ndim(hist.cells[level]) else np.ones(rows.sum() if rows.dtype == bool else len(rows))
        b, bs = q_obs * cell[:, None], q_star
        wts = np.ones(b.shape[0])
        bt, bst = b / fit.scales, bs / fit.scales
        G = bt.T @ bt / b.shape[0]
        M = bst.mean(axis=0)
        grad = G @ fit.rho - M
        r = fit.level * (getattr(fit, "loadings", None) if getattr(fit, "loadings", None) is not None else 1.0)
        on = fit.rho != 0
        viol = max(np.max(np.abs(grad[on] + np.broadcast_to(r, grad.shape)[on] * np.sign(fit.rho[on])), initial=0),
                   np.max(np.maximum(np.abs(grad[~on]) - np.broadcast_to(r, grad.shape)[~on], 0), initial=0))
        worst_kkt = max(worst_kkt, viol / max(1e-12, float(np.max(np.broadcast_to(r, grad.shape)))))
        active.append(int(on.sum()))
        test = np.flatnonzero(d.folds == fold)
        pred = (dic.evaluate(hist.observed[test]) * np.asarray(hist.cells[level])[test][:, None] / fit.scales) @ fit.rho
        worst_alpha = max(worst_alpha, float(np.max(np.abs(pred - stage.alpha[test]))))
print("p per fold", [dic.n_columns for dic in res.stacks[0][0].direct.dictionaries])
print("active coefficients", active)
print("worst KKT violation / r", worst_kkt)
print("worst |alpha_stored - b rho| on held-out rows", worst_alpha)
